import os
import json
import glob

import pdfplumber
import pandas as pd
from openai import OpenAI
from dotenv import load_dotenv
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── Setup ──────────────────────────────────────────────────────────────────────
load_dotenv()
client = OpenAI()
RESUME_DIR = os.path.dirname(os.path.abspath(__file__))


# ── Configuration — customize these for your hiring context ───────────────────
# Who is doing the evaluation (sets the AI's review lens)
RECRUITER_PERSONA = "a senior technical recruiter specializing in [YOUR DOMAIN] engineering"

# The team / role you're hiring for (shown in comparative scoring prompt)
TEAM_NAME = "[YOUR TEAM NAME]"

# Skill categories relevant to your role — one entry per line.
# The AI will only include a bullet if there's actual evidence in the resume.
SKILL_CATEGORIES = """\
(1) [Skill category 1] — e.g. core domain tools or platforms;
(2) [Skill category 2] — e.g. simulation / analysis software;
(3) [Skill category 3] — e.g. design or modelling tools;
(4) [Skill category 4] — e.g. relevant coursework or theory;
(5) [Skill category 5] — e.g. programming / scripting applied to engineering;
(6) [Skill category 6] — e.g. materials, manufacturing, or methods knowledge;
(7) [Skill category 7] — e.g. domain-adjacent techniques;
(8) [Skill category 8] — e.g. internships or industry exposure."""

# One phrase describing the core hands-on experience you care most about.
# Used to label the domain-fit column and guide the AI's relevance check.
DOMAIN_EXPERIENCE_LABEL = "[domain]-relevant experience"

# Scoring tier descriptions — tune these to reflect your signal/noise tradeoffs.
SCORE_TIER_HIGH     = "Hands-on experience directly central to the role with strong outcomes"
SCORE_TIER_MID      = "Solid candidate with adjacent or transferable domain experience"
SCORE_TIER_GENERAL  = "Generalist background with transferable skills but no direct domain focus"
SCORE_TIER_WEAK     = "Weak fit — related degree or field but projects unrelated to the role"
SCORE_TIER_NONE     = "No meaningful connection to the role or domain"


# ── Pass 1 prompt: extract facts only, no scoring ─────────────────────────────
EXTRACT_PROMPT = f"""You are {RECRUITER_PERSONA}. Extract structured facts from this resume and return ONLY valid JSON with these keys:

{{
  "candidate_name": "<full name>",
  "skills_summary": "<4-6 bullet points starting with '• ', each covering ONE of the following skill categories IF present in the resume. Only include a bullet if there is actual evidence for it — do not invent. Categories to look for:
{SKILL_CATEGORIES}
Total ~50 words.>",
  "bullets": [
    "<specific strength citing an actual project/tool from this resume>",
    "<specific strength citing an actual project/tool from this resume>",
    "<specific strength citing an actual project/tool from this resume>",
    "<specific strength citing an actual project/tool from this resume>",
    "<specific strength citing an actual project/tool from this resume>"
  ],
  "questions": [
    "<technical question grounded in a specific project or experience in this resume>",
    "<technical question grounded in a specific project or experience in this resume>",
    "<technical question grounded in a specific project or experience in this resume>",
    "<technical question grounded in a specific project or experience in this resume>",
    "<technical question grounded in a specific project or experience in this resume>"
  ],
  "domain_relevant_experience": "<1-2 sentences: list ONLY direct {DOMAIN_EXPERIENCE_LABEL}. Write 'None identified' if absent.>"
}}

Rules:
- questions MUST reference only specific projects, tools, or experiences in this resume — no generic questions.
- Return valid JSON only — no markdown, no extra text."""


