"""
Job scraper core: sources, filters, LLM scoring, and Telegram notifications.
Can run standalone or be imported by Lambda handler.
"""
import os, re, sys, json, time, html, sqlite3, logging, requests
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("jobbot")

# ---- Configuration ----
TOKEN = os.environ.get("TG_TOKEN", "")
CHAT = os.environ.get("TG_CHAT", "")
GEMINI_KEY = os.environ.get("GEMINI_KEY", "")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-exp")
INTERVAL = int(os.environ.get("INTERVAL", "900"))        # 15 minutes
MY_YEARS = int(os.environ.get("MY_YEARS", "3"))  # target 0-3 yr roles (Garvit: 2 yrs exp, ASDE-2)
MIN_SCORE = int(os.environ.get("MIN_SKILL_SCORE", "3"))
MIN_FIT = int(os.environ.get("MIN_FIT", "7"))
UA = {"User-Agent": "Mozilla/5.0 (jobbot personal use)"}

# ---- Customize these for your job search ----

# Set to True to enable ALL companies, False to use filtered list below
ALL_COMPANIES = False

# If ALL_COMPANIES=False, only these companies will be monitored
FAVORITE_COMPANIES = [
    # Indian product startups
    "razorpay", "groww", "zerodha", "cred", "swiggy", "meesho",
    "zomato", "dream11", "phonepe", "bharatpe", "jupiter", "slice",
    "urban-company", "urbanco", "licious", "rebel-foods", "sharechat",
    "moengage", "clevertap", "chargebee", "freshworks", "browserstack",
    "druva", "innovaccer", "gokwik", "shiprocket", "delhivery",
    "darwinbox", "leadsquared", "khatabook", "smallcase", "fi", "niyo",
    "cashfree", "instamojo", "fampay", "porter", "loadshare", "shadowfax",
    "capillarytech", "exotel", "wingify", "hasura", "postman", "apna",
    "unacademy", "upgrad", "classplus", "1mg", "pharmeasy", "practo",
    "acko", "turtlemint", "ditto", "ofbusiness", "moglix", "udaan",
    # Global tech with India presence
    "stripe", "databricks", "cloudflare", "airbnb", "notion", "figma",
    "canva", "github", "gitlab", "coinbase", "ramp", "discord",
    "reddit", "duolingo", "hashicorp", "elastic", "mongodb", "confluent",
    "airtable", "brex", "rippling", "grammarly", "miro", "vercel",
    "linear", "retool", "webflow", "amplitude", "datadog",
]

# Greenhouse-based companies (Global + Indian)
GREENHOUSE = [
    # Global tech giants with India presence
    "stripe", "databricks", "cloudflare", "airbnb", "postman", "notion", "figma", 
    "canva", "github", "gitlab", "snap", "coinbase", "robinhood", "ramp",
    "discord", "dropbox", "reddit", "pinterest", "duolingo", "roblox", 
    "hashicorp", "elastic", "mongodb", "confluent",
    
    # Indian unicorns & major startups
    "razorpay", "groww", "zerodha", "urbanco", "rebel-foods", "blackbuck",
    "licious", "nykaa", "policybazaar", "freshworks", "chargebee", "browserstack",
    "innovaccer", "capillarytech", "druva", "icertis", "udaan", "ofbusiness",
    "apna", "moglix", "sharechat", "dailyhunt", "glance", "inmobi",
    
    # Indian mid-stage product companies
    "clevertap", "exotel", "zenoti", "unacademy", "upgrad",
    "vedantu", "curefit", "dunzo", "lendingkart", "khatabook", "smallcase",
    "gokwik", "shiprocket", "delhivery", "loadshare", "shadowfax",
    "moengage", "wingify", "hasura", "postman", "haptik", "darwinbox",
    
    # Fintech startups
    "razorpay", "cashfree", "payu", "instamojo", "mobikwik", "fampay",
    "jupiter", "fi", "niyo", "freo", "slice", "kredivo",
    
    # E-commerce & Logistics
    "meesho", "licious", "bigbasket", "blinkit", "swiggy", "dunzo",
    "shiprocket", "delhivery", "loadshare", "shadowfax", "porter",
    
    # Edtech
    "unacademy", "upgrad", "vedantu", "byjus", "toppr", "classplus",
    
    # Healthcare & Insurance  
    "1mg", "pharmeasy", "practo", "pristyncare", "acko", "digit",
    "policybazaar", "turtlemint", "ditto",
    
    # Enterprise SaaS
    "freshworks", "clevertap", "chargebee", "capillarytech", "exotel",
    "zenoti", "darwinbox", "leadsquared", "whatfix", "sprinklr"
]

