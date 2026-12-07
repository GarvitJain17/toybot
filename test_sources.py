"""Test each job source individually to see what works."""
import bot

print("Testing job sources...\n")
print("=" * 60)

# Test Greenhouse
print("\n1. Testing Greenhouse (should work for most companies)...")
try:
    jobs = bot.greenhouse()
    print(f"   ✅ Found {len(jobs)} jobs from Greenhouse")
    if jobs:
        print(f"   Sample: {jobs[0][1]} at {jobs[0][2]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test Lever
print("\n2. Testing Lever...")
try:
    jobs = bot.lever()
    print(f"   ✅ Found {len(jobs)} jobs from Lever")
    if jobs:
        print(f"   Sample: {jobs[0][1]} at {jobs[0][2]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test Amazon
print("\n3. Testing Amazon...")
try:
    jobs = bot.amazon()
    print(f"   ✅ Found {len(jobs)} jobs from Amazon")
    if jobs:
        print(f"   Sample: {jobs[0][1]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test RemoteOK
print("\n4. Testing RemoteOK...")
try:
    jobs = bot.remoteok()
    print(f"   ✅ Found {len(jobs)} jobs from RemoteOK")
    if jobs:
        print(f"   Sample: {jobs[0][1]} at {jobs[0][2]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test Microsoft
print("\n5. Testing Microsoft...")
try:
    jobs = bot.microsoft()
    print(f"   ✅ Found {len(jobs)} jobs from Microsoft")
    if jobs:
        print(f"   Sample: {jobs[0][1]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 60)
print("\nDone! Sources that returned 0 jobs have API issues.")
print("\nWorking sources will be used for job notifications.")
