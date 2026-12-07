# 📚 JobBot Documentation Index

**Welcome to JobBot!** This index will guide you to the right documentation.

---

## 🚀 Getting Started

### I want to...

**→ Get started quickly (5 mins local, 20 mins AWS)**
- Read: [QUICKSTART.md](QUICKSTART.md)
- Everything you need to get the bot running

**→ Understand what this bot does**
- Read: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- Complete overview of features, architecture, and usage

**→ Deploy to AWS in detail**
- Read: [README.md](README.md)
- Comprehensive deployment guide with all AWS commands

---

## 🏢 Working with Companies

### I want to...

**→ See all companies the bot monitors**
- Read: [FULL_COMPANY_LIST.md](FULL_COMPANY_LIST.md)
- Complete list of 150+ companies by category

**→ Add more companies**
- Read: [COMPANIES.md](COMPANIES.md)
- How to find and add companies
- Lists of companies to add
- Job board detection guide

**→ Test if a company is available**
- Run: `python test_company.py <company-name>`
- See: [test_company.py](test_company.py)

**→ Batch test many companies**
- Run: `python find_companies.py`
- See: [find_companies.py](find_companies.py)

---

## ⚙️ Configuration & Customization

### I want to...

**→ Configure environment variables**
- Copy: [.env.example](.env.example) to `.env`
- Edit values for your setup

**→ Customize job filters**
- Edit: [bot.py](bot.py) lines 20-70
- Adjust: `MY_YEARS`, `MIN_FIT`, `SKILLS`, `PROFILE`

**→ Add/remove companies**
- Edit: [bot.py](bot.py) lines 25-85
- Add to `GREENHOUSE`, `LEVER`, or `WORKDAY` lists

---

## 🛠️ Development & Scripts

### Core Code

**bot.py** (23KB)
- Job scraping logic
- All API integrations
- Filter functions
- LLM scoring
- Can run standalone

**handler.py** (8KB)
- AWS Lambda entry point
- DynamoDB operations
- Telegram webhook handler
- `/jobs` command logic

### Deployment

**deploy.sh** (11KB)
- One-command AWS deployment
- Creates all infrastructure
- Handles updates and deletion
- Usage: `./deploy.sh [create|update|delete]`

### Testing Tools

**test_company.py** (7KB)
- Test individual companies
- Auto-detect job board type
- Usage: `python test_company.py <company>`

**find_companies.py** (6KB)
- Batch test multiple companies
- Concurrent testing
- Usage: `python find_companies.py`

---

## 📖 Documentation by Purpose

### For First-Time Users
1. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - What is this?
2. [QUICKSTART.md](QUICKSTART.md) - Set it up
3. [README.md](README.md) - Learn more

### For Job Seekers
1. [FULL_COMPANY_LIST.md](FULL_COMPANY_LIST.md) - See all companies
2. [QUICKSTART.md](QUICKSTART.md) - Get notifications
3. Telegram: `/jobs` command reference in [README.md](README.md)

### For Developers
1. [bot.py](bot.py) - Core scraper logic
2. [handler.py](handler.py) - Lambda handler
3. [deploy.sh](deploy.sh) - Infrastructure
4. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Architecture

### For Contributors
1. [COMPANIES.md](COMPANIES.md) - Companies needed
2. [test_company.py](test_company.py) - Test new companies
3. [find_companies.py](find_companies.py) - Batch testing

---

## 📊 Quick Reference

### File Sizes
```
bot.py               23 KB   (Core scraper)
handler.py            8 KB   (Lambda handler)
deploy.sh            11 KB   (Deployment script)
PROJECT_SUMMARY.md   10 KB   (Overview)
QUICKSTART.md        10 KB   (Quick setup)
FULL_COMPANY_LIST.md  9 KB   (All companies)
README.md             7 KB   (Main docs)
COMPANIES.md          7 KB   (Company guide)
test_company.py       7 KB   (Test utility)
find_companies.py     6 KB   (Batch test utility)
```

### Commands at a Glance

```bash
# Local testing
python bot.py --test              # Test Telegram
python bot.py                     # Run once

# Company testing
python test_company.py stripe     # Test one company
python find_companies.py          # Test many companies

# AWS deployment
./deploy.sh create                # Deploy everything
./deploy.sh update                # Update code
./deploy.sh delete                # Clean up

# AWS management
aws logs tail /aws/lambda/jobbot --follow    # View logs
aws dynamodb scan --table-name jobbot        # View jobs
```

---

## 🎯 Common Tasks

### Setup Tasks

| Task | File | Section |
|------|------|---------|
| Local setup | QUICKSTART.md | Quick Setup (5 min) |
| AWS deployment | README.md | AWS Deployment |
| Get Telegram token | QUICKSTART.md | Get Telegram Credentials |
| Get Gemini key | QUICKSTART.md | Get Gemini API Key |

### Customization Tasks

| Task | File | Section |
|------|------|---------|
| Change filters | bot.py | Lines 17-70 |
| Add companies | bot.py | Lines 25-85 |
| Modify notification | handler.py | Line 95 |
| Change schedule | deploy.sh | Line 230 |

### Debugging Tasks

| Task | File | Section |
|------|------|---------|
| No notifications? | README.md | Troubleshooting |
| Lambda timeout? | README.md | Troubleshooting |
| /jobs not working? | README.md | Troubleshooting |
| Check logs | QUICKSTART.md | Monitoring |

---

## 📱 Telegram Commands

Once deployed, use these in Telegram:

```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days
/jobs 3            → Last 3 days, all companies
/jobs razorpay 5   → Razorpay jobs, last 5 days
```

Full reference: [README.md](README.md#telegram-commands)

---

## 💡 Tips

### New Users
1. Start with **QUICKSTART.md**
2. Run locally first before AWS
3. First run is "seed mode" - won't notify
4. Lower `MIN_FIT` if you want more jobs

### Adding Companies
1. Use `test_company.py` first
2. Many companies work out of the box
3. Check **COMPANIES.md** for priority list
4. Update after adding companies

### Debugging
1. Check CloudWatch Logs first
2. Verify environment variables
3. Check Telegram webhook status
4. Test `/jobs` command manually

---

## 🔗 External Resources

### Job Board APIs
- [Greenhouse API Docs](https://developers.greenhouse.io/job-board.html)
- [Lever API Docs](https://github.com/lever/postings-api)

### AWS Services
- [AWS Lambda](https://docs.aws.amazon.com/lambda/)
- [DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- [EventBridge](https://docs.aws.amazon.com/eventbridge/)

### Integrations
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Google Gemini](https://ai.google.dev/docs)

---

## 📄 License

MIT License - see individual files for details

---

## 🤝 Contributing

Want to help?
1. Add more companies
2. Improve documentation
3. Add new job sources
4. Report bugs

---

**Need help? Start with the file that matches your goal above!**

Last Updated: 2024
Project: JobBot v1.0
Total Files: 13
Total Lines: ~2000
