"""
AWS Lambda handler for JobBot.
Handles both scheduled scraping (EventBridge) and Telegram webhook (API Gateway).
"""
import os, json, time, html, logging, boto3, requests
from boto3.dynamodb.conditions import Key
import bot

log = logging.getLogger("jobbot")
log.setLevel(logging.INFO)

# DynamoDB setup
table = boto3.resource("dynamodb").Table(os.environ.get("TABLE", "jobbot"))

# Configuration
KEEP = 4000  # Keep last 4000 seen job IDs
SECRET = os.environ.get("WEBHOOK_SECRET", "")
TTL_DAYS = 90  # Auto-delete jobs after 90 days


# ========== SCHEDULED SCRAPE (EventBridge Trigger) ==========
def scrape():
    """
    Main scraping function triggered by EventBridge every 15 minutes.
    Returns: {"new": int, "sent": int, "seed": bool}
    """
    # Get state (list of seen job IDs)
    item = table.get_item(Key={"pk": "state"}).get("Item")
    ids = json.loads(item["ids"]) if item else []
    seen = set(ids)
    seed = not ids  # First run = seed mode (record without notifying)
    sent = 0
    new = 0
    
    try:
        # Scrape all sources
        for src in bot.SOURCES:
            try:
                jobs = src()
            except Exception as e:
                log.warning("%s failed: %s", src.__name__, e)
                continue
            
            # Process each job
            for jid, title, co, loc, url, desc, posted in jobs:
                # Skip if already seen
                if jid in seen:
                    continue
                
                # Mark as seen
                seen.add(jid)
                ids.append(jid)
                new += 1
                
                # Skip if doesn't pass filters
                if not bot.passes(title, loc, desc):
                    continue
                
                # Store job in DynamoDB
                now = int(time.time())
                posted = posted or now
                
                rec = {
                    "pk": jid,
                    "title": title,
                    "company": co.lower(),  # Lowercase for GSI query
                    "location": loc or "",
                    "url": url,
                    "posted": posted,
                    "first_seen": now,
                    "gsi": "J",  # For all-jobs index
                    "ttl": now + TTL_DAYS * 86400  # Auto-delete after 90 days
                }
                
                # Optional LLM scoring
                line = ""
                if not seed and bot.GEMINI_KEY and desc:
                    try:
                        f = bot.fit(title, co, desc)
                        rec["score"] = f["score"]
                        rec["reason"] = f["reason"]
                        time.sleep(4)  # Rate limit (15 req/min for Gemini)
                        line = f"\n\n📊 Fit {f['score']}/10: {f['reason']}"
                    except Exception as e:
                        log.warning("llm: %s", e)
                
                # Decide whether to notify
                notify = not seed and rec.get("score", 10) >= bot.MIN_FIT
                rec["notified"] = notify
                
                # Save to DynamoDB
                table.put_item(Item=rec)
                
                # Send Telegram notification
                if notify:
                    try:
                        bot.notify(
                            f"🔔 {title}\n🏢 {co} | 📍 {loc} | ⏰ {bot.ago(posted)}{line}",
                            url
                        )
                        sent += 1
                    except Exception as e:
                        log.warning("telegram: %s", e)
    
    finally:
        # Save state (keep last KEEP IDs)
        if new:
            table.put_item(Item={
                "pk": "state",
                "ids": json.dumps(ids[-KEEP:])
            })
    
    log.info("new %d, sent %d%s", new, sent, " (seed)" if seed else "")
    
    return {
        "new": new,
        "sent": sent,
        "seed": seed
    }


# ========== TELEGRAM COMMANDS (API Gateway Trigger) ==========
def reply(text):
    """Send message to Telegram chat."""
    requests.post(
        f"https://api.telegram.org/bot{bot.TOKEN}/sendMessage",
        timeout=20,
        json={
            "chat_id": bot.CHAT,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        }
    )


