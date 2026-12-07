# 🚀 START HERE - JobBot Complete Guide

**Automated Telegram Bot for Fresh SDE Jobs in India**

---

## 🎯 What You Get

✅ **150+ companies** monitored automatically  
✅ **Fresh jobs** every 15 minutes  
✅ **Smart filtering** by experience, location, skills  
✅ **AI scoring** with Google Gemini (optional)  
✅ **Telegram notifications** with Apply button  
✅ **Search by company** with `/jobs` command  
✅ **< $1/month** cost on AWS  

---

## ⚡ Quick Start (Choose One)

### Option 1: Run Locally (5 minutes)

Perfect for testing before deploying to AWS.

```bash
# 1. Get credentials
# - Telegram: Message @BotFather, create bot, save TOKEN
# - Chat ID: Message @userinfobot, save your ID
# - Gemini: Visit https://aistudio.google.com/apikey (optional)

# 2. Set environment
export TG_TOKEN="your_token"
export TG_CHAT="your_chat_id"
export GEMINI_KEY="your_key"  # optional

# 3. Install & run
pip install -r requirements.txt
python bot.py --test    # Test Telegram
python bot.py           # Run once (seed mode, no notifications)
python bot.py           # Run continuously (Ctrl+C to stop)
```

**Result**: Jobs sent to Telegram every 15 minutes while script runs.

---

### Option 2: Deploy to AWS (20 minutes)

Fully automated, runs 24/7 in the cloud.

```bash
# 1. Set credentials (same as above)
export TG_TOKEN="your_token"
export TG_CHAT="your_chat_id"
export GEMINI_KEY="your_key"  # optional

# 2. Deploy everything
chmod +x deploy.sh
./deploy.sh create

# 3. Set Telegram webhook (command shown in output)
curl -X POST "https://api.telegram.org/bot${TG_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url":"YOUR_API_URL","secret_token":"YOUR_SECRET"}'

# 4. Done! Bot runs every 15 minutes automatically
```

**Result**: Fully automated, runs 24/7, < $1/month.

---

## 📱 Using the Bot

### Telegram Notifications

You'll receive messages like:
```
🔔 Software Engineer
🏢 Stripe | 📍 Bangalore, India | ⏰ 2d ago

📊 Fit 8/10: Strong backend match with Java/Spring Boot

[Apply 🚀]  ← Click to apply
```

### Telegram Commands

```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days
/jobs 3            → Last 3 days, all companies
/jobs razorpay 5   → Razorpay jobs, last 5 days
```

---

## ⚙️ Customization (Optional)

### Edit Your Profile

Open `bot.py` and edit:

```python
# Lines 17-20: Your experience
MY_YEARS = 2              # Filter jobs requiring > 3 years
MIN_SKILL_SCORE = 3       # Min skills matching in description
MIN_FIT = 7               # Min AI score to notify (0-10)

# Lines 50-60: Your skills
SKILLS = [
    "java", "spring boot", "python", "fastapi", "aws",
    "kubernetes", "docker", "microservices", "redis"
]

# Lines 65-70: Your profile (for AI scoring)
PROFILE = """
Software engineer, 2 years experience. Java, Spring Boot, 
Python, FastAPI, AWS, Kubernetes, microservices.
Wants: SDE/backend/full-stack, 0-3 years, India.
"""
```

### Add More Companies

```bash
# 1. Test if available
python test_company.py discord

# 2. If found, add to bot.py
# Edit line 28-32 (Greenhouse) or 45-50 (Lever)
GREENHOUSE.append("discord")

# 3. Update deployment
./deploy.sh update  # If on AWS
# or just restart if local
```

---

## 📚 Documentation Map

We've created comprehensive docs for every need:

| File | Purpose | When to Read |
|------|---------|--------------|
| **[INDEX.md](INDEX.md)** | Documentation index | Find the right doc |
| **[QUICKSTART.md](QUICKSTART.md)** | Quick setup guide | Getting started |
| **[README.md](README.md)** | Complete documentation | Deep dive |
| **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** | Project overview | Understand system |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | System architecture | Developer reference |
| **[COMPANIES.md](COMPANIES.md)** | Company guide | Add companies |
| **[FULL_COMPANY_LIST.md](FULL_COMPANY_LIST.md)** | All 150+ companies | See coverage |

---

## 🏢 Companies Covered

### Indian Unicorns & Soonicorns (30+)
Razorpay, Groww, Zerodha, CRED, Meesho, Swiggy, Zomato, Flipkart, Paytm, PhonePe, Dream11, UrbanCompany, Policybazaar, Freshworks, and more...

### Global Tech Giants (40+)
Stripe, Databricks, Cloudflare, Airbnb, Discord, GitHub, Amazon, Microsoft, Adobe, Nvidia, Salesforce, and more...

### Indian Startups (80+)
Fintech, SaaS, E-commerce, Edtech, Healthtech, Logistics...

