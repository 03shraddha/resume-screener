# AI Resume Screener

a relative had 25+ resume PDFs to screen before monday — conducting interviews at an IIT, on a weekend. to save them time (and earn family AI hero points), i built this in ~30 minutes.

- reads every PDF and extracts structured data
- pulls experience relevant to the role from each resume
- scores and ranks candidates comparatively — not in isolation
- generates interview questions tailored to each person's background
- outputs everything into a colour-coded Excel report

**cost: under $1 in API usage.**

also a small reminder that even top companies recruiting at top colleges have someone manually reading through a stack of PDFs, making judgment calls, under time pressure, on a weekend. this just makes that faster and more consistent.

---

## What it does

**Pass 1 — Extract**
Reads every PDF in the folder and asks the AI to pull out:
- A skills summary (only categories actually present in the resume)
- Top 5 candidate strengths (grounded in real projects from the resume)
- 5 tailored interview questions (specific to that person's background)
- A one-line domain-relevance summary

Results are cached to `.resume_cache.json` so re-runs don't re-call the API for resumes already processed.

**Pass 2 — Rank**
Sends all candidates to the AI in one batch for comparative scoring. Forces a spread — no grade inflation, no everyone-gets-a-7. Each candidate gets:
- A relevance flag: `Relevant` / `Partially Relevant` / `Not Relevant`
- A score out of 10
- A 50–80 word justification with specific evidence

**Output**
A formatted Excel file (`resume_analysis.xlsx`) with alternating row colours, colour-coded fit flags (green / yellow / red), frozen header row, and wrapped text.

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd <repo-folder>
pip install -r requirements.txt
```

### 2. Add your OpenAI API key

```bash
cp .env.example .env
```

Open `.env` and replace `your-openai-api-key-here` with your actual key from [platform.openai.com](https://platform.openai.com/api-keys).

### 3. Configure for your role

Open `pipeline.py` and edit the **Configuration** block near the top:

```python
RECRUITER_PERSONA = "a senior technical recruiter specializing in [YOUR DOMAIN] engineering"
TEAM_NAME         = "[YOUR TEAM NAME]"
SKILL_CATEGORIES  = """
(1) [Skill category 1] — e.g. core domain tools or platforms;
...
"""
DOMAIN_EXPERIENCE_LABEL = "[domain]-relevant experience"
```

Also fill in the scoring tier descriptions to match what "good" looks like for your role:

```python
SCORE_TIER_HIGH    = "Hands-on experience directly central to the role with strong outcomes"
SCORE_TIER_MID     = "Solid candidate with adjacent or transferable domain experience"
# ... etc.
```

### 4. Drop in your resumes

Put all candidate PDF resumes into the same folder as `pipeline.py`.

### 5. Run

```bash
python pipeline.py
```

The output `resume_analysis.xlsx` will appear in the same folder.

---

## Project structure

```
.
├── pipeline.py          # Main script
├── requirements.txt     # Python dependencies
├── .env.example         # Template for your API key
├── .gitignore           # Keeps secrets, PDFs, and output out of git
└── README.md
```

---

## Cost estimate

Uses `gpt-4o-mini`. A batch of ~25 resumes typically costs well under $0.10 in API credits.

---

## Customisation ideas

- Swap `gpt-4o-mini` for `gpt-4o` in `pipeline.py` if you want higher-quality extraction on complex resumes
- Add a `MIN_SCORE_THRESHOLD` to auto-filter the output sheet
- Extend the Excel formatter with additional conditional formatting rules
- Point `RESUME_DIR` to a different folder to screen multiple batches without moving files

---

## Requirements

- Python 3.10+
- OpenAI API key

```
openai
pandas
openpyxl
pdfplumber
python-dotenv
```
