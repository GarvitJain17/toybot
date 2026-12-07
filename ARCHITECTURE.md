# JobBot Architecture

Complete system architecture and data flow diagrams.

---

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        AWS CLOUD                                 │
│                                                                  │
│  ┌──────────────┐         ┌─────────────┐                       │
│  │  EventBridge │────────▶│   Lambda    │                       │
│  │ (Every 15min)│         │  Function   │                       │
│  └──────────────┘         └─────────────┘                       │
│                                  │                               │
│  ┌──────────────┐                │                               │
│  │ API Gateway  │────────────────┤                               │
│  │  (Webhook)   │                │                               │
│  └──────────────┘                │                               │
│         ▲                        │                               │
│         │                        ▼                               │
│         │              ┌──────────────────┐                      │
│         │              │    DynamoDB      │                      │
│         │              │   (Job Storage)  │                      │
│         │              └──────────────────┘                      │
│         │                        │                               │
└─────────┼────────────────────────┼───────────────────────────────┘
          │                        │
          │                        │
    ┌─────┴─────┐            ┌────┴─────┐
    │ Telegram  │            │ External │
    │    Bot    │            │   APIs   │
    └───────────┘            └──────────┘
         │                        │
         │                        │
    ┌────┴─────┐            ┌─────┴──────┐
    │   User   │            │ Job Boards │
    │  (You)   │            │  (150+)    │
    └──────────┘            └────────────┘
```

---

## 🔄 Data Flow: Scheduled Scraping

### Every 15 Minutes

```
1. EventBridge Trigger
   │
   ▼
2. Lambda Function Starts
   │
   ├─▶ Get State from DynamoDB
   │   (Last 4000 seen job IDs)
   │
   ├─▶ Scrape All Sources (Parallel)
   │   │
   │   ├─▶ Greenhouse API (90+ companies)
   │   ├─▶ Lever API (30+ companies)
   │   ├─▶ Workday API (14+ companies)
   │   ├─▶ Amazon API
   │   ├─▶ Microsoft API
   │   ├─▶ YC Jobs API
   │   ├─▶ RemoteOK API
   │   └─▶ Instahyre API
   │
   ├─▶ For Each Job:
   │   │
   │   ├─▶ Check if Seen? → Skip
   │   │
   │   ├─▶ Apply Filters:
   │   │   ├─ Title Filter (WANT/SKIP regex)
   │   │   ├─ Location Filter (India/Remote)
   │   │   ├─ Experience Filter (≤ MY_YEARS + 1)
   │   │   └─ Skills Filter (≥ MIN_SKILL_SCORE)
   │   │
   │   ├─▶ If Passes & GEMINI_KEY:
   │   │   └─▶ LLM Scoring (Gemini API)
   │   │       └─▶ Get 0-10 fit score + reason
   │   │
   │   ├─▶ Save to DynamoDB
   │   │   (With TTL = now + 90 days)
   │   │
   │   └─▶ If score ≥ MIN_FIT & not seed:
   │       └─▶ Send Telegram Notification
   │           (With Apply button)
   │
   └─▶ Update State in DynamoDB
       (Last 4000 seen IDs)
```

---

## 💬 Data Flow: Telegram Commands

### User Sends `/jobs stripe 5`

```
1. User sends message in Telegram
   │
   ▼
2. Telegram sends webhook to API Gateway
   (With X-Telegram-Bot-Api-Secret-Token header)
   │
   ▼
3. API Gateway invokes Lambda
   │
   ▼
4. Lambda verifies webhook secret
   │
   ├─▶ Invalid? → Return 403
   │
   └─▶ Valid? → Continue
       │
       ▼
5. Parse command
   company = "stripe"
   days = 5
   │
   ▼
6. Query DynamoDB
   Index: company-posted
   Key: company="stripe" AND posted ≥ (now - 5 days)
   Limit: 10
   Sort: Most recent first
   │
   ▼
7. Format results as HTML
   │
   ▼
8. Send Telegram message
   (With clickable job links)
   │
   ▼
