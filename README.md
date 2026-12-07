# Job Bot - Telegram + AWS Lambda + DynamoDB

Automated job scraper that finds fresh SDE/Backend positions and sends them to Telegram.

## Features

- ✅ Scrapes jobs from Greenhouse, Lever, Workday, Amazon, Remote.com
- ✅ Smart filtering (title, location, experience, skills)
- ✅ Optional LLM fit scoring (Gemini)
- ✅ Telegram notifications with Apply button
- ✅ `/jobs` command to query by company/date
- ✅ DynamoDB storage with TTL cleanup
- ✅ Runs every 15 minutes via EventBridge

## Architecture

```
EventBridge (cron) → Lambda → Scrape Jobs → Filter → DynamoDB
                                    ↓
                              Telegram Bot
                                    
Telegram /jobs → API Gateway → Lambda → DynamoDB → Reply
```

## Setup

### 1. Create Telegram Bot

```bash
# Talk to @BotFather on Telegram
/newbot
# Get your TOKEN

# Get your CHAT_ID
# Message @userinfobot or run the test locally first
```

### 2. Configure Environment Variables

Create `.env` file:

```bash
TG_TOKEN=your_telegram_bot_token
TG_CHAT=your_telegram_chat_id
GEMINI_KEY=your_gemini_api_key  # optional
TABLE=jobbot
WEBHOOK_SECRET=random_secret_string
```

### 3. Customize Job Filters

Edit `bot.py`:

```python
# Add/remove companies
GREENHOUSE = ["stripe", "databricks", "cloudflare", ...]
LEVER = ["cred", "meesho"]

# Adjust filters
MY_YEARS = 2           # Your experience
MIN_SKILL_SCORE = 3    # Minimum matching skills
MIN_FIT = 7            # Minimum LLM score to notify

# Your skills for matching
SKILLS = ["java", "spring boot", "python", ...]

# Your profile for LLM scoring
PROFILE = """Your background here..."""
```

### 4. Test Locally

```bash
pip install boto3 requests

# Test notification
python bot.py --test

# Run one scrape cycle
python bot.py
```

### 5. Deploy to AWS

#### Create DynamoDB Table

```bash
aws dynamodb create-table \
  --table-name jobbot \
  --attribute-definitions \
      AttributeName=pk,AttributeType=S \
      AttributeName=company,AttributeType=S \
      AttributeName=posted,AttributeType=N \
      AttributeName=gsi,AttributeType=S \
  --key-schema AttributeName=pk,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "IndexName=company-posted,KeySchema=[{AttributeName=company,KeyType=HASH},{AttributeName=posted,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=all-posted,KeySchema=[{AttributeName=gsi,KeyType=HASH},{AttributeName=posted,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
  --time-to-live-specification "Enabled=true,AttributeName=ttl"
```

#### Package Lambda

```bash
mkdir package
pip install --target ./package boto3 requests
cd package
zip -r ../lambda.zip .
cd ..
zip -g lambda.zip handler.py bot.py
```

#### Create Lambda Function

```bash
aws lambda create-function \
  --function-name jobbot \
  --runtime python3.11 \
  --handler handler.handler \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-dynamodb-role \
  --zip-file fileb://lambda.zip \
  --timeout 300 \
  --memory-size 512 \
  --environment Variables="{TG_TOKEN=xxx,TG_CHAT=xxx,GEMINI_KEY=xxx,TABLE=jobbot,WEBHOOK_SECRET=xxx}"
```

#### Create EventBridge Rule (every 15 minutes)

```bash
aws events put-rule \
  --name jobbot-scrape \
  --schedule-expression "rate(15 minutes)"

aws events put-targets \
  --rule jobbot-scrape \
  --targets "Id=1,Arn=arn:aws:lambda:REGION:ACCOUNT:function:jobbot"

aws lambda add-permission \
  --function-name jobbot \
  --statement-id jobbot-scrape \
  --action lambda:InvokeFunction \
  --principal events.amazonaws.com \
  --source-arn arn:aws:events:REGION:ACCOUNT:rule/jobbot-scrape
```