# Lever-based companies
LEVER = [
    # Indian startups on Lever
    "cred", "meesho", "gojek", "swiggy", "zomato", "flipkart", 
    "paytm", "phonepe", "bharatpe", "jupiter", "slice", "dream11",
    "ola", "oyo", "urban-company", "licious", "rebel-foods",
    
    # Global unicorns with India ops
    "instacart", "doordash", "faire", "gusto", "lattice", "affirm",
    "plaid", "checkr", "airtable", "brex", "chime", "rippling",
    "benchling", "grammarly", "miro", "superhuman", "vercel", "linear",
    "retool", "webflow", "zapier", "calendly", "amplitude",
    
    # Cloud & Infrastructure
    "datadog", "cloudflare", "hashicorp", "confluent", "snowflake",
    "databricks", "cockroach", "planetscale"
]

# Workday instances
WORKDAY = [
    # Big tech
    ("adobe", "wd5", "external_experienced"),
    ("nvidia", "wd5", "NVIDIAExternalCareerSite"),
    ("salesforce", "wd12", "External_Career_Site"),
    ("oracle", "wd5", "ExternalCareerSite"),
    ("intuit", "wd5", "IntuitCareers"),
    ("walmart", "wd5", "walmartexternal"),
    ("walmart", "wd5", "walmartlabs"),
    ("servicenow", "wd5", "servicenow_jobs"),
    ("vmware", "wd5", "vmware"),
    ("cisco", "wd5", "external"),
    ("qualcomm", "wd5", "qualcomm_external_career_site"),
    ("dell", "wd5", "External"),
    ("paypal", "wd5", "PayPalCareers"),
    ("ebay", "wd5", "eBayCareers"),
]

AMAZON_QUERY = "software development engineer"

# Custom career pages (companies using their own systems)
# Format: (company_name, search_keyword, location_filter)
CUSTOM_COMPANIES = [
    # Will be implemented as custom scrapers
    # ("google", "Software Engineer", "India"),
    # ("meta", "Software Engineer", "India"),
    # ("apple", "Software Engineer", "India"),
    # ("netflix", "Software Engineer", "India"),
    # ("uber", "Software Engineer", "India"),
    # ("shopify", "Software Engineer", "India"),
    # ("atlassian", "Software Engineer", "India"),
    # ("zoho", "Software Engineer", "India"),
]

# Title filters — matched to Garvit's target roles
WANT = re.compile(
    r"software (development |developer )?engineer|\bsde\b|backend|back.end|full.?stack"
    r"|\bjava\b|\bpython\b|spring boot|fastapi|platform engineer|application engineer"
    r"|software developer|api (engineer|developer)|node(\.js)? (engineer|developer)"
    r"|\bgo\b (engineer|developer)|golang|scala|kotlin"
    r"|product engineer|systems? engineer|cloud engineer|devops engineer",
    re.I
)
# NOTE: removed \b[3-9]\b — it was falsely blocking "Python 3", "Java 8", "React 18" job titles
SKIP = re.compile(
    r"\bsenior\b|\bsr\.?\b|\bstaff\b|\bprincipal\b|\blead\b|\bmanager\b|\barchitect\b"
    r"|\bintern\b|\bdirector\b|head of|\bvp\b|\biii\b|\biv\b|\bfellow\b"
    r"|\bL[3-9]\b|\bE[3-9]\b|\bIC[3-9]\b|\bSDE-?[3-9]\b|\bSDEI{2,}\b",
    re.I
)

# Location filter
LOC = re.compile(
    r"india|remote|gurgaon|gurugram|noida|delhi|ncr|bengaluru|bangalore"
    r"|hyderabad|pune|mumbai|chennai|\d+\s+locations",
    re.I
)

# Skills for description scoring — matched to Garvit's actual stack
SKILLS = [
    # Core languages
    "java", "python", "javascript", "typescript", "node",
    # Backend / APIs
    "spring boot", "spring", "fastapi", "rest", "graphql", "microservice",
    # Cloud & infra
    "aws", "kubernetes", "docker", "eks", "ecs", "terraform", "jenkins",
    # Data & messaging
    "postgres", "postgresql", "redis", "kafka", "sqs", "mongodb", "elasticsearch",
    # Observability / AI
    "prometheus", "grafana", "datadog", "llm", "mcp", "rag", "agentic",
    # Frontend
    "react",
]