9. Return 200 OK to API Gateway
```

---

## 🗄️ DynamoDB Schema

### Table: `jobbot`

#### Primary Key
```
pk (String, Hash Key)
```

#### Items

**State Item** (pk = "state")
```json
{
  "pk": "state",
  "ids": "[\"id1\", \"id2\", ..., \"id4000\"]"
}
```

**Job Items** (pk = job ID)
```json
{
  "pk": "gh12345",              // Partition key
  "title": "Software Engineer",
  "company": "stripe",          // Lowercase for GSI
  "location": "Bangalore",
  "url": "https://...",
  "posted": 1704067200,         // Epoch seconds
  "first_seen": 1704070800,
  "score": 8,                   // LLM score (optional)
  "reason": "Strong match...",  // LLM reason (optional)
  "notified": true,
  "gsi": "J",                   // For all-jobs GSI
  "ttl": 1711843200             // Auto-delete timestamp
}
```

#### Global Secondary Indexes

**company-posted**
- Partition Key: `company` (String)
- Sort Key: `posted` (Number)
- Use: Query jobs by company, sorted by date

**all-posted**
- Partition Key: `gsi` (String, always "J")
- Sort Key: `posted` (Number)
- Use: Query all jobs, sorted by date

---

## 🧩 Component Details

### Lambda Function

**Runtime**: Python 3.11
**Memory**: 512 MB
**Timeout**: 300 seconds (5 minutes)
**Handler**: `handler.handler`

**Environment Variables**:
```bash
TG_TOKEN       # Telegram bot token
TG_CHAT        # Telegram chat ID
GEMINI_KEY     # Gemini API key (optional)
TABLE          # DynamoDB table name
WEBHOOK_SECRET # Webhook verification secret
```

**Triggers**:
1. EventBridge (cron: every 15 minutes)
2. API Gateway (Telegram webhook)

**Permissions**:
- DynamoDB: Full access to `jobbot` table
- CloudWatch Logs: Write logs
- (Managed by IAM role)

---

### EventBridge Rule

**Name**: `jobbot-scrape`
**Schedule**: `rate(15 minutes)`
**Target**: Lambda function `jobbot`
**Payload**: `{}`

---

### API Gateway

**Type**: HTTP API
**Name**: `jobbot-api`
**Target**: Lambda function `jobbot`
**Method**: POST (Telegram uses POST for webhooks)
**Authentication**: Webhook secret in header

**URL Format**:
```
https://{api-id}.execute-api.{region}.amazonaws.com
```

---

### DynamoDB Table

**Name**: `jobbot`
**Billing**: Pay-per-request (on-demand)
**TTL**: Enabled on `ttl` attribute (90 days)
**Backup**: Not configured (optional)

**Estimated Usage**:
- Writes: ~3,000/month
- Reads: ~1,000/month
- Storage: < 1 GB

---

## 🔌 External Integrations

### Job Board APIs

**Greenhouse**
```
GET https://boards-api.greenhouse.io/v1/boards/{company}/jobs
Returns: Job listings with full description
Rate Limit: Not strictly enforced
```

**Lever**
```
GET https://api.lever.co/v0/postings/{company}?mode=json
Returns: Job listings with plain text description
Rate Limit: Not strictly enforced
```

**Workday**
```
POST https://{tenant}.{wd}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs
Body: {"limit": 20, "offset": 0, "searchText": "engineer"}
Returns: Job listings (no descriptions)
Rate Limit: Moderate
```

**Amazon**
```
GET https://www.amazon.jobs/en/search.json
Params: {base_query, loc_query, result_limit, sort}
Returns: Job listings with descriptions
Rate Limit: Moderate
```

**Microsoft**
```
POST https://gcsservices.careers.microsoft.com/search/api/v1/search
Body: {lang, pgSz, pgNm, oby, obyd, filters}
Returns: Job listings
Rate Limit: Moderate
```

**YCombinator**
```
GET https://www.ycombinator.com/api/v1/jobs
Params: {location, role}
Returns: YC startup job listings
Rate Limit: Moderate
```

**RemoteOK**
```
GET https://remoteok.com/api
Returns: Remote job listings
Rate Limit: Strict (cache recommended)
```

---

### Telegram Bot API

**Send Message**
```
POST https://api.telegram.org/bot{token}/sendMessage
Body: {
  chat_id: "...",
  text: "...",
  parse_mode: "HTML",
  reply_markup: {inline_keyboard: [...]}
}
```

**Set Webhook**
```
POST https://api.telegram.org/bot{token}/setWebhook
Body: {
  url: "...",
  secret_token: "..."
}
```

---

### Google Gemini API

**Generate Content**
```
POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
Params: {key: "..."}
Body: {
  contents: [{parts: [{text: "..."}]}],
  generationConfig: {
    responseMimeType: "application/json",
    temperature: 0
  }
}

Rate Limit: 15 req/min (free tier)
```

---

## 📊 Data Flow Volumes

### Typical 15-Minute Cycle

```
Input:
├─ Greenhouse:  ~90 companies × 10 jobs = ~900 jobs
├─ Lever:       ~30 companies × 10 jobs = ~300 jobs
├─ Workday:     ~14 companies × 5 jobs  = ~70 jobs
├─ Amazon:      ~30 jobs
├─ Microsoft:   ~20 jobs
├─ YC:          ~50 jobs
├─ RemoteOK:    ~100 jobs
└─ Instahyre:   ~50 jobs
                Total: ~1,500 jobs scraped