def query(company, days, limit=10):
    """
    Query jobs from DynamoDB.
    Args:
        company: Company name (lowercase) or None for all
        days: Days to look back
        limit: Max results
    Returns:
        List of job items
    """
    cutoff = int(time.time()) - days * 86400
    
    if company:
        # Query by company
        kw = dict(
            IndexName="company-posted",
            KeyConditionExpression=Key("company").eq(company.lower()) & Key("posted").gte(cutoff)
        )
    else:
        # Query all jobs
        kw = dict(
            IndexName="all-posted",
            KeyConditionExpression=Key("gsi").eq("J") & Key("posted").gte(cutoff)
        )
    
    return table.query(
        ScanIndexForward=False,  # Most recent first
        Limit=limit,
        **kw
    )["Items"]


def command(text):
    """
    Handle Telegram commands.
    Supported: /jobs [company] [days]
    Examples:
        /jobs              → Last 7 days, all companies
        /jobs stripe       → Stripe jobs, last 7 days
        /jobs 3            → Last 3 days, all companies
        /jobs stripe 5     → Stripe jobs, last 5 days
    """
    parts = text.split()
    
    # Check if valid command
    if not parts or parts[0].split("@")[0] not in ("/jobs", "/start", "/help"):
        return reply(
            "📋 <b>JobBot Commands</b>\n\n"
            "<code>/jobs</code> - Last 7 days, all companies\n"
            "<code>/jobs stripe</code> - Stripe jobs, last 7 days\n"
            "<code>/jobs 3</code> - Last 3 days, all companies\n"
            "<code>/jobs stripe 5</code> - Stripe jobs, last 5 days"
        )
    
    # Parse arguments
    company = None
    days = 7
    
    for p in parts[1:]:
        if p.isdigit():
            days = int(p)
        else:
            company = p
    
    # Query jobs
    items = query(company, days)
    
    if not items:
        return reply(
            f"❌ No jobs found"
            f"{' for <b>' + html.escape(company) + '</b>' if company else ''} "
            f"in the last {days} days."
        )
    
    # Format response
    lines = []
    for i, j in enumerate(items, 1):
        lines.append(
            f"{i}. <a href=\"{html.escape(j['url'])}\">{html.escape(j['title'])}</a>\n"
            f"   🏢 {html.escape(j['company'])} | "
            f"📍 {html.escape(j['location'])} | "
            f"⏰ {bot.ago(int(j['posted']))}"
            + (f" | 📊 {j['score']}/10" if "score" in j else "")
        )
    
    reply(
        f"📋 <b>Top {len(items)} Jobs</b>\n"
        f"{'All companies' if not company else html.escape(company)}, last {days} days\n\n"
        + "\n\n".join(lines)
    )


def api(event):
    """
    Handle API Gateway webhook from Telegram.
    Args:
        event: API Gateway event with Telegram update
    Returns:
        HTTP response dict
    """
    # No secret verification for Function URLs
    # SECRET verification removed to support Lambda Function URLs
    
    # Parse Telegram update
    try:
        body = json.loads(event.get("body") or "{}")
        msg = body.get("message") or {}
        
        # Verify chat ID and get text
        if str((msg.get("chat") or {}).get("id")) == str(bot.CHAT) and msg.get("text"):
            command(msg["text"])
        
        return {"statusCode": 200, "body": "ok"}
    
    except Exception as e:
        log.error("Error processing webhook: %s", e)
        return {"statusCode": 500, "body": "error"}


# ========== LAMBDA HANDLER ==========
def handler(event, context):
    """
    Main Lambda handler.
    Detects trigger type and routes accordingly:
        - EventBridge (cron) → scrape()
        - API Gateway / Function URL (webhook) → api(event)
    """
    # Check if it's a webhook (API Gateway or Function URL)
    if "requestContext" in (event or {}) or "rawPath" in (event or {}):
        # API Gateway or Function URL trigger (Telegram webhook)
        return api(event)
    else:
        # EventBridge trigger (scheduled scrape)
        return scrape()
