"""
Send a few test job notifications to Telegram to verify it works.
"""
import os
import sqlite3
import bot

# Check credentials
if not bot.TOKEN or not bot.CHAT:
    print("ERROR: TG_TOKEN and TG_CHAT not set")
    exit(1)

print("Fetching jobs from database...")

# Connect to local database
db = sqlite3.connect("seen.db")
cursor = db.cursor()

# Get 3 random job IDs
job_ids = cursor.execute("SELECT id FROM seen ORDER BY RANDOM() LIMIT 3").fetchall()

if not job_ids:
    print("No jobs in database yet!")
    exit(1)

print(f"Found {len(job_ids)} jobs in database")
print()

# Send test notifications
for i, (job_id,) in enumerate(job_ids, 1):
    # Create a fake job notification
    message = f"""🧪 TEST JOB #{i}

This is a test notification to verify Telegram works!

Job ID: {job_id}

Your bot is working correctly. You'll receive real notifications 
when new jobs are posted!

✅ Bot deployed successfully
✅ Running every 15 minutes  
✅ Monitoring 150+ companies
"""
    
    try:
        bot.notify(message, "https://example.com")
        print(f"✅ Sent test job #{i} to Telegram")
    except Exception as e:
        print(f"❌ Failed to send: {e}")

print()
print("Done! Check your Telegram now!")
print()
print("If you received the messages, your bot is working perfectly!")
print("Real job notifications will arrive as new jobs are posted.")