Filtering:
├─ Already seen:     ~1,400 jobs (93%)
└─ New jobs:         ~100 jobs (7%)

Title/Location Filter:
└─ Passing:          ~30 jobs (30% of new)

Experience/Skills Filter:
└─ Passing:          ~15 jobs (50% of passing)

LLM Scoring (if enabled):
└─ High fit (≥7/10): ~5 jobs (33% of passing)

Output:
└─ Notifications:    ~5 jobs per cycle
                     ~20-30 jobs per day
```

---

## ⚡ Performance Metrics

### Lambda Execution

**Cold Start**: 2-3 seconds
**Warm Execution**: 0.5-1 second
**Average Duration**: 60-120 seconds
**Memory Used**: 150-250 MB (of 512 MB)

### API Response Times

```
Greenhouse:  ~200-500ms per company
Lever:       ~300-600ms per company
Workday:     ~500-1000ms per company
Amazon:      ~800-1500ms
Microsoft:   ~1000-2000ms
Gemini:      ~2000-4000ms per job
```

### Database Operations

```
DynamoDB Get (state):     ~10-50ms
DynamoDB Put (job):       ~10-30ms
DynamoDB Query (jobs):    ~50-200ms
```

---

## 🔒 Security

### Secrets Management

```
Environment Variables (Lambda):
├─ TG_TOKEN       → Encrypted at rest
├─ TG_CHAT        → Encrypted at rest
├─ GEMINI_KEY     → Encrypted at rest
└─ WEBHOOK_SECRET → Encrypted at rest
```

### Access Control

```
IAM Role (jobbot-lambda-role):
├─ AWSLambdaBasicExecutionRole
│  └─ Write CloudWatch Logs
└─ AmazonDynamoDBFullAccess
   └─ Full access to jobbot table
```

### Webhook Verification

```
API Gateway Request:
├─ Header: X-Telegram-Bot-Api-Secret-Token
├─ Verify: header == WEBHOOK_SECRET
├─ Valid: Process request
└─ Invalid: Return 403
```

---

## 💰 Cost Breakdown

### Per Month (Typical Usage)

**Lambda**:
```
Invocations: 2,880 (4/hour × 24 × 30)
Duration:    5,760 seconds (2s avg × 2,880)
Memory:      512 MB
GB-seconds:  2,880 GB-seconds

Free Tier:   1M requests + 400K GB-seconds
Usage:       0.3% of free tier
Cost:        $0.00 (under free tier)
            ($0.20 if over free tier)
```

**DynamoDB**:
```
Writes:      3,000/month (~100/day)
Reads:       1,000/month (~33/day)
Storage:     < 1 GB

Free Tier:   25 GB + 25 WCU + 25 RCU
Usage:       < 1% of free tier
Cost:        $0.00 (well under free tier)
```

**API Gateway**:
```
Requests:    ~10-50/month (manual /jobs commands)

Free Tier:   1M requests/month
Usage:       < 0.01% of free tier
Cost:        $0.00 (well under free tier)
```

**Total: < $1/month** (mostly Lambda if over free tier)

---

## 🔄 Deployment Pipeline

```
Developer:
└─ Edit bot.py or handler.py
   │
   ▼
Local:
└─ Test with: python bot.py --test
   │
   ▼
Package:
└─ Run: ./deploy.sh update
   │
   ├─▶ Create package/
   ├─▶ pip install dependencies
   ├─▶ Create lambda.zip
   └─▶ Upload to Lambda
       │
       ▼
AWS Lambda:
└─ New code deployed
   │
   ▼
Next EventBridge trigger:
└─ Runs updated code
```

---

## 📈 Scaling Considerations

### Current Limits

```
Job Boards:        No strict rate limits
Gemini API:        15 req/min (free tier)
Lambda Timeout:    300 seconds (5 minutes)
DynamoDB:          On-demand, auto-scales
API Gateway:       Unlimited
```

### If You Need to Scale

**More Jobs**:
- Increase Lambda timeout to 900s (15 min)
- Add more companies to lists
- No code changes needed

**More Users**:
- Add user management in DynamoDB
- Update handler.py to handle multiple chats
- Use SNS for broadcast notifications

**Faster Scraping**:
- Use parallel Lambda invocations
- One Lambda per job source
- Fan-out with SNS/SQS

**Rate Limiting**:
- Add rate limiting in bot.py
- Cache job board responses
- Use exponential backoff

---

This architecture supports 150+ companies and can scale to 500+ with no changes!
