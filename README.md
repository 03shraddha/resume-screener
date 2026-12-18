<h1 align="center">🗂️ ai resume screener</h1>

<p align="center"><b>Reads a stack of resume PDFs and returns a ranked, colour-coded excel report.</b></p>

<p align="center"><a href="https://github.com/03shraddha/resume-screener"><img alt="GitHub stars" src="https://img.shields.io/github/stars/03shraddha/resume-screener?logo=github&label=stars"></a> <a href="https://platform.openai.com"><img alt="works with OpenAI" src="https://img.shields.io/badge/works_with-OpenAI-1e1b4b"></a></p>

## Features

ai resume screener turns a folder of resume PDFs into one ranked excel report.

<p align="center">📥<br><b>Read every resume</b><br>reads every PDF and extracts structured data</p>

<p align="center">🎯<br><b>Find the relevant part</b><br>pulls experience relevant to the role from each resume</p>

<p align="center">⚖️<br><b>Rank side by side</b><br>scores and ranks candidates comparatively, not in isolation</p>

<p align="center">❓<br><b>Ask the right questions</b><br>generates interview questions tailored to each person's background</p>

<p align="center">📊<br><b>Open one excel file</b><br>outputs everything into a colour-coded excel report</p>

<p align="center">💸<br><b>Pay pennies</b><br><b>cost: under $1 in API usage.</b></p>

## what it does

**pass 1: extract**
reads every PDF in the folder and asks the AI to pull out:

- a skills summary (only categories actually present in the resume)
- top 5 candidate strengths (grounded in real projects from the resume)
- 5 tailored interview questions (specific to that person's background)
- a one-line domain-relevance summary

results are cached to `.resume_cache.json` so re-runs don't re-call the API for resumes already processed.

**pass 2: rank**
sends all candidates to the AI in one batch for comparative scoring. forces a spread, no grade inflation, no everyone-gets-a-7. each candidate gets:

- a relevance flag: `Relevant` / `Partially Relevant` / `Not Relevant`
- a score out of 10
- a 50 to 80 word justification with specific evidence

**output**
a formatted excel file (`resume_analysis.xlsx`) with alternating row colours, colour-coded fit flags (green / yellow / red), frozen header row, and wrapped text.

## Fit

Use it when:

- you have a stack of resume PDFs to screen for one role, and little time.
- you want candidates scored against each other, not one at a time.

Look elsewhere when:

- you cannot send resume text to OpenAI: every resume goes to its API for extraction and scoring.
- your PDFs are scans: it skips any PDF with no extractable text.
- you want a web app: this is one script you run from a terminal.

It needs an OpenAI API key and python 3.10 or newer. Clone the repository, install its python dependencies, add your key, and set your role in the configuration block of the script, as [CONTRIBUTING](.github/CONTRIBUTING.md) describes.

## How it compares

| | [03shraddha/resume-screener](https://github.com/03shraddha/resume-screener) | [punit2911/Hirepanel](https://github.com/punit2911/Hirepanel) | [ktf425512/ai-resume-selector](https://github.com/ktf425512/ai-resume-selector) |
|---|---|---|---|
| Interface | CLI | Web app | CLI, notebook |
| Output | Excel | Web page | Files |
| Model | OpenAI | Optional | OpenAI |

## Security and limits

The one credential is an OpenAI API key, kept in a local environment file and sent to OpenAI only. The text of every resume goes to OpenAI for extraction and scoring.

- ❌ sends resumes anywhere but OpenAI
- ❌ updates itself
- ❌ sends telemetry

By default it reads every PDF in the folder that holds the script, and a rerun reuses saved results for resumes it already processed.

| Default | Bypass |
|---------|--------|
| Reads PDFs from the script's folder | Change `RESUME_DIR` |
| Reuses saved results | Delete `.resume_cache.json` |
