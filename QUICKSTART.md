# Job Bot - Quick Start Guide

Get fresh SDE jobs sent to your Telegram in under 30 minutes!

## 🚀 Quick Setup (5 minutes)

### 1. Get Telegram Credentials

```bash
# 1. Create bot
# - Open Telegram, message @BotFather
# - Send: /newbot
# - Follow prompts
# - Save the TOKEN

# 2. Get your Chat ID
# - Message @userinfobot
# - It will reply with your user ID
# - Save this as CHAT_ID
```

### 2. Get Gemini API Key (Optional but Recommended)

```bash
# Visit: https://aistudio.google.com/apikey
# Create API key (free tier: 15 requests/min, 1500/day)
# Save as GEMINI_KEY
```

### 3. Set Environment Variables

**Linux/Mac:**
```bash
export TG_TOKEN="your_bot_token"
export TG_CHAT="your_chat_id"
export GEMINI_KEY="your_gemini_key"  # optional
```

**Windows:**
```cmd
set TG_TOKEN=your_bot_token
set TG_CHAT=your_chat_id
set GEMINI_KEY=your_gemini_key
```

**Or create `.env` file:**
```bash
TG_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TG_CHAT=987654321
GEMINI_KEY=AIzaSyA...
```

### 4. Install Dependencies

```bash
pip install boto3 requests
```

### 5. Test Locally

```bash
# Test Telegram connection
python bot.py --test

# Run one scrape cycle (first run = seed mode, no notifications)
python bot.py

# Run continuously (every 15 minutes)
python bot.py
```

**Expected output:**
```
2024-01-15 10:00:00 🌱 First run - recording jobs without notifications
2024-01-15 10:02:15 run done, sent 0 (seed)
2024-01-15 10:17:15 run done, sent 3
```

## ⚙️ Customization (5 minutes)

### Edit `bot.py` - Adjust Your Profile

```python
# Your experience level
MY_YEARS = 2  # Will filter out jobs requiring 4+ years

# Minimum matching skills required
MIN_SCORE = 3  # Job description must contain 3+ of your skills

# Minimum LLM fit score to notify (0-10)
MIN_FIT = 7  # Only notify if Gemini rates it 7/10 or higher

# Your skills (for description matching)
SKILLS = [
    "java", "spring boot", "python", "fastapi", "aws", 
    "kubernetes", "docker", "microservices", "redis", 
    "postgres", "kafka", "react", "rest", "llm"
]

# Your profile (for LLM scoring)
PROFILE = """
Software engineer, 2 years experience. Java, Spring Boot, Python, FastAPI,
AWS (EKS), Kubernetes, microservices, Redis, PostgreSQL, React, LLM/agentic systems.
Wants: SDE / backend / full-stack roles, 0-3 years experience, India or remote.
"""
```

### Add/Remove Companies

```python
# Add to Greenhouse list
GREENHOUSE.append("company-slug")

# Add to Lever list  
LEVER.append("company-name")

# Test if company is available
python test_company.py stripe
python test_company.py cred
```

### Find More Companies

```bash
# Batch test many companies
python find_companies.py

# This will output ready-to-paste code for bot.py
```

## 🌩️ AWS Deployment (20 minutes)

### Step 1: Create DynamoDB Table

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
    '[
      {
        "IndexName": "company-posted",
        "KeySchema": [
          {"AttributeName": "company", "KeyType": "HASH"},
          {"AttributeName": "posted", "KeyType": "RANGE"}
        ],
        "Projection": {"ProjectionType": "ALL"}
      },
      {
        "IndexName": "all-posted",
        "KeySchema": [
          {"AttributeName": "gsi", "KeyType": "HASH"},
          {"AttributeName": "posted", "KeyType": "RANGE"}
        ],
        "Projection": {"ProjectionType": "ALL"}
      }
    ]'

# Enable TTL (auto-delete old jobs after 90 days)
aws dynamodb update-time-to-live \
  --table-name jobbot \
  --time-to-live-specification "Enabled=true,AttributeName=ttl"
```

### Step 2: Create IAM Role

Create `trust-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "lambda.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
```

Create role:
```bash
aws iam create-role \
  --role-name jobbot-lambda \
  --assume-role-policy-document file://trust-policy.json

# Attach policies
aws iam attach-role-policy \
  --role-name jobbot-lambda \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

aws iam attach-role-policy \
  --role-name jobbot-lambda \
  --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
```

### Step 3: Package Lambda

```bash
# Create package directory
mkdir package
pip install --target ./package boto3 requests

# Create ZIP
cd package
zip -r ../lambda.zip .
cd ..
zip -g lambda.zip handler.py bot.py

# Verify
unzip -l lambda.zip | head -20
```

### Step 4: Create Lambda Function

```bash
# Get role ARN
ROLE_ARN=$(aws iam get-role --role-name jobbot-lambda --query 'Role.Arn' --output text)

# Create function
aws lambda create-function \
  --function-name jobbot \
  --runtime python3.11 \
  --handler handler.handler \
  --role $ROLE_ARN \
  --zip-file fileb://lambda.zip \
  --timeout 300 \
  --memory-size 512 \
  --environment "Variables={
    TG_TOKEN=YOUR_TOKEN,
    TG_CHAT=YOUR_CHAT,
    GEMINI_KEY=YOUR_KEY,
    TABLE=jobbot,
    WEBHOOK_SECRET=$(openssl rand -hex 32)
  }"
```

### Step 5: Create EventBridge Schedule (Every 15 Minutes)

```bash
# Create rule
aws events put-rule \
  --name jobbot-scrape \
  --schedule-expression "rate(15 minutes)" \
  --description "Run job scraper every 15 minutes"

