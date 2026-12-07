#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test if a company uses Greenhouse, Lever, or Workday.
Usage: python test_company.py <company-slug>
"""
import sys
import io
import requests

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

UA = {"User-Agent": "Mozilla/5.0"}

def test_greenhouse(slug):
    """Test if company uses Greenhouse."""
    try:
        url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
        r = requests.get(url, headers=UA, timeout=10)
        if r.status_code == 200:
            jobs = r.json().get("jobs", [])
            print(f"✅ GREENHOUSE: {len(jobs)} jobs found")
            print(f"   Add to GREENHOUSE list: \"{slug}\"")
            if jobs:
                print(f"   Sample: {jobs[0]['title']}")
            return True
        elif r.status_code == 404:
            print(f"❌ Greenhouse: Not found (404)")
        else:
            print(f"⚠️  Greenhouse: Unexpected status {r.status_code}")
    except Exception as e:
        print(f"❌ Greenhouse: Error - {e}")
    return False


def test_lever(company):
    """Test if company uses Lever."""
    try:
        url = f"https://api.lever.co/v0/postings/{company}"
        r = requests.get(url, headers=UA, timeout=10)
        if r.status_code == 200:
            jobs = r.json()
            if isinstance(jobs, list) and jobs:
                print(f"✅ LEVER: {len(jobs)} jobs found")
                print(f"   Add to LEVER list: \"{company}\"")
                print(f"   Sample: {jobs[0]['text']}")
                return True
            else:
                print(f"⚠️  Lever: Empty response")
        elif r.status_code == 404:
            print(f"❌ Lever: Not found (404)")
        else:
            print(f"⚠️  Lever: Unexpected status {r.status_code}")
    except Exception as e:
        print(f"❌ Lever: Error - {e}")
    return False


def test_workday(tenant, wd="wd5", site=None):
    """Test if company uses Workday."""
    if not site:
        # Try common site patterns
        sites = [
            f"{tenant}",
            f"{tenant}careers",
            f"{tenant}_careers",
            "ExternalCareerSite",
            "external",
        ]
    else:
        sites = [site]
    
    for s in sites:
        try:
            base = f"https://{tenant}.{wd}.myworkdayjobs.com"
            url = f"{base}/wday/cxs/{tenant}/{s}/jobs"
            r = requests.post(
                url,
                headers=UA,
                timeout=10,
                json={"limit": 5, "offset": 0, "searchText": "engineer"}
            )
            if r.status_code == 200:
                jobs = r.json().get("jobPostings", [])
                print(f"✅ WORKDAY: {len(jobs)} jobs found")
                print(f"   Add to WORKDAY list: (\"{tenant}\", \"{wd}\", \"{s}\")")
                if jobs:
                    print(f"   Sample: {jobs[0]['title']}")
                return True
            elif r.status_code == 404:
                continue
            else:
                print(f"⚠️  Workday ({s}): Status {r.status_code}")
        except Exception as e:
            continue
    
    print(f"❌ Workday: No valid site found")
    print(f"   Tried sites: {', '.join(sites)}")
    print(f"   Manual check: https://{tenant}.{wd}.myworkdayjobs.com/")
    return False


def detect_job_board(company):
    """Try to detect job board from careers page."""
    try:
        # Try common career page URLs
        urls = [
            f"https://{company}.com/careers",
            f"https://www.{company}.com/careers",
            f"https://{company}.com/jobs",
            f"https://careers.{company}.com",
        ]
        
        for url in urls:
            try:
                r = requests.get(url, headers=UA, timeout=10, allow_redirects=True)
                if r.status_code == 200:
                    html = r.text.lower()
                    
                    if "greenhouse" in html or "boards.greenhouse" in html:
                        print(f"🔍 Detected: Greenhouse (from {url})")
                        return "greenhouse"
                    elif "lever.co" in html or "jobs.lever" in html:
                        print(f"🔍 Detected: Lever (from {url})")
                        return "lever"
                    elif "myworkdayjobs.com" in html:
                        print(f"🔍 Detected: Workday (from {url})")
                        return "workday"
                    elif "icims.com" in html:
                        print(f"🔍 Detected: iCIMS (from {url})")
                        return "icims"
                    elif "taleo.net" in html:
                        print(f"🔍 Detected: Oracle Taleo (from {url})")
                        return "taleo"
                    else:
                        print(f"🔍 Found careers page: {url}")
                        print(f"   Unable to detect job board type")
                        print(f"   Check manually or inspect Network tab")
            except:
                continue
    except Exception as e:
        print(f"⚠️  Detection error: {e}")
    
    return None


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_company.py <company-slug>")
        print("\nExamples:")
        print("  python test_company.py stripe          # Test Greenhouse")
        print("  python test_company.py cred            # Test Lever")
        print("  python test_company.py adobe wd5 external_experienced  # Test Workday")
        print("\nOptions:")
        print("  --detect <domain>  Try to auto-detect job board type")
        sys.exit(1)
    
    if sys.argv[1] == "--detect":
        if len(sys.argv) < 3:
            print("Error: --detect requires a domain")
            sys.exit(1)
        detect_job_board(sys.argv[2])
        sys.exit(0)
    
    company = sys.argv[1]
    
    print(f"\n🔍 Testing job boards for: {company}\n")
    print("=" * 60)
    
    # Test all platforms
    gh = test_greenhouse(company)
    print()
    
    lv = test_lever(company)
    print()
    
    if len(sys.argv) >= 4:
        # Workday with specific params
        wd = sys.argv[2] if len(sys.argv) > 2 else "wd5"
        site = sys.argv[3] if len(sys.argv) > 3 else None
        test_workday(company, wd, site)
    else:
        # Workday auto-detect
        test_workday(company)
    
    print("\n" + "=" * 60)
    
    if not (gh or lv):
        print("\n💡 TIP: Try auto-detection:")
        print(f"   python test_company.py --detect {company}")
        print("\n💡 Or manually check:")
        print(f"   https://{company}.com/careers")
        print(f"   https://careers.{company}.com")


if __name__ == "__main__":
    main()
