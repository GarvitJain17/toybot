import os
import requests

TG_TOKEN = os.environ.get("TG_TOKEN", "")
TG_CHAT = os.environ.get("TG_CHAT", "")

print(f"Token: {TG_TOKEN[:20]}..." if TG_TOKEN else "Token: NOT SET")
print(f"Chat: {TG_CHAT}")
print()

if not TG_TOKEN or not TG_CHAT:
    print("ERROR: Set TG_TOKEN and TG_CHAT first!")
    exit(1)

print("Testing Telegram connection...")
print()

# Test 1: Get bot info
try:
    r = requests.get(f"https://api.telegram.org/bot{TG_TOKEN}/getMe", timeout=10)
    if r.status_code == 200:
        bot_info = r.json()
        print(f"✅ Bot found: @{bot_info['result']['username']}")
        print(f"   Name: {bot_info['result']['first_name']}")
    else:
        print(f"❌ Bot token invalid: {r.status_code}")
        print(f"   Response: {r.text}")
        exit(1)
except Exception as e:
    print(f"❌ Error connecting to Telegram: {e}")
    exit(1)

print()

# Test 2: Send test message
try:
    r = requests.post(
        f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
        json={"chat_id": TG_CHAT, "text": "🧪 Test message from JobBot!"},
        timeout=10
    )
    if r.status_code == 200:
        print("✅ Test message sent successfully!")
        print("   Check your Telegram now!")
    else:
        print(f"❌ Failed to send message: {r.status_code}")
        resp = r.json()
        print(f"   Error: {resp.get('description', 'Unknown error')}")
        if "chat not found" in resp.get('description', '').lower():
            print()
            print("💡 FIX: Open Telegram, find your bot, and click START")
        if "forbidden" in resp.get('description', '').lower():
            print()
            print("💡 FIX: Make sure you clicked START on the bot in Telegram")
except Exception as e:
    print(f"❌ Error sending message: {e}")

print()
print("Done!")