# Get Lambda ARN
LAMBDA_ARN=$(aws lambda get-function --function-name jobbot --query 'Configuration.FunctionArn' --output text)

# Add target
aws events put-targets \
  --rule jobbot-scrape \
  --targets "Id=1,Arn=$LAMBDA_ARN"

# Grant permission
aws lambda add-permission \
  --function-name jobbot \
  --statement-id jobbot-scrape \
  --action lambda:InvokeFunction \
  --principal events.amazonaws.com \
  --source-arn arn:aws:events:REGION:ACCOUNT:rule/jobbot-scrape
```

### Step 6: Setup Telegram Webhook (for /jobs command)

```bash
# Create API Gateway HTTP API
aws apigatewayv2 create-api \
  --name jobbot-api \
  --protocol-type HTTP \
  --target $LAMBDA_ARN

# Get API endpoint
API_ID=$(aws apigatewayv2 get-apis --query "Items[?Name=='jobbot-api'].ApiId" --output text)
API_URL="https://${API_ID}.execute-api.REGION.amazonaws.com"

# Grant API Gateway permission
aws lambda add-permission \
  --function-name jobbot \
  --statement-id apigateway \
  --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com

# Set Telegram webhook
WEBHOOK_SECRET=$(aws lambda get-function-configuration \
  --function-name jobbot \
  --query 'Environment.Variables.WEBHOOK_SECRET' \
  --output text)

curl -X POST "https://api.telegram.org/bot${TG_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{
    \"url\": \"${API_URL}\",
    \"secret_token\": \"${WEBHOOK_SECRET}\"
  }"
```

### Step 7: Test

```bash
# Test Lambda directly
aws lambda invoke \
  --function-name jobbot \
  --payload '{}' \
  response.json

# Check logs
aws logs tail /aws/lambda/jobbot --follow

# Test webhook
curl -X POST $API_URL \
  -H "X-Telegram-Bot-Api-Secret-Token: $WEBHOOK_SECRET" \
  -H "Content-Type: application/json" \
  -d '{"message":{"chat":{"id":"'$TG_CHAT'"},"text":"/jobs"}}'
```

## 📱 Using the Bot

### Telegram Commands

```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days  
/jobs 3            → Last 3 days, all companies
/jobs databricks 5 → Databricks jobs, last 5 days
```

### Notifications

You'll receive notifications like:
```
🔔 Software Engineer
🏢 Stripe | 📍 Bangalore, India | ⏰ 2d ago

📊 Fit 8/10: Strong match for backend role with Java/Spring Boot

[Apply 🚀]
```

## 🔧 Troubleshooting

### No notifications?

1. **Check seed mode**: First run doesn't notify
   ```bash
   # Check DynamoDB
   aws dynamodb get-item --table-name jobbot --key '{"pk":{"S":"state"}}'
   ```

2. **Check filters**: Jobs might be filtered out
   ```python
   # Temporarily lower thresholds in bot.py
   MIN_SCORE = 1
   MIN_FIT = 5
   ```

3. **Check Lambda logs**:
   ```bash
   aws logs tail /aws/lambda/jobbot --follow
   ```

### Lambda timeout?

```bash
# Increase timeout to 5 minutes
aws lambda update-function-configuration \
  --function-name jobbot \
  --timeout 300
```

### Rate limiting?

```bash
# Add delays in bot.py scraper functions
time.sleep(2)  # Between API calls
```

### /jobs command not working?

1. **Verify webhook**:
   ```bash
   curl "https://api.telegram.org/bot${TG_TOKEN}/getWebhookInfo"
   ```

2. **Check secret token**:
   ```bash
   aws lambda get-function-configuration \
     --function-name jobbot \
     --query 'Environment.Variables.WEBHOOK_SECRET'
   ```

## 💰 Cost Estimate

**Monthly costs (typical usage):**
- **Lambda**: ~$0.20
  - 4 runs/hour × 24 hours × 30 days = 2,880 invocations
  - ~2 seconds average = 5,760 seconds
  - Free tier: 1M requests + 400K GB-seconds/month
- **DynamoDB**: ~$0.00
  - ~100 jobs/day = 3,000 writes/month
  - Well under free tier (25 GB storage, 25 WCU, 25 RCU)
- **API Gateway**: ~$0.00
  - ~10 requests/month (manual /jobs commands)
  - Free tier: 1M requests/month

**Total: < $1/month** (mostly Lambda)

## 🎯 Next Steps

1. ✅ **Run locally** to verify everything works
2. ✅ **Deploy to AWS** for 24/7 operation
3. ⬜ **Add more companies** using `find_companies.py`
4. ⬜ **Fine-tune filters** based on jobs you receive
5. ⬜ **Adjust LLM scoring** if needed
6. ⬜ **Monitor costs** in AWS Console

## 🆘 Need Help?

- Check `README.md` for detailed documentation
- Check `COMPANIES.md` for list of supported companies  
- Use `test_company.py` to test individual companies
- Use `find_companies.py` to batch test many companies
- Check AWS CloudWatch logs for errors

## 📚 Resources

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [AWS Lambda Docs](https://docs.aws.amazon.com/lambda/)
- [DynamoDB Docs](https://docs.aws.amazon.com/dynamodb/)
- [Gemini API](https://ai.google.dev/docs)
- [Greenhouse API](https://developers.greenhouse.io/job-board.html)
- [Lever API](https://github.com/lever/postings-api)

Happy job hunting! 🚀