**Total: 150+ companies** | **New jobs: ~100-200/day**  
**After filtering: ~10-30/day** | **After AI scoring: ~3-10/day**

See [FULL_COMPANY_LIST.md](FULL_COMPANY_LIST.md) for complete list.

---

## 🔧 Troubleshooting

### No Notifications?

**Cause 1: Seed mode** (first run)
```bash
# First run records jobs without notifying
# Solution: Just wait for second run (15 min)
```

**Cause 2: Filters too strict**
```python
# Edit bot.py:
MIN_FIT = 5      # Lower from 7
MIN_SKILL_SCORE = 1  # Lower from 3
```

**Cause 3: No new jobs**
```bash
# Check logs
aws logs tail /aws/lambda/jobbot --follow
# or for local:
# Check console output
```

### Lambda Timeout?

```bash
aws lambda update-function-configuration \
  --function-name jobbot \
  --timeout 300
```

### /jobs Command Not Working?

```bash
# Check webhook
curl "https://api.telegram.org/bot${TG_TOKEN}/getWebhookInfo"

# Re-set webhook (use command from deploy.sh output)
```

**More help**: See [README.md](README.md#troubleshooting)

---

## 💰 Costs

### AWS (Deployed)
- **Lambda**: $0.00 (under free tier) or ~$0.20/month
- **DynamoDB**: $0.00 (under free tier)
- **API Gateway**: $0.00 (under free tier)
- **Total**: **< $1/month**

### Local (Running on Your PC)
- **$0** (completely free, but PC must be on)

### Free Tiers
- **Gemini AI**: 1,500 requests/day (free forever)
- **AWS Lambda**: 1M requests + 400K GB-seconds/month
- **DynamoDB**: 25 GB + 25 WCU + 25 RCU/month

---

## 🎓 Tech Stack

**Languages**: Python 3.11  
**Cloud**: AWS (Lambda, DynamoDB, EventBridge, API Gateway)  
**APIs**: Greenhouse, Lever, Workday, Amazon, Microsoft, YC, RemoteOK  
**AI**: Google Gemini 2.0 Flash  
**Messaging**: Telegram Bot API  

**Total Code**: ~4,500 lines  
**Core Files**: 3 (bot.py, handler.py, deploy.sh)  
**Documentation**: 9 files  

---

## 📊 Project Stats

```
Files Created:     14
Documentation:     9 files (50+ pages)
Code:              3 files (2,000+ lines)
Scripts:           3 utilities
Companies:         150+
Job Sources:       8 APIs
Total Size:        ~110 KB
```

---

## 🚀 Next Steps

### Immediate (Now)
1. ✅ Choose Local or AWS deployment
2. ✅ Follow Quick Start above
3. ✅ Receive your first job notification!

### Short Term (This Week)
1. ⬜ Customize filters for your profile
2. ⬜ Add more companies using `test_company.py`
3. ⬜ Fine-tune AI scoring threshold

### Long Term (This Month)
1. ⬜ Track which jobs you apply to
2. ⬜ Share with friends
3. ⬜ Contribute new companies back

---

## 🤝 Contributing

Found more companies? Want to improve the bot?

1. Test companies: `python test_company.py <company>`
2. Add to `bot.py` lists
3. Update `FULL_COMPANY_LIST.md`
4. (Optional) Share your additions

---

## 📖 Learn More

- **Full Setup**: [QUICKSTART.md](QUICKSTART.md)
- **AWS Details**: [README.md](README.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **All Companies**: [FULL_COMPANY_LIST.md](FULL_COMPANY_LIST.md)
- **Add Companies**: [COMPANIES.md](COMPANIES.md)
- **Find Docs**: [INDEX.md](INDEX.md)

---

## ⚡ One-Liner Summary

**JobBot monitors 150+ companies, filters for your experience level, scores with AI, and sends fresh SDE jobs to Telegram every 15 minutes - all for < $1/month.**

---

## 🎯 Success Criteria

You'll know it's working when:

✅ First run completes without errors  
✅ DynamoDB has a "state" item with job IDs  
✅ Second run sends Telegram notifications  
✅ `/jobs` command returns job listings  
✅ You see "new X, sent Y" in logs  

---

## 💡 Pro Tips

1. **First run is "seed mode"** - won't send notifications
2. **Lower MIN_FIT** if you want more jobs (try 5 or 6)
3. **Test locally first** before AWS deployment
4. **Check CloudWatch Logs** for debugging
5. **Add your dream companies** with `test_company.py`

---

## 📞 Getting Help

1. Check [INDEX.md](INDEX.md) to find the right documentation
2. Read [QUICKSTART.md](QUICKSTART.md) for setup issues
3. Check [README.md](README.md#troubleshooting) for common problems
4. Review AWS CloudWatch Logs for errors

---

**Ready? Pick Option 1 (Local) or Option 2 (AWS) above and get started!**

**Happy Job Hunting! 🚀**

---

*Last Updated: 2024 | JobBot v1.0 | 150+ Companies | < $1/month*
