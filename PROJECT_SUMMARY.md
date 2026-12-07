# JobBot - Complete Project Summary

**Automated Telegram Job Bot for SDE Positions in India**

---

## 📁 Project Structure

```
jobbot/
├── bot.py                    # Core scraper logic (150+ companies)
├── handler.py                # AWS Lambda handler
├── deploy.sh                 # AWS deployment script
├── test_company.py           # Test individual companies
├── find_companies.py         # Batch test multiple companies
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
├── .gitignore               # Git ignore rules
├── README.md                 # Main documentation
├── QUICKSTART.md             # Quick setup guide
├── COMPANIES.md              # Company tracking list
├── FULL_COMPANY_LIST.md      # Complete company coverage
└── PROJECT_SUMMARY.md        # This file
```

---

## 🎯 What This Bot Does

### Core Features
1. **Scrapes 150+ companies** every 15 minutes
2. **Smart filtering** by title, location, experience, skills
3. **LLM scoring** (optional) using Gemini AI (0-10 fit score)
4. **Telegram notifications** with Apply button
5. **DynamoDB storage** with 90-day auto-cleanup
6. **/jobs command** to search by company/date

### Job Sources
- **Greenhouse API**: 90+ companies (Stripe, Razorpay, Discord, etc.)
- **Lever API**: 30+ companies (CRED, Meesho, Swiggy, etc.)
- **Workday API**: 14+ companies (Adobe, Nvidia, Salesforce, etc.)
- **Amazon Jobs API**: Amazon India positions
- **Microsoft API**: Microsoft careers
- **YC Jobs API**: YCombinator startups
- **RemoteOK API**: Remote positions
- **Instahyre API**: Indian startup jobs

---

## 🚀 Quick Start

### Local Testing (5 minutes)

```bash
# 1. Set environment variables
export TG_TOKEN="your_telegram_bot_token"
export TG_CHAT="your_telegram_chat_id"
export GEMINI_KEY="your_gemini_key"  # optional

# 2. Install dependencies
pip install -r requirements.txt

# 3. Test
python bot.py --test      # Test Telegram
python bot.py             # Run once (seed mode)
python bot.py             # Run continuously
```

### AWS Deployment (20 minutes)

```bash
# 1. Set credentials
export TG_TOKEN="..."
export TG_CHAT="..."
export GEMINI_KEY="..."  # optional

# 2. Deploy everything
chmod +x deploy.sh
./deploy.sh create

# 3. Set Telegram webhook (command will be shown)

# 4. Test
# Send /jobs in Telegram
```

**Cost**: < $1/month (mostly Lambda, well under free tier)

---

## 🏢 Companies Covered

### Indian Unicorns
Razorpay, Groww, Zerodha, CRED, Meesho, Swiggy, Zomato, Flipkart, Paytm, PhonePe, Dream11, UrbanCompany, Policybazaar, Freshworks, and more...

### Global Tech
Stripe, Databricks, Cloudflare, Airbnb, Discord, GitHub, Microsoft, Amazon, Adobe, Nvidia, Salesforce, and more...

### Indian Startups
150+ companies including fintech, e-commerce, SaaS, edtech, healthtech, logistics...

**See**: `FULL_COMPANY_LIST.md` for complete list

---

## ⚙️ Configuration

### Edit `bot.py` to customize:

```python
# Your experience
MY_YEARS = 2

# Minimum skill matches
MIN_SKILL_SCORE = 3

# Minimum LLM fit score
MIN_FIT = 7

# Your skills
SKILLS = ["java", "spring boot", "python", "fastapi", ...]

# Your profile for LLM
PROFILE = """Your background here..."""

# Companies
GREENHOUSE = ["stripe", "razorpay", ...]
LEVER = ["cred", "meesho", ...]
WORKDAY = [("adobe", "wd5", "external_experienced"), ...]
```

---

## 📊 How It Works

### 1. Scheduled Scraping (Every 15 Minutes)
```
EventBridge → Lambda → Scrape Sources → Filter → DynamoDB
                                ↓
                          Telegram Notification
```

### 2. Telegram Commands
```
User → /jobs → API Gateway → Lambda → DynamoDB → Reply
```

### 3. Filtering Pipeline
```
Job → Title Filter → Location Filter → Experience Filter
   → Skill Matching → LLM Scoring → Notify (if score ≥ 7)
```

---

## 🗃️ DynamoDB Schema

### State Item
```json
{
  "pk": "state",
  "ids": "[\"id1\", \"id2\", ...]"  // Last 4000 seen IDs
}
```

### Job Item
```json
{
  "pk": "gh12345",
  "title": "Software Engineer",
  "company": "stripe",
  "location": "Bangalore, India",
  "url": "https://...",
  "posted": 1704067200,
  "first_seen": 1704070800,
  "score": 8,
  "reason": "Strong match for...",
  "notified": true,
  "gsi": "J",
  "ttl": 1711843200
}
```

### Indexes
- **company-posted**: Query by company, sorted by date
- **all-posted**: Query all jobs, sorted by date

---

## 📱 Telegram Usage

### Commands
```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days
/jobs 3            → Last 3 days, all companies
/jobs databricks 5 → Databricks jobs, last 5 days
```

### Notification Format
```
🔔 Software Engineer
🏢 Stripe | 📍 Bangalore, India | ⏰ 2d ago

📊 Fit 8/10: Strong match for backend role

[Apply 🚀]
```

---

## 🛠️ Utility Scripts

### test_company.py
Test if a company uses Greenhouse/Lever/Workday:
```bash
python test_company.py stripe
python test_company.py --detect stripe
```

### find_companies.py
Batch test multiple companies:
```bash
python find_companies.py
# Outputs ready-to-paste code for bot.py
```