#### Setup API Gateway for Telegram Webhook

```bash
# Create API Gateway HTTP API
# Connect to Lambda
# Get the invoke URL

# Set Telegram webhook
curl -X POST "https://api.telegram.org/bot${TG_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://YOUR_API_GATEWAY_URL\",\"secret_token\":\"${WEBHOOK_SECRET}\"}"
```

## Usage

### Telegram Commands

```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days
/jobs 3            → Last 3 days, all companies
/jobs databricks 5 → Databricks jobs, last 5 days
```

### Query DynamoDB Directly

```bash
# Get all jobs from last 24 hours
aws dynamodb query \
  --table-name jobbot \
  --index-name all-posted \
  --key-condition-expression "gsi = :v AND posted > :t" \
  --expression-attribute-values '{":v":{"S":"J"},":t":{"N":"'$(date -d '24 hours ago' +%s)'"}}'

# Get Stripe jobs
aws dynamodb query \
  --table-name jobbot \
  --index-name company-posted \
  --key-condition-expression "company = :c" \
  --expression-attribute-values '{":c":{"S":"stripe"}}'
```

## DynamoDB Schema

### Items

**State item** (tracks seen job IDs):
```json
{
  "pk": "state",
  "ids": "[\"id1\", \"id2\", ...]"  // last 4000 IDs
}
```

**Job item**:
```json
{
  "pk": "gh12345",           // job ID
  "title": "Software Engineer",
  "company": "stripe",       // lowercase for GSI
  "location": "Bangalore, India",
  "url": "https://...",
  "posted": 1704067200,      // epoch seconds
  "first_seen": 1704070800,
  "score": 8,                // LLM fit score (optional)
  "reason": "Strong match",  // LLM reason (optional)
  "notified": true,
  "gsi": "J",                // for all-jobs index
  "ttl": 1711843200          // auto-delete after 90 days
}
```

### Indexes

1. **company-posted**: Query jobs by company, sorted by posted date
2. **all-posted**: Query all jobs sorted by posted date

## Monitoring

```bash
# Check Lambda logs
aws logs tail /aws/lambda/jobbot --follow

# Check recent jobs
aws dynamodb scan --table-name jobbot --limit 5

# Test webhook
curl -X POST https://YOUR_API_GATEWAY_URL \
  -H "X-Telegram-Bot-Api-Secret-Token: ${WEBHOOK_SECRET}" \
  -H "Content-Type: application/json" \
  -d '{"message":{"chat":{"id":"'${TG_CHAT}'"},"text":"/jobs"}}'
```

## Costs (typical)

- Lambda: ~$0.20/month (4 runs/hour * 24 * 30 * 2s avg)
- DynamoDB: ~$0.00/month (well under free tier)
- API Gateway: ~$0.00/month (few requests)
- **Total: < $1/month**

## Troubleshooting

**No notifications?**
- Check `seed` mode (first run doesn't notify)
- Check filters in `passes()` function
- Check `MIN_FIT` threshold if using LLM

**Lambda timeout?**
- Increase timeout to 300s
- Check CloudWatch logs for slow sources

**/jobs not working?**
- Verify API Gateway webhook is set
- Check `WEBHOOK_SECRET` matches
- Check Lambda has DynamoDB permissions

## Customization

### Add New Job Board

```python
def yourboard():
    try:
        r = requests.get("https://api.example.com/jobs", headers=UA, timeout=20)
        r.raise_for_status()
        return [(f"yb{j['id']}", j["title"], j["company"], j["location"],
                 j["url"], j["description"], parse_ts(j["posted"]))
                for j in r.json()]
    except Exception as e:
        log.warning("yourboard: %s", e)
        return []

# Add to SOURCES tuple
SOURCES = (greenhouse, lever, workday, amazon, remoteok, yourboard)
```

### Change Notification Format

Edit `handler.py` `scrape()`:

```python
bot.notify(f"🔥 {title}\n🏢 {co} | 📍 {loc} | ⏰ {bot.ago(posted)}{line}", url)
```

## License

MIT
