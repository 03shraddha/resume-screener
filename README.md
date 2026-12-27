<table align="right"><tr><td><img width="400" src="docs/demo.gif" alt="Script scores three made-up resumes and explains the top match"><br><sub>Three made-up resumes, run on <code>sarvam-105b</code> instead of<br><code>gpt-4o-mini</code>. <code>show.py</code> is a demo helper that prints the<br>top row of the Excel report.</sub></td></tr></table>

# ai resume screener

a relative had 25+ resume PDFs to screen before monday — conducting interviews at an IIT, on a weekend. to save them time (and earn family AI hero points), i built this in ~30 minutes.

- reads every PDF and extracts structured data
- pulls experience relevant to the role from each resume
- scores and ranks candidates comparatively — not in isolation
- generates interview questions tailored to each person's background
- outputs everything into a colour-coded excel report

**cost: under $1 in API usage.**

also a small reminder that even top companies recruiting at top colleges have someone manually reading through a stack of PDFs, making judgment calls, under time pressure, on a weekend. this just makes that faster and more consistent.

---

## what it does

**pass 1 — extract**
reads every PDF in the folder and asks the AI to pull out:
- a skills summary (only categories actually present in the resume)
- top 5 candidate strengths (grounded in real projects from the resume)
- 5 tailored interview questions (specific to that person's background)
- a one-line domain-relevance summary

results are cached to `.resume_cache.json` so re-runs don't re-call the API for resumes already processed.

**pass 2 — rank**
sends all candidates to the AI in one batch for comparative scoring. forces a spread — no grade inflation, no everyone-gets-a-7. each candidate gets:
- a relevance flag: `Relevant` / `Partially Relevant` / `Not Relevant`
- a score out of 10
- a 50–80 word justification with specific evidence

**output**
a formatted excel file (`resume_analysis.xlsx`) with alternating row colours, colour-coded fit flags (green / yellow / red), frozen header row, and wrapped text.

---

## setup

### 1. clone and install dependencies

```bash
git clone <your-repo-url>
cd <repo-folder>
pip install -r requirements.txt
```

### 2. add your openai API key

```bash
cp .env.example .env
```

open `.env` and replace `your-openai-api-key-here` with your actual key from [platform.openai.com](https://platform.openai.com/api-keys).

### 3. configure for your role

open `pipeline.py` and edit the **configuration** block near the top:

```python
RECRUITER_PERSONA = "a senior technical recruiter specializing in [YOUR DOMAIN] engineering"
TEAM_NAME         = "[YOUR TEAM NAME]"
SKILL_CATEGORIES  = """
(1) [Skill category 1] — e.g. core domain tools or platforms;
...
"""
DOMAIN_EXPERIENCE_LABEL = "[domain]-relevant experience"
```

also fill in the scoring tier descriptions to match what "good" looks like for your role:

```python
SCORE_TIER_HIGH    = "Hands-on experience directly central to the role with strong outcomes"
SCORE_TIER_MID     = "Solid candidate with adjacent or transferable domain experience"
# ... etc.
```

### 4. drop in your resumes

put all candidate PDF resumes into the same folder as `pipeline.py`.

### 5. run

```bash
python pipeline.py
```

the output `resume_analysis.xlsx` will appear in the same folder.

---

## project structure

```
.
├── pipeline.py          # main script
├── requirements.txt     # python dependencies
├── .env.example         # template for your API key
├── .gitignore           # keeps secrets, PDFs, and output out of git
└── README.md
```

---

## cost estimate

uses `gpt-4o-mini`. a batch of ~25 resumes typically costs well under $0.10 in API credits.

---

## customisation ideas

- swap `gpt-4o-mini` for `gpt-4o` in `pipeline.py` if you want higher-quality extraction on complex resumes
- add a `MIN_SCORE_THRESHOLD` to auto-filter the output sheet
- extend the excel formatter with additional conditional formatting rules
- point `RESUME_DIR` to a different folder to screen multiple batches without moving files

---

## requirements

- python 3.10+
- openai API key

```
openai
pandas
openpyxl
pdfplumber
python-dotenv
```
