# 🪟 Windows Quick Setup

Super simple setup for Windows users!

---

## 🚀 One-Click Setup

### Step 1: Double-click `SETUP.bat`

It will guide you through:
1. ✅ Getting Telegram credentials
2. ✅ Getting Gemini API key (optional)
3. ✅ Choosing local or AWS deployment
4. ✅ Installing everything automatically

---

## 📋 Manual Setup (If you prefer)

### Option 1: Local (5 minutes)

**1. Get credentials:**
- Telegram: Message `@BotFather`, create bot, save TOKEN
- Chat ID: Message `@userinfobot`, save your ID
- Gemini: Visit https://aistudio.google.com/apikey (optional)

**2. Set in Command Prompt:**
```cmd
set TG_TOKEN=your_token_here
set TG_CHAT=your_chat_id_here
set GEMINI_KEY=your_gemini_key_here
```

**3. Run:**
```cmd
pip install boto3 requests
python bot.py --test
python bot.py
```

**Done!** Bot runs while CMD window is open.

---

### Option 2: AWS (20 minutes)

**1. Install AWS CLI:**
- Download: https://aws.amazon.com/cli/
- Run installer
- Run: `aws configure` (enter your AWS keys)

**2. Set credentials (same as above):**
```cmd
set TG_TOKEN=your_token_here
set TG_CHAT=your_chat_id_here
set GEMINI_KEY=your_gemini_key_here
```

**3. Deploy:**
```cmd
deploy-windows.bat aws
```

**4. Set webhook (command shown in output):**
```cmd
curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" ...
```

**Done!** Bot runs 24/7 in AWS.

---

## 🎯 What to Expect

### First Run (Seed Mode)
```
2024-01-15 10:00:00 new 150, sent 0 (seed)
```
- Records all current jobs
- **No notifications yet**
- Wait 15 minutes...

### Second Run
```
2024-01-15 10:15:00 new 5, sent 3
```
- New jobs detected
- Notifications sent to Telegram! 🎉

### Your Telegram Notification
```
🔔 Software Engineer
🏢 Stripe | 📍 Bangalore, India | ⏰ 2d ago

📊 Fit 8/10: Strong match for backend role

[Apply 🚀]
```

---

## 🔧 Troubleshooting

### Python not found?
Download from: https://www.python.org/downloads/
✅ Check "Add Python to PATH" during install

### AWS CLI not found?
Download from: https://aws.amazon.com/cli/

### pip not found?
```cmd
python -m pip install boto3 requests
```

### Can't run .bat files?
Right-click → "Run as Administrator"

### Telegram test fails?
- Check your TOKEN and CHAT_ID
- Make sure no extra spaces

---

## 📱 Using the Bot

**In Telegram:**
```
/jobs              → Last 7 days, all companies
/jobs stripe       → Stripe jobs, last 7 days
/jobs 3            → Last 3 days, all companies
/jobs razorpay 5   → Razorpay jobs, last 5 days
```

---

## 🎨 Customize (Optional)

**Edit `bot.py` lines 17-70:**

```python
MY_YEARS = 2              # Your experience (filters jobs requiring > 3 years)
MIN_FIT = 7               # AI score threshold (0-10)
MIN_SKILL_SCORE = 3       # Minimum skills matching

SKILLS = [
    "java", "spring boot", "python", "fastapi", "aws"
    # Add your skills here
]
```

---

## 💰 Costs

**Local:** $0 (free, but PC must be on)
**AWS:** < $1/month (runs 24/7)

---

## ⚡ Quick Commands

**Local testing:**
```cmd
python bot.py
```

**AWS deployment:**
```cmd
deploy-windows.bat aws
```

**Check AWS logs:**
```cmd
aws logs tail /aws/lambda/jobbot --follow
```

**Update AWS:**
```cmd
deploy-windows.bat aws
```

---

## 🆘 Need Help?

**For setup issues:** Check this file
**For customization:** Read `README.md`
**For all companies:** Read `FULL_COMPANY_LIST.md`
**For adding companies:** Read `COMPANIES.md`

---

**Just run `SETUP.bat` and follow the prompts! 🚀**
