# AGENTS.md

Notes for a coding agent working in this repository. The person's page is the [README](README.md).

- The whole tool is one script, `pipeline.py`. It reads every PDF resume in its folder and writes `resume_analysis.xlsx`.
- It makes two passes with OpenAI `gpt-4o-mini`: one call per resume to pull out the facts, then one call that scores all candidates together.
- The OpenAI key comes from `.env` as `OPENAI_API_KEY`. Never commit `.env`, a resume PDF or the Excel output.
- The role is set in the configuration block near the top of `pipeline.py`. Change the role there, not in the prompts below it.

Setup, the configuration block and how the functions fit are in [CONTRIBUTING](.github/CONTRIBUTING.md). Each pass is described in the [README](README.md).