# Your profile for LLM fit scoring
PROFILE = """Garvit Jain — Associate SDE-2 at Publicis Sapient, NIT Kurukshetra (IT, 8.58 CGPA, 2025).
2+ years building production microservices end-to-end.
Strong: Java, Spring Boot, Python, FastAPI, Node.js, TypeScript, REST, GraphQL, microservices,
event-driven architecture (Kafka, SQS), AWS (EKS, ECS, ECR, RDS, S3, Secrets Manager),
Kubernetes, Docker, Terraform, Jenkins, GitLab CI/CD, PostgreSQL, MongoDB, Redis, Elasticsearch,
Prometheus, Grafana, Datadog, JMeter, LLM APIs, RAG, MCP, agentic systems, React.
Notable: 2000+ req/sec at <200ms latency, real-time SSE log streaming, agentic AI pipelines,
AEM cloud migration (1400+ components), schema-dependency analysis, CI/CD with SonarQube gates.
Wants: SDE / backend / full-stack / platform engineer roles, 0–3 years experience level,
India (Gurgaon/Bangalore/Noida/Hyderabad/Pune/Remote). No senior/staff/principal/lead roles."""


# ---- Utilities ----
def clean(t):
    """Strip HTML and normalize whitespace."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(t or ""))).strip()


def parse_ts(v):
    """Best-effort posted time -> epoch seconds; 0 if unknown."""
    try:
        if v in (None, ""):
            return 0
        # Already epoch (seconds or milliseconds)
        if isinstance(v, (int, float)) or str(v).isdigit():
            v = int(v)
            return v // 1000 if v > 10**11 else v
        
        v = str(v).strip()
        
        # Relative: "2 days ago", "3+ days"
        m = re.search(r"(\d+)\+?\s*day", v, re.I)
        if m:
            return int(time.time()) - int(m.group(1)) * 86400
        
        if re.search(r"today", v, re.I):
            return int(time.time())
        if re.search(r"yesterday", v, re.I):
            return int(time.time()) - 86400
        
        # Absolute dates
        for fmt in ("%B %d, %Y", "%Y-%m-%d"):
            try:
                s = v[:20] if fmt == "%B %d, %Y" else v[:10]
                return int(datetime.strptime(s, fmt).replace(tzinfo=timezone.utc).timestamp())
            except ValueError:
                pass
        
        # ISO 8601
        return int(datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp())
    except Exception:
        return 0


def ago(ts):
    """Human-readable time ago."""
    if not ts:
        return "unknown"
    d = (int(time.time()) - ts) // 86400
    if d <= 0:
        return "today"
    if d == 1:
        return "yesterday"
    return f"{d}d ago"


# ---- Job Sources ----
def greenhouse():
    """Scrape Greenhouse boards."""
    out = []
    boards = GREENHOUSE if ALL_COMPANIES else [b for b in GREENHOUSE if b in FAVORITE_COMPANIES]
    for board in boards:
        try:
            r = requests.get(
                f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true",
                headers=UA, timeout=20
            )
            r.raise_for_status()
            for j in r.json().get("jobs", []):
                out.append((
                    f"gh{j['id']}",
                    j["title"],
                    board,
                    (j.get("location") or {}).get("name", ""),
                    j["absolute_url"],
                    clean(j.get("content")),
                    parse_ts(j.get("first_published") or j.get("updated_at"))
                ))
        except Exception as e:
            log.warning("greenhouse %s: %s", board, e)
    return out


def lever():
    """Scrape Lever boards."""
    out = []
    companies = LEVER if ALL_COMPANIES else [c for c in LEVER if c in FAVORITE_COMPANIES]
    for company in companies:
        try:
            r = requests.get(
                f"https://api.lever.co/v0/postings/{company}?mode=json",
                headers=UA, timeout=20
            )
            r.raise_for_status()
            for j in r.json():
                out.append((
                    f"lv{j['id']}",
                    j["text"],
                    company,
                    (j.get("categories") or {}).get("location", ""),
                    j["hostedUrl"],
                    j.get("descriptionPlain", ""),
                    parse_ts(j.get("createdAt"))
                ))
        except Exception as e:
            log.warning("lever %s: %s", company, e)
    return out


def workday():
    """Scrape Workday instances."""
    out = []
    for tenant, wd, site in WORKDAY:
        try:
            base = f"https://{tenant}.{wd}.myworkdayjobs.com"
            r = requests.post(
                f"{base}/wday/cxs/{tenant}/{site}/jobs",
                headers=UA, timeout=20,
                json={"limit": 20, "offset": 0, "searchText": "software engineer"}
            )
            r.raise_for_status()
            for j in r.json().get("jobPostings", []):
                out.append((
                    f"wd{tenant}{j['externalPath']}",
                    j["title"],
                    tenant,
                    j.get("locationsText", ""),
                    f"{base}/{site}{j['externalPath']}",
                    "",  # Workday doesn't return description in search
                    parse_ts(j.get("postedOn"))
                ))
        except Exception as e:
            log.warning("workday %s: %s", tenant, e)
    return out


def amazon():
    """Scrape Amazon jobs."""
    try:
        r = requests.get(
            "https://www.amazon.jobs/en/search.json",
            headers=UA, timeout=20,
            params={
                "base_query": AMAZON_QUERY,
                "loc_query": "India",
                "result_limit": 30,
                "sort": "recent"
            }
        )
        r.raise_for_status()
        return [
            (
                f"am{j['id_icims']}",
                j["title"],
                "Amazon",
                j.get("normalized_location", ""),
                "https://www.amazon.jobs" + j["job_path"],
                clean((j.get("description") or "") + " " + (j.get("basic_qualifications") or "")),
                parse_ts(j.get("posted_date"))
            )
            for j in r.json().get("jobs", [])
        ]
    except Exception as e:
        log.warning("amazon: %s", e)
        return []


def remoteok():
    """Scrape Remote OK."""
    try:
        r = requests.get("https://remoteok.com/api", headers=UA, timeout=20)
        r.raise_for_status()
        jobs = r.json()
        # First item is metadata, skip it
        return [
            (
                f"rok{j['id']}",
                j["position"],
                j["company"],
                "Remote",
                j["url"],
                clean(j.get("description")),
                parse_ts(j.get("epoch") or j.get("date"))
            )
            for j in jobs[1:]
        ]
    except Exception as e:
        log.warning("remoteok: %s", e)
        return []


def google():
    """Scrape Google Careers."""
    try:
        r = requests.get(
            "https://www.google.com/about/careers/applications/jobs/results",
            headers=UA, timeout=20,
            params={
                "employment_type": "FULL_TIME",
                "location": "India",
                "q": "Software Engineer",
                "sort_by": "date"
            }
        )
        r.raise_for_status()
        # Google returns HTML, would need parsing - placeholder for now
        # For production, use their unofficial API or parse HTML
        return []
    except Exception as e:
        log.warning("google: %s", e)
        return []


def microsoft():
    """Scrape Microsoft Careers."""
    try:
        r = requests.post(
            "https://gcsservices.careers.microsoft.com/search/api/v1/search",
            headers={**UA, "Content-Type": "application/json"},
            timeout=20,
            json={
                "lang": "en_us",
                "pgSz": 20,
                "pgNm": 1,
                "oby": "updated",
                "obyd": "desc",
                "filters": [{"fNm": "country", "fVals": ["India"]}]
            }
        )
        r.raise_for_status()
        data = r.json()
        return [
            (
                f"ms{j['jobId']}",
                j["title"],
                "Microsoft",
                j.get("location", ""),
                f"https://careers.microsoft.com/us/en/job/{j['jobId']}",
                clean(j.get("descriptionTeaser", "")),
                parse_ts(j.get("postingDate"))
            )
            for j in data.get("operationResult", {}).get("result", {}).get("jobs", [])
        ]
    except Exception as e:
        log.warning("microsoft: %s", e)
        return []


def atlassian():
    """Scrape Atlassian Careers."""
    try:
        r = requests.get(
            "https://jobs.lever.co/atlassian",
            headers=UA, timeout=20
        )
        # Atlassian uses Lever, but at their own domain
        # Would need HTML parsing or use Lever API
        return []
    except Exception as e:
        log.warning("atlassian: %s", e)
        return []


def linkedin_jobs():
    """Scrape LinkedIn Jobs (requires auth, placeholder)."""
    # LinkedIn heavily rate-limits and requires authentication
    # Consider using their official API or a third-party service
    return []


def instahyre():
    """Scrape Instahyre (Indian job platform)."""
    try:
        r = requests.get(
            "https://www.instahyre.com/api/jobs/",
            headers=UA, timeout=20,
            params={
                "experience": "0-3",
                "location": "India",
                "job_type": "full_time"
            }
        )
        r.raise_for_status()
        # Would need to verify API structure
        return []
    except Exception as e:
        log.warning("instahyre: %s", e)
        return []


def wellfound():
    """Scrape Wellfound (formerly AngelList Talent)."""
    try:
        # Wellfound requires complex GraphQL queries
        # Placeholder for now
        return []
    except Exception as e:
        log.warning("wellfound: %s", e)
        return []


def ycombinator():
    """Scrape YC Work at a Startup."""
    try:
        r = requests.get(
            "https://www.ycombinator.com/api/v1/jobs",
            headers=UA, timeout=20,
            params={
                "location": "India",
                "role": "Engineering"
            }
        )
        r.raise_for_status()
        return [
            (
                f"yc{j['id']}",
                j["title"],
                j.get("company", {}).get("name", "Unknown"),
                j.get("location", ""),
                j.get("url", ""),
                clean(j.get("description", "")),
                parse_ts(j.get("created_at"))
            )
            for j in r.json().get("jobs", [])
        ]
    except Exception as e:
        log.warning("ycombinator: %s", e)
        return []


def naukri():
    """Scrape Naukri.com (India's largest job portal)."""
    try:
        # Naukri API requires complex headers and auth
        # This is a placeholder - implement if API access is available
        # Alternative: Use web scraping with BeautifulSoup
        return []
    except Exception as e:
        log.warning("naukri: %s", e)
        return []


def instahyre():
    """Scrape Instahyre (curated Indian startup jobs)."""
    try:
        # Instahyre has an unofficial API
        r = requests.get(
            "https://www.instahyre.com/api/employer/jobs/",
            headers=UA, timeout=20,
            params={
                "experience_min": 0,
                "experience_max": 3,
                "locations": "India",
                "job_type": "full_time"
            }
        )
        if r.status_code == 200:
            data = r.json()
            return [
                (
                    f"ih{j['id']}",
                    j.get("title", ""),
                    j.get("company_name", ""),
                    j.get("location", ""),
                    f"https://www.instahyre.com/job/{j.get('slug', '')}/",
                    clean(j.get("job_description", "")),
                    parse_ts(j.get("created_at"))
                )
                for j in data.get("results", [])
            ]
    except Exception as e:
        log.warning("instahyre: %s", e)
    return []


def cutshort():
    """Scrape Cutshort.io (Indian startup jobs)."""
    try:
        # Cutshort uses GraphQL API
        # This is a placeholder - implement if API structure is known
        return []
    except Exception as e:
        log.warning("cutshort: %s", e)
        return []


def wellfound():
    """Scrape Wellfound (formerly AngelList Talent)."""
    try:
        # Wellfound uses complex GraphQL queries
        # This is a placeholder - implement if needed
        return []
    except Exception as e:
        log.warning("wellfound: %s", e)
        return []


def otta():
    """Scrape Otta.com (startup jobs)."""
    try:
        # Otta requires authentication
        # This is a placeholder
        return []
    except Exception as e:
        log.warning("otta: %s", e)
        return []


# Active sources (comment out slow/unreliable ones)
SOURCES = (
    greenhouse,       # 100+ companies
    lever,            # 30+ companies  
    workday,          # 14+ companies
    amazon,           # Amazon India jobs
    remoteok,         # Remote jobs
    microsoft,        # Microsoft India
    ycombinator,      # YC startups
    instahyre,        # Indian startups (if API works)
    # google,         # Needs HTML parsing
    # atlassian,      # Needs HTML parsing
    # linkedin_jobs,  # Needs OAuth auth
    # naukri,         # Needs complex auth
    # cutshort,       # GraphQL not implemented
    # wellfound,      # GraphQL not implemented
    # otta,           # Requires authentication
)


# ---- Filters ----
def min_years(text):
    """Extract minimum years of experience from job description."""
    nums = []
    # Pattern: "3+ years", "2-5 years", "0 to 2 years", "3 years of experience"
    for m in re.finditer(
        r"(\d{1,2})\s*(?:\+|-|–|to|or more)?\s*(?:\d{1,2}\s*)?(?:\+\s*)?"
        r"(?:years?|yrs?)\b(?:\s+of(?:\s+relevant)?\s+experience)?",
        text, re.I
    ):
        v = int(m.group(1))
        if 0 <= v <= 15:  # sanity bounds (0 = freshers welcome)
            nums.append(v)
    # Pattern: "minimum 3 years", "at least 2 years", "min. 4 years"
    for m in re.finditer(
        r"(?:minimum|min\.?|at least)\s+(\d{1,2})\s+(?:years?|yrs?)",
        text, re.I
    ):
        v = int(m.group(1))
        if 0 <= v <= 15:
            nums.append(v)
    return min(nums) if nums else None


def passes(title, loc, desc=""):
    """
    Filter job by title, location, experience, and skills.
    Returns True if job passes all filters.
    """
    # Title filter
    if not WANT.search(title) or SKIP.search(title):
        return False
    
    # Location filter
    if loc and not LOC.search(loc):
        return False
    
    # Description filters (only if we have a meaningful description)
    if len(desc) > 100:  # lowered from 200 to catch more short descriptions
        # Experience filter: allow jobs requiring up to MY_YEARS minimum
        y = min_years(desc)
        if y is not None and y > MY_YEARS:  # strict: no +1 tolerance
            log.debug("skip exp %s yrs: %s", y, title)
            return False
        
        # Skills filter
        if sum(s in desc.lower() for s in SKILLS) < MIN_SCORE:
            return False
    
    return True


def fit(title, company, desc):
    """
    Use LLM to score job fit (0-10) with reasoning.
    Returns: {"score": int, "reason": str}
    """
    prompt = (
        f"Rate how well this job fits the candidate, 0-10.\n"
        f"Candidate: {PROFILE}\n"
        f"Job: {title} at {company}\n"
        f"Description: {desc[:3000]}\n"
        f'Reply with JSON only: {{"score": int, "reason": "max 15 words"}}'
    )
    
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        params={"key": GEMINI_KEY},
        timeout=30,
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0
            }
        }
    )
    r.raise_for_status()
    
    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


