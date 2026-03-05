# 📄 Cover Letter Generator

> Paste a job posting. Get a tailored, honest cover letter as a PDF — powered by Claude.

No ChatGPT window. No copy-paste juggling. No hallucinated skills.  
Your resume lives in the script. Every time you apply, you paste one thing: the job posting.

---

## ✨ How It Works

```
Your Resume (constant) + Job Posting (input) → Claude → Cover Letter → PDF
```

Claude is given **hard rules**: it can only use what's in your resume. It cannot invent skills, fabricate metrics, or use hollow filler phrases. If a job requires something you don't have, it skips it rather than faking it.

**Output:** A clean, minimal PDF — typically 40–80 KB — ready to attach and send.

---

## 📸 Output Format

```
Your Name                                          March 05, 2026
email · phone · linkedin · location
────────────────────────────────────────────────────────────────

Dear Hiring Manager,

[Paragraph 1 — Hook: role + your strongest matching credential]

[Paragraph 2 — Proof: 2–3 specific achievements from your resume
 that map directly to the job requirements]

[Paragraph 3 — Fit: why this company/role, grounded in the posting]

I'd welcome the chance to discuss further.

Sincerely,


Your Name
```

---

## 🚀 Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/cover-letter-generator.git
cd cover-letter-generator
```

### 2. Install dependencies
```bash
pip install anthropic reportlab python-dotenv
```

### 3. Add your API key
Create a `.env` file:
```
ANTHROPIC_API_KEY=your_key_here
```
Get a key at [console.anthropic.com](https://console.anthropic.com).

### 4. Fill in your details
Open `cover_letter_generator.py` and edit the top section:

```python
MY_NAME     = "Your Full Name"
MY_EMAIL    = "you@email.com"
MY_PHONE    = "+1 (555) 000-0000"
MY_LINKEDIN = "linkedin.com/in/yourprofile"
MY_LOCATION = "City, Country"

MY_RESUME = """
Paste your full resume here as plain text.
Include all roles, achievements, metrics, skills, education.
The more detail you provide, the better the output.
"""
```

### 5. Paste a job posting and run
```python
JOB_POSTING = """
Company: Acme Corp

[paste raw job description here — no formatting needed]
"""

generate(JOB_POSTING)
```

Run from terminal:
```bash
python cover_letter_generator.py
```

Or open in Jupyter:
```bash
jupyter notebook
```

---

## ⚙️ Optional: Steer the Output

Use `EXTRA_GUIDANCE` to nudge Claude toward specific strengths:

```python
generate(JOB_POSTING, extra_guidance="They emphasise LLMs and RAG — lead with that")
```

---

## 📂 Project Structure

```
cover-letter-generator/
├── cover_letter_generator.py   # main script — edit resume + paste job posting here
├── .env                        # your API key (never commit this)
├── .gitignore
└── README.md
```

---

## 🔒 .gitignore

Your `.env` and any generated PDFs are excluded from git:
```
.env
*.pdf
__pycache__/
*.pyc
.DS_Store
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `anthropic` | Claude API client |
| `reportlab` | PDF generation |
| `python-dotenv` | Load API key from `.env` |

---

## 💡 Tips

- **Paste job postings raw** — copy directly from the browser, no cleanup needed. Add `Company: Name` as the first line for a clean PDF filename.
- **Be thorough with your resume** — include metrics, tools, and specific achievements. Claude can only use what you give it.
- **Use `EXTRA_GUIDANCE`** when a job heavily emphasises one skill area — it steers the paragraph emphasis without changing anything else.
- **Runs in Jupyter too** — the letter previews inline as markdown before the PDF is saved.

---

## 📄 License

MIT — use it, fork it, adapt it.

---

*Built with [Claude](https://anthropic.com) · Anti-hallucination by design · Your resume never leaves your machine except as part of the API call*
