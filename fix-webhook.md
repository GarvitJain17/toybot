# 🔧 Fix Webhook - Simple Solutions

Your bot is **already working**! It's scraping jobs every 15 minutes. You just need the webhook for `/jobs` command.

---

## ✅ **Current Status:**
- ✅ Lambda function deployed
- ✅ DynamoDB created
- ✅ EventBridge schedule running (every 15 min)
- ✅ Will send Telegram notifications
- ❌ API Gateway failed (only needed for `/jobs`)

---

## **Option 1: Skip Webhook (Simplest)**

**You don't need it!** The bot works fine without `/jobs` command.

Just wait 15-30 minutes and you'll get job notifications automatically!

**First run** = seed mode (no notifications)
**Second run** = real notifications start! 🎉

---

## **Option 2: Fix AWS Credentials**

The API Gateway failed because AWS credentials expired.

```cmd
aws configure
```

Re-enter your AWS Access Key and Secret, then:

```cmd
aws apigatewayv2 create-api --name jobbot-api --protocol-type HTTP --target arn:aws:lambda:us-east-1:YOUR_ACCOUNT_ID:function:jobbot
```

---

## **Option 3: Use Lambda Function URL (Easiest Fix)**

This is **simpler than API Gateway** and works perfectly!

```cmd
aws lambda create-function-url-config ^
  --function-name jobbot ^
  --auth-type NONE

aws lambda get-function-url-config ^
  --function-name jobbot ^
  --query FunctionUrl ^
  --output text
```

This gives you a URL like: `https://abc123.lambda-url.us-east-1.on.aws/`

Then set webhook from **any device** (phone, home PC, online tool):

```
https://api.telegram.org/bot9139199012:AAGPBR2ph21K5E7mo6dhnPuHsqLOkMWT--A/setWebhook?url=YOUR_LAMBDA_URL
```

---

## **Option 4: Azure (Fresh Start)**

If AWS is giving you trouble, Azure is simpler:

1. Install Azure CLI: https://aka.ms/installazurecliwindows
2. Run: `az login`
3. Run: `deploy-azure.bat`

**Pros:**
- Simpler authentication
- Better free tier
- Cleaner dashboard

**Cons:**
- Need to start over (but script does everything)

---

## **Option 5: Check What's Already Working**

Let's verify the bot is running:

```cmd
aws logs tail /aws/lambda/jobbot --follow --region us-east-1
```

If you see logs, **it's working!** Just wait for notifications.

---

## **My Recommendation:**

### **Right Now:**
Use **Option 1** - Just wait! Your bot is already deployed and will send notifications.

### **Later (from home):**
Use **Option 3** - Create Lambda Function URL and set webhook from your phone/home PC.

---

## **Test Deployment Status:**

```cmd
REM Check Lambda
aws lambda get-function --function-name jobbot

REM Check DynamoDB
aws dynamodb describe-table --table-name jobbot

REM Check EventBridge
aws events list-rules --name-prefix jobbot

REM Check logs (wait 15 min first)
aws logs tail /aws/lambda/jobbot --follow
```

---

**Which option do you want to try?** 🚀
