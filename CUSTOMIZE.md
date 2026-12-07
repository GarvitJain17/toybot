# 🎨 Customize Your Job Filters

Easy ways to filter jobs BEFORE they notify you!

---

## **Quick Filters (Edit bot.py)**

### **1. Monitor Only Favorite Companies**

Edit `bot.py` **lines 17-26**:

```python
# Set to False to enable filtering
ALL_COMPANIES = False

# Only these companies will send notifications
FAVORITE_COMPANIES = [
    "stripe", "razorpay", "groww", "zerodha", "cred",
    "databricks", "cloudflare", "swiggy", "meesho",
    "discord", "reddit", "amazon"  # Add your favorites!
]
```

**Restart the bot** and only these companies will be checked!

---

### **2. Adjust Experience Level**

Edit `bot.py` **lines 28-30**:

```python
MY_YEARS = 2              # Jobs requiring > 3 years will be filtered out
MIN_SKILL_SCORE = 3       # Must match at least 3 of your skills
MIN_FIT = 7               # AI score must be ≥ 7/10 to notify
```

**Change these to:**
- Get **more jobs**: `MIN_FIT = 5`, `MIN_SKILL_SCORE = 1`
- Get **fewer, better jobs**: `MIN_FIT = 8`, `MIN_SKILL_SCORE = 5`

---

### **3. Filter by Location**

Edit `bot.py` **lines 56-60**:

**Only Bangalore:**
```python
LOC = re.compile(r"bangalore|bengaluru", re.I)
```

**Only Remote:**
```python
LOC = re.compile(r"remote", re.I)
```

**Bangalore OR Remote:**
```python
LOC = re.compile(r"bangalore|bengaluru|remote", re.I)
```

---

### **4. Adjust Title Filters**

Edit `bot.py` **lines 42-55**:

**Want more jobs? Make WANT more inclusive:**
```python
WANT = re.compile(
    r"software engineer|sde|backend|frontend|full.?stack|developer",
    re.I
)
```

**Skip certain roles:**
```python
SKIP = re.compile(
    r"senior|sr\b|staff|principal|lead|manager|intern|contractor",
    re.I
)
```

---

### **5. Update Your Skills**

Edit `bot.py` **lines 65-70**:

```python
SKILLS = [
    "java", "spring boot", "python", "fastapi",  # Your primary skills
    "aws", "kubernetes", "docker",               # Your DevOps skills
    "microservices", "redis", "postgres",        # Backend skills
    "react", "typescript",                       # Frontend skills (if any)
]
```

Jobs are scored by how many of YOUR skills they mention!

---

### **6. Update Your Profile (for AI scoring)**

Edit `bot.py` **lines 72-75**:

```python
PROFILE = """
Software Engineer with 2 years experience.
Skills: Java, Spring Boot, Python, FastAPI, AWS, Kubernetes, Docker.
Looking for: Backend/Full-stack SDE roles, 0-3 years experience, India/Remote.
Prefer: Product companies, good work-life balance, learning opportunities.
Avoid: Senior roles, management positions.
"""
```

The AI uses this to score job fit!

---

## **Examples:**

### **Example 1: Only Top 5 Companies, High Bar**

```python
ALL_COMPANIES = False
FAVORITE_COMPANIES = ["stripe", "databricks", "razorpay", "groww", "cred"]
MIN_FIT = 8
MIN_SKILL_SCORE = 4
```

**Result:** Very few notifications, only excellent matches from top companies

---

### **Example 2: Many Companies, Lower Bar**

```python
ALL_COMPANIES = True
MIN_FIT = 5
MIN_SKILL_SCORE = 2
```

**Result:** Many notifications, cast a wide net

---

### **Example 3: Remote-Only, All Companies**

```python
ALL_COMPANIES = True
LOC = re.compile(r"remote", re.I)
MIN_FIT = 6
```

**Result:** Only remote jobs, all companies, decent fit

---

## **After Editing:**

1. **Stop the bot** (Ctrl+C)
2. **Restart it**: `python bot.py`
3. Wait for next run (15 min)

---

## **Test Your Filters:**

Want to see what jobs match without waiting?

```python
python
>>> import bot
>>> jobs = bot.greenhouse()  # Test Greenhouse
>>> print(f"Found {len(jobs)} jobs")
>>> jobs = bot.lever()        # Test Lever
>>> print(f"Found {len(jobs)} jobs")
```

---

## **Quick Reference:**

| Setting | More Jobs | Fewer Jobs |
|---------|-----------|------------|
| `MIN_FIT` | 5 | 9 |
| `MIN_SKILL_SCORE` | 1 | 5 |
| `MY_YEARS` | 5 | 1 |
| `ALL_COMPANIES` | True | False |
| Companies | 150+ | 5-10 |

---

**Restart the bot after any changes!** 🚀