### deploy.sh
One-command AWS deployment:
```bash
./deploy.sh create   # Deploy everything
./deploy.sh update   # Update Lambda code
./deploy.sh delete   # Clean up resources
```

---

## 🔧 Customization Examples

### Add a New Company

**1. Test if available:**
```bash
python test_company.py discord
```

**2. If found, add to bot.py:**
```python
GREENHOUSE.append("discord")
# or
LEVER.append("discord")
```

**3. Redeploy:**
```bash
./deploy.sh update
```

### Change Filters

```python
# More aggressive (get more jobs)
MIN_SKILL_SCORE = 1
MIN_FIT = 5

# More selective (get fewer, better jobs)
MIN_SKILL_SCORE = 5
MIN_FIT = 8
```

### Disable LLM Scoring

```python
# Don't set GEMINI_KEY
# Or in bot.py:
GEMINI_KEY = ""
```

---

## 📈 Expected Results

### First Run (Seed Mode)
- Records all current jobs
- **No notifications sent**
- Builds seen job database

### Subsequent Runs
- **~10-30 new jobs/day** (filtered)
- **~3-10 notifications/day** (after LLM scoring)
- **Response time**: < 3 minutes per run

### Job Volume by Company
- **High**: Amazon (50+), Microsoft (30+)
- **Medium**: Razorpay (10-20), Stripe (10-20)
- **Low**: Early startups (1-5)

---

## 🐛 Troubleshooting

### No Notifications?

**Check seed mode:**
```bash
aws dynamodb get-item --table-name jobbot --key '{"pk":{"S":"state"}}'
```

**Check logs:**
```bash
aws logs tail /aws/lambda/jobbot --follow
```

**Lower thresholds temporarily:**
```python
MIN_FIT = 5
MIN_SKILL_SCORE = 1
```

### Lambda Timeout?

```bash
aws lambda update-function-configuration \
  --function-name jobbot \
  --timeout 300
```

### /jobs Not Working?

**Verify webhook:**
```bash
curl "https://api.telegram.org/bot${TG_TOKEN}/getWebhookInfo"
```

**Re-set webhook:**
```bash
# Use the command from deploy.sh output
```

---

## 💰 Cost Breakdown

### Monthly Costs (typical usage)
- **Lambda**: $0.20
  - 2,880 invocations/month
  - ~2 seconds average
  - Well under free tier
- **DynamoDB**: $0.00
  - ~3,000 writes/month
  - Well under free tier
- **API Gateway**: $0.00
  - ~10 requests/month
  - Well under free tier

**Total: < $1/month**

### Free Tier Limits
- **Lambda**: 1M requests + 400K GB-seconds/month
- **DynamoDB**: 25 GB + 25 WCU + 25 RCU
- **API Gateway**: 1M requests/month
- **Gemini**: 15 req/min, 1500 req/day

---

## 📚 File Descriptions

### Core Files

**bot.py** (450+ lines)
- All job scraper functions
- Filter logic
- LLM integration
- Telegram notifications
- Standalone mode

**handler.py** (250+ lines)
- AWS Lambda entry point
- DynamoDB operations
- Telegram webhook handler
- `/jobs` command logic

**deploy.sh** (350+ lines)
- Complete AWS deployment automation
- Creates DynamoDB, IAM, Lambda, EventBridge, API Gateway
- Handles create/update/delete

### Documentation

**README.md** (250+ lines)
- Architecture overview
- Detailed setup guide
- AWS deployment steps
- Troubleshooting

**QUICKSTART.md** (300+ lines)
- 5-minute local setup
- 20-minute AWS deployment
- Common commands
- Cost estimates

**COMPANIES.md** (250+ lines)
- Company categorization
- Job board detection
- How to add companies
- Priority list

**FULL_COMPANY_LIST.md** (300+ lines)
- Complete company coverage
- Organized by industry
- Implementation status
- Coverage statistics

### Utilities

**test_company.py** (150+ lines)
- Test individual companies
- Auto-detect job board type
- Ready-to-paste output

**find_companies.py** (150+ lines)
- Batch test multiple companies
- Concurrent testing
- Formatted results

---

## 🎓 Learning Resources

### APIs Used
- [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html)
- [Lever Postings API](https://github.com/lever/postings-api)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Google Gemini API](https://ai.google.dev/docs)

### AWS Services
- [Lambda Functions](https://docs.aws.amazon.com/lambda/)
- [DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- [EventBridge](https://docs.aws.amazon.com/eventbridge/)
- [API Gateway](https://docs.aws.amazon.com/apigateway/)

---

## 🔮 Future Enhancements

### High Priority
- [ ] Add Google job scraper
- [ ] Add Meta/Facebook scraper
- [ ] Add Naukri.com scraper
- [ ] Add LinkedIn integration
- [ ] Add Zoho careers scraper

### Medium Priority
- [ ] Web dashboard for job browsing
- [ ] Email notifications
- [ ] Job application tracking
- [ ] Company rating integration
- [ ] Salary data integration

### Nice to Have
- [ ] Multiple user support
- [ ] Saved searches
- [ ] Job recommendations
- [ ] Interview preparation tips
- [ ] Referral matching

---

## 🤝 Contributing

Want to add more companies?

1. Test with `test_company.py`
2. Add to appropriate list in `bot.py`
3. Update `FULL_COMPANY_LIST.md`
4. Submit PR with changes

---

## 📄 License

MIT License - Feel free to use and modify!

---

## 🙋 Support

- Check README.md for detailed docs
- Check QUICKSTART.md for setup help
- Check AWS CloudWatch logs for errors
- Check Telegram @BotFather for bot issues

---

**Happy Job Hunting! 🚀**

Built with ❤️ for job seekers in India
