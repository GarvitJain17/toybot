#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""  
Batch test multiple companies to find which job boards they use.
Generates ready-to-paste code for bot.py.
"""
import sys
import io
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

UA = {"User-Agent": "Mozilla/5.0"}

# Add companies you want to test here
COMPANIES_TO_TEST = [
    # Indian Unicorns
    "ola", "oyo", "dream11", "byjus", "udaan", "ofbusiness", "moglix",
    "apna", "sharechat", "dailyhunt", "glance", "inmobi", "mobikwik",
    "moengage", "fampay", "jar", "niyo", "jupiter", "slice",
    
    # Indian SaaS
    "zoho", "hasura", "haptik", "yellowmessenger", "darwinbox",
    "sprinklr", "whatfix", "leadsquared", "wingify", "clevertap",
    
    # Global Tech
    "discord", "dropbox", "reddit", "pinterest", "shopify", "spotify",
    "twilio", "confluent", "snowflake", "mongodb", "vercel", "linear",
    "miro", "grammarly", "superhuman", "benchling", "rippling",
    
    # More Indian Startups
    "zerodha", "smallcase", "fisdom", "ditto", "turtlemint",
    "acko", "digit", "go-jek", "ola-electric",
]


def test_greenhouse(slug):
    """Test if company uses Greenhouse."""
    try:
        r = requests.get(
            f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
            headers=UA, timeout=5
        )
        if r.status_code == 200:
            jobs = r.json().get("jobs", [])
            if jobs:
                return ("greenhouse", slug, len(jobs))
    except:
        pass
    return None


def test_lever(company):
    """Test if company uses Lever."""
    try:
        r = requests.get(
            f"https://api.lever.co/v0/postings/{company}",
            headers=UA, timeout=5
        )
        if r.status_code == 200:
            jobs = r.json()
            if isinstance(jobs, list) and jobs:
                return ("lever", company, len(jobs))
    except:
        pass
    return None


def test_company(company):
    """Test a company across all platforms."""
    # Try Greenhouse first (most common)
    result = test_greenhouse(company)
    if result:
        return result
    
    # Try Lever
    result = test_lever(company)
    if result:
        return result
    
    # Try common variations
    variations = [
        company.replace("-", ""),
        company.replace("_", ""),
        company.replace("-", "_"),
    ]
    
    for variant in variations:
        if variant != company:
            result = test_greenhouse(variant) or test_lever(variant)
            if result:
                return result
    
    return None


def main():
    print("🔍 Batch Testing Companies...")
    print(f"Testing {len(COMPANIES_TO_TEST)} companies...\n")
    
    greenhouse_found = []
    lever_found = []
    not_found = []
    
    # Use threading for faster testing
    with ThreadPoolExecutor(max_workers=5) as executor:
        future_to_company = {
            executor.submit(test_company, company): company
            for company in COMPANIES_TO_TEST
        }
        
        for future in as_completed(future_to_company):
            company = future_to_company[future]
            try:
                result = future.result()
                if result:
                    board, slug, count = result
                    if board == "greenhouse":
                        greenhouse_found.append(slug)
                        print(f"✅ {company:20} → Greenhouse ({count} jobs)")
                    elif board == "lever":
                        lever_found.append(slug)
                        print(f"✅ {company:20} → Lever ({count} jobs)")
                else:
                    not_found.append(company)
                    print(f"❌ {company:20} → Not found")
            except Exception as e:
                not_found.append(company)
                print(f"⚠️  {company:20} → Error: {e}")
            
            time.sleep(0.1)  # Small delay to avoid rate limits
    
    # Print summary
    print("\n" + "=" * 80)
    print("\n📊 RESULTS SUMMARY\n")
    
    if greenhouse_found:
        print(f"✅ GREENHOUSE ({len(greenhouse_found)} companies):")
        print("=" * 80)
        print("Add these to GREENHOUSE list in bot.py:\n")
        for slug in sorted(greenhouse_found):
            print(f'    "{slug}",')
        print()
    
    if lever_found:
        print(f"✅ LEVER ({len(lever_found)} companies):")
        print("=" * 80)
        print("Add these to LEVER list in bot.py:\n")
        for slug in sorted(lever_found):
            print(f'    "{slug}",')
        print()
    
    if not_found:
        print(f"❌ NOT FOUND ({len(not_found)} companies):")
        print("=" * 80)
        print("These may use custom job boards or different slugs:")
        for company in sorted(not_found):
            print(f"    - {company}")
        print("\n💡 Try manual testing:")
        print("   python test_company.py <company-name>")
        print("   python test_company.py --detect <company-name>")
        print()
    
    # Print ready-to-use code
    print("\n" + "=" * 80)
    print("📋 READY TO PASTE CODE")
    print("=" * 80)
    print()
    
    if greenhouse_found:
        print("# Add to GREENHOUSE list:")
        print("GREENHOUSE = [")
        print("    # ... existing companies ...")
        for slug in sorted(greenhouse_found):
            print(f'    "{slug}",')
        print("]")
        print()
    
    if lever_found:
        print("# Add to LEVER list:")
        print("LEVER = [")
        print("    # ... existing companies ...")
        for slug in sorted(lever_found):
            print(f'    "{slug}",')
        print("]")
        print()


if __name__ == "__main__":
    main()
