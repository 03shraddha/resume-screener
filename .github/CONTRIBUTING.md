# Contributing

Back to the [README](../README.md).

## Setup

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
(1) [Skill category 1], e.g. core domain tools or platforms;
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

## Project structure

```
.
├── pipeline.py          # main script
├── requirements.txt     # python dependencies
├── .env.example         # template for your API key
├── .gitignore           # keeps secrets, PDFs, and output out of git
└── README.md
```

## Cost estimate

uses `gpt-4o-mini`. a batch of ~25 resumes typically costs well under $0.10 in API credits.

## Customisation ideas

- swap `gpt-4o-mini` for `gpt-4o` in `pipeline.py` if you want higher-quality extraction on complex resumes
- add a `MIN_SCORE_THRESHOLD` to auto-filter the output sheet
- extend the excel formatter with additional conditional formatting rules
- point `RESUME_DIR` to a different folder to screen multiple batches without moving files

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

## How the pieces fit

Everything lives in `pipeline.py`. The two passes are described in the [README](../README.md).

| Function | Job |
|----------|-----|
| `extract_text` | Reads the text of one PDF with pdfplumber |
| `extract_resume_data` | Pass 1: asks `gpt-4o-mini` for the facts of one resume |
| `score_candidates` | Pass 2: asks `gpt-4o-mini` to score all candidates in one call |
| `format_excel` | Colours, widths, frozen header row and wrapped text |
| `main` | Finds the PDFs, runs both passes, writes `resume_analysis.xlsx` |

## Order of work

1. Edit the configuration block near the top of `pipeline.py`.
2. Put the PDFs in the folder of `pipeline.py`.
3. Run `python pipeline.py`.