# ---- Telegram ----
def notify(text, url=None):
    """Send notification to Telegram with optional Apply button."""
    body = {"chat_id": CHAT, "text": text}
    if url:
        body["reply_markup"] = {
            "inline_keyboard": [[{"text": "Apply 🚀", "url": url}]]
        }
    
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json=body,
        timeout=20
    )
    r.raise_for_status()


# ---- Main Loop (standalone mode) ----
def run_once(db, seed):
    """
    Scrape all sources, filter, optionally score with LLM, and notify.
    Args:
        db: sqlite3 connection
        seed: if True, record jobs but don't notify (first run)
    Returns:
        count of notifications sent
    """
    sent = 0
    for src in SOURCES:
        try:
            jobs = src()
        except Exception as e:
            log.warning("%s failed: %s", src.__name__, e)
            continue
        
        for jid, title, co, loc, url, desc, posted in jobs:
            # Skip if already seen
            if db.execute("select 1 from seen where id=?", (jid,)).fetchone():
                continue
            
            # Mark as seen
            db.execute("insert into seen values(?)", (jid,))
            db.commit()
            
            # Skip if doesn't pass filters
            if seed or not passes(title, loc, desc):
                continue
            
            # Optional LLM scoring
            line = ""
            if GEMINI_KEY and desc:
                try:
                    f = fit(title, co, desc)
                    time.sleep(4)  # Rate limit
                    
                    if f["score"] < MIN_FIT:
                        log.info("low fit %s/10: %s @ %s", f["score"], title, co)
                        continue
                    
                    line = f"\n\n📊 Fit {f['score']}/10: {f['reason']}"
                except Exception as e:
                    log.warning("llm: %s", e)
            
            # Send notification
            try:
                notify(
                    f"🔔 {title}\n🏢 {co} | 📍 {loc} | ⏰ {ago(posted or int(time.time()))}{line}",
                    url
                )
                sent += 1
            except Exception as e:
                log.warning("telegram: %s", e)
    
    log.info("run done, sent %d%s", sent, " (seed)" if seed else "")
    return sent


if __name__ == "__main__":
    if not TOKEN or not CHAT:
        sys.exit("❌ Set TG_TOKEN and TG_CHAT environment variables")
    
    # Test mode
    if "--test" in sys.argv:
        notify("✅ Job bot is alive!", "https://example.com")
        sys.exit("✅ Test message sent")
    
    # Setup database
    db = sqlite3.connect(os.environ.get("DB", "seen.db"))
    db.execute("create table if not exists seen(id text primary key)")
    seed = db.execute("select count(*) from seen").fetchone()[0] == 0
    
    if seed:
        log.info("🌱 First run - recording jobs without notifications")
    
    # Run loop
    try:
        while True:
            run_once(db, seed)
            seed = False
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        log.info("👋 Shutting down...")
        db.close()