# ── Pass 2 prompt: comparative scoring across all candidates ──────────────────
# Uses .format(n=..., team_name=...) at call time — keep {{...}} for JSON examples.
RANK_PROMPT = """\
You are a senior recruiter shortlisting candidates for {team_name}. \
You are scoring {n} candidates COMPARATIVELY — their scores must reflect their rank \
relative to each other, not an absolute ceiling.

You will receive a JSON array of candidates, each with a name and a summary of their \
domain-relevant experience.

Return ONLY a valid JSON array (same order, same length) where each element has:
{{
  "candidate_name": "<same name as input>",
  "evaluation_flag": "<exactly one of: Relevant | Partially Relevant | Not Relevant>",
  "relevance_score": <integer 1-10>,
  "justification": "<50-80 words: assess fit for {team_name} with specific evidence. Be direct about gaps.>"
}}

Scoring scale — apply strictly and DISTRIBUTE scores:
- 9-10: {score_high}. Rare — at most 1-2 candidates in a typical batch.
- 7-8: {score_mid}
- 5-6: {score_general}
- 3-4: {score_weak}
- 1-2: {score_none}

Flag rules:
- "Relevant": Direct hands-on experience central to the role. Would add value on day one.
- "Partially Relevant": Transferable skills but no direct domain experience.
- "Not Relevant": General background with little connection to the role.

CRITICAL: You MUST produce a spread of scores. Do NOT give the same score to multiple \
candidates unless they are genuinely identical. The best candidate should score noticeably \
higher than the weakest. Treat this as a forced ranking exercise.

Return valid JSON array only — no markdown, no extra text."""


# ── PDF text extraction ────────────────────────────────────────────────────────
def extract_text(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()


# ── Pass 1: extract facts from a single resume ────────────────────────────────
def extract_resume_data(text: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": EXTRACT_PROMPT},
            {"role": "user", "content": f"Resume text:\n\n{text}"},
        ],
    )
    return json.loads(response.choices[0].message.content)


# ── Pass 2: score all candidates together ─────────────────────────────────────
def score_candidates(candidates: list[dict]) -> list[dict]:
    # Build a compact summary for each candidate for the comparative call
    summaries = [
        {
            "candidate_name": c["candidate_name"],
            "domain_relevant_experience": c.get("domain_relevant_experience", "None identified"),
            "skills_bullets": c.get("bullets", []),
        }
        for c in candidates
    ]

    prompt = RANK_PROMPT.format(
        n=len(candidates),
        team_name=TEAM_NAME,
        score_high=SCORE_TIER_HIGH,
        score_mid=SCORE_TIER_MID,
        score_general=SCORE_TIER_GENERAL,
        score_weak=SCORE_TIER_WEAK,
        score_none=SCORE_TIER_NONE,
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(summaries, indent=2)},
        ],
    )
    # Response is a JSON array, not object — parse directly
    content = response.choices[0].message.content.strip()
    # Strip markdown fences if model adds them despite instructions
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
    return json.loads(content)


# ── Excel formatting ───────────────────────────────────────────────────────────
COLUMN_WIDTHS = {
    "Resume_File":          22,
    "Candidate_Name":       20,
    "Technical_Skills":     38,
    "Strength_1":           40,
    "Strength_2":           40,
    "Strength_3":           40,
    "Strength_4":           40,
    "Strength_5":           40,
    "Interview_Q1":         45,
    "Interview_Q2":         45,
    "Interview_Q3":         45,
    "Interview_Q4":         45,
    "Interview_Q5":         45,
    "Team_Fit":             20,
    "Fit_Score_Out_of_10":  20,
    "Scoring_Rationale":    50,
}

FLAG_FILLS = {
    "Relevant":           PatternFill("solid", fgColor="C6EFCE"),
    "Partially Relevant": PatternFill("solid", fgColor="FFEB9C"),
    "Not Relevant":       PatternFill("solid", fgColor="FFC7CE"),
}


def format_excel(output_path: str, columns: list):
    wb = load_workbook(output_path)
    ws = wb.active

    header_fill    = PatternFill("solid", fgColor="1F4E79")
    header_font    = Font(bold=True, color="FFFFFF", size=11)
    wrap_alignment = Alignment(wrap_text=True, vertical="top")
    thin_border    = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )

    for col_idx, col_name in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font      = header_font
        cell.fill      = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border    = thin_border
        ws.column_dimensions[get_column_letter(col_idx)].width = COLUMN_WIDTHS.get(col_name, 20)

    ws.row_dimensions[1].height = 30

    flag_col_idx = columns.index("Team_Fit") + 1

    for row_idx in range(2, ws.max_row + 1):
        row_fill   = PatternFill("solid", fgColor="EEF4FB") if row_idx % 2 == 0 else PatternFill("solid", fgColor="FFFFFF")
        flag_value = ws.cell(row=row_idx, column=flag_col_idx).value or ""

        for col_idx in range(1, len(columns) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.alignment = wrap_alignment
            cell.border    = thin_border
            if col_idx == flag_col_idx:
                cell.fill = FLAG_FILLS.get(flag_value, row_fill)
                cell.font = Font(bold=True)
            else:
                cell.fill = row_fill

        ws.row_dimensions[row_idx].height = 80

    ws.freeze_panes = "A2"
    wb.save(output_path)


# ── Main pipeline ──────────────────────────────────────────────────────────────
def main():
    pdf_files = glob.glob(os.path.join(RESUME_DIR, "*.pdf"))
    if not pdf_files:
        print("No PDF files found in", RESUME_DIR)
        return

    print(f"Found {len(pdf_files)} PDF(s).\n")

    # ── Pass 1: extract facts from each resume (cache to JSON) ───────────────
    CACHE_PATH = os.path.join(RESUME_DIR, ".resume_cache.json")
    cache = {}
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            cache = json.load(f)

    print("Pass 1 — Extracting resume data...")
    extracted = []   # list of (filename, data_dict)

    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        print(f"  {filename}")

        if filename in cache:
            print(f"    [cache hit] {cache[filename].get('candidate_name', '?')}")
            extracted.append((filename, cache[filename]))
            continue

        try:
            text = extract_text(pdf_path)
        except Exception as e:
            print(f"    [WARN] Text extraction failed: {e} — skipping.")
            continue

        if not text:
            print(f"    [WARN] No text extracted — skipping.")
            continue

        try:
            data = extract_resume_data(text)
        except Exception as e:
            print(f"    [WARN] OpenAI extraction failed: {e} — skipping.")
            continue

        # Save to cache immediately so a crash mid-run doesn't lose progress
        cache[filename] = data
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)

        extracted.append((filename, data))
        print(f"    Extracted: {data.get('candidate_name', '?')}")

    if not extracted:
        print("No resumes extracted successfully.")
        return

    # ── Pass 2: score all candidates comparatively in one call ────────────────
    print(f"\nPass 2 — Comparative scoring of {len(extracted)} candidates...")
    try:
        scores = score_candidates([d for _, d in extracted])
    except Exception as e:
        print(f"[ERROR] Scoring failed: {e}")
        return

    # Build score lookup by name
    score_map = {s["candidate_name"]: s for s in scores}

    # ── Build rows ────────────────────────────────────────────────────────────
    results = []
    for filename, data in extracted:
        name    = data.get("candidate_name", "")
        scoring = score_map.get(name, {})
        bullets   = data.get("bullets", [])
        questions = data.get("questions", [])

        row = {
            "Resume_File":          filename,
            "Candidate_Name":       name,
            "Technical_Skills":     data.get("skills_summary", ""),
            "Strength_1":           bullets[0]   if len(bullets)   > 0 else "",
            "Strength_2":           bullets[1]   if len(bullets)   > 1 else "",
            "Strength_3":           bullets[2]   if len(bullets)   > 2 else "",
            "Strength_4":           bullets[3]   if len(bullets)   > 3 else "",
            "Strength_5":           bullets[4]   if len(bullets)   > 4 else "",
            "Interview_Q1":         questions[0] if len(questions) > 0 else "",
            "Interview_Q2":         questions[1] if len(questions) > 1 else "",
            "Interview_Q3":         questions[2] if len(questions) > 2 else "",
            "Interview_Q4":         questions[3] if len(questions) > 3 else "",
            "Interview_Q5":         questions[4] if len(questions) > 4 else "",
            "Team_Fit":             scoring.get("evaluation_flag", ""),
            "Fit_Score_Out_of_10":  scoring.get("relevance_score", ""),
            "Scoring_Rationale":    scoring.get("justification", ""),
        }
        results.append(row)
        print(f"  {name:30s} Score: {row['Fit_Score_Out_of_10']}  Flag: {row['Team_Fit']}")

    # ── Write + format Excel ──────────────────────────────────────────────────
    output_path = os.path.join(RESUME_DIR, "resume_analysis.xlsx")
    columns = list(results[0].keys())
    df = pd.DataFrame(results, columns=columns)
    df.to_excel(output_path, index=False, engine="openpyxl")
    format_excel(output_path, columns)

    print(f"\nDone! Output: {output_path}")
    print(f"Rows: {len(df)}  |  Columns: {len(df.columns)}")


if __name__ == "__main__":
    main()
