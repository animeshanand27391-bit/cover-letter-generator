"""
cover_letter_generator.py
─────────────────────────
Paste a job posting → get a tailored, honest cover letter as a PDF.
Powered by Claude (Anthropic). Anti-hallucination by design.

Setup:
  1. Fill in YOUR_DETAILS and MY_RESUME below.
  2. Paste a job posting into JOB_POSTING at the bottom.
  3. Run: python cover_letter_generator.py
     OR open in Jupyter and run the cells.
"""

import os
import re
from datetime import date

import anthropic
from dotenv import load_dotenv
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle
)

# Jupyter support (optional — works fine without it)
try:
    from IPython.display import FileLink, Markdown, display
    IN_JUPYTER = True
except ImportError:
    IN_JUPYTER = False

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — YOUR DETAILS
# Fill these in once. They appear in the PDF signature block.
# ─────────────────────────────────────────────────────────────────────────────

MY_NAME     = "Your Full Name"
MY_EMAIL    = "you@email.com"
MY_PHONE    = "+1 (555) 000-0000"
MY_LINKEDIN = "linkedin.com/in/yourprofile"
MY_LOCATION = "City, Country"


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — YOUR RESUME
# Paste your full resume as plain text. This is the only source
# Claude is allowed to use. Be thorough — include metrics and achievements.
# ─────────────────────────────────────────────────────────────────────────────

MY_RESUME = """
REPLACE THIS ENTIRE BLOCK WITH YOUR RESUME TEXT

EXPERIENCE
----------
Company Name | Job Title | Start Year – End Year
- Achievement with a measurable result (e.g. reduced X by 30%)
- Built Y using Z, resulting in W

Company Name | Job Title | Start Year – End Year
- Achievement 1
- Achievement 2

SKILLS
------
Python, SQL, Machine Learning, LLMs, AWS, Docker, Kubernetes, ...

EDUCATION
---------
Degree | University | Graduation Year

CERTIFICATIONS
--------------
Certification Name | Issuer | Year
"""


# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT — instructs Claude on tone, rules, and output format
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = f"""
You are a professional cover letter writer. Write a tailored, honest cover letter
based ONLY on the candidate's resume and the job posting provided.

RESUME (the only source of truth about the candidate):
<<<
{MY_RESUME}
>>>

HARD RULES:
- Use ONLY skills, experiences, and achievements stated in the resume above.
- Do NOT invent projects, tools, metrics, or roles not in the resume.
- Do NOT use filler phrases: "I am passionate about", "I am a team player",
  "I would be a great fit", "I am excited to", "I am a fast learner",
  "I am reaching out", "I am writing to express my interest".
- Every sentence must earn its place. No padding.
- If the job requires something absent from the resume, skip it — do not fake it.
- Maximum length: 3 paragraphs + 1 closing line.
- Tone: confident, direct, specific. Senior professional — not apologetic.

PARAGRAPH STRUCTURE:
1. Hook     — State the role + your single strongest matching credential from the resume.
2. Proof    — 2–3 specific achievements from the resume that map to the job's requirements.
              Use numbers and metrics if the resume includes them.
3. Fit      — Why this company/role (use only what's in the job posting).
              One sentence on what you bring; one on what you want to build.
Closing     — End with exactly: "I'd welcome the chance to discuss further."

OUTPUT FORMAT:
- Begin directly with "Dear Hiring Manager," (or the hiring manager's name if stated)
- Plain prose only — no bullet points, no bold text, no headers inside the letter
- End with a blank line, then: Sincerely,
- Do NOT write the candidate's name — it is added automatically by the script
- Do NOT include any commentary, preamble, or explanation outside the letter itself
"""


# ─────────────────────────────────────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def generate_cover_letter(job_posting: str, extra_guidance: str = "") -> str:
    """Call Claude to generate the cover letter text."""
    user_content = f"""Write a cover letter for the following job posting.

JOB POSTING:
<<<
{job_posting}
>>>

{("ADDITIONAL GUIDANCE: " + extra_guidance) if extra_guidance else ""}

Reminder: use only what is in my resume. No fluff. No invented experience.
"""
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    return response.content[0].text


def _extract_company(job_posting: str) -> str:
    """Pull company name from job posting for the output filename."""
    for line in job_posting.strip().split("\n"):
        if "company:" in line.lower():
            return line.split(":", 1)[-1].strip()
    return "Company"


def _clean_letter(text: str) -> str:
    """Strip any trailing signature Claude may have added."""
    text = text.strip()
    text = re.sub(
        r'\n+(Sincerely|Best regards|Regards|Warm regards),?\s*\n.*$',
        '', text, flags=re.IGNORECASE | re.DOTALL
    )
    return text.strip()


def generate_pdf(letter_text: str, job_posting: str, output_path: str = None) -> str:
    """Render the cover letter as a clean, minimal PDF."""
    company = _extract_company(job_posting)
    today   = date.today().strftime("%B %d, %Y")

    if not output_path:
        safe_name   = re.sub(r'[^a-zA-Z0-9]', '_', company)
        output_path = f"cover_letter_{safe_name}_{date.today().strftime('%Y%m%d')}.pdf"

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=1.1 * inch,
        rightMargin=1.1 * inch,
        topMargin=1.0 * inch,
        bottomMargin=1.0 * inch,
    )

    # Colour palette
    INK    = colors.HexColor("#1a1a2e")
    ACCENT = colors.HexColor("#2b5f6e")
    MUTED  = colors.HexColor("#6b7280")

    # Paragraph styles
    def style(name, font="Helvetica", size=10.5, color=INK,
              align=TA_LEFT, leading=16, after=8):
        return ParagraphStyle(
            name, fontName=font, fontSize=size, textColor=color,
            alignment=align, leading=leading, spaceAfter=after,
        )

    s_name    = style("Name",    font="Helvetica-Bold", size=18, after=2)
    s_contact = style("Contact", size=8.5, color=MUTED, leading=13, after=0)
    s_date    = style("Date",    size=9,   color=MUTED, align=TA_RIGHT, after=0)
    s_body    = style("Body",    after=10)
    s_sign    = style("Sign",    after=4)
    s_signame = style("SigName", font="Helvetica-Bold", size=11, after=2)

    story = []

    # ── Header: name (left) + date (right) ──────────────────────────────────
    header = Table(
        [[Paragraph(MY_NAME, s_name), Paragraph(today, s_date)]],
        colWidths=[4.0 * inch, 2.8 * inch],
    )
    header.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(header)
    story.append(Spacer(1, 3))

    # Contact line
    contact_line = "  ·  ".join(filter(None, [MY_EMAIL, MY_PHONE, MY_LINKEDIN, MY_LOCATION]))
    story.append(Paragraph(contact_line, s_contact))
    story.append(Spacer(1, 6))

    # Accent rule
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=14))

    # Letter body
    for para in [p.strip() for p in _clean_letter(letter_text).split("\n\n") if p.strip()]:
        story.append(Paragraph(para, s_body))

    # Signature
    story.append(Spacer(1, 18))
    story.append(Paragraph("Sincerely,", s_sign))
    story.append(Spacer(1, 28))   # room for a handwritten signature when printing
    story.append(Paragraph(MY_NAME, s_signame))

    doc.build(story)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"✅  PDF saved : {output_path}")
    print(f"📄  File size : {size_kb:.1f} KB")
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# MAIN — the only function you need to call
# ─────────────────────────────────────────────────────────────────────────────

def generate(job_posting: str, extra_guidance: str = "", preview: bool = True):
    """
    Generate a cover letter PDF from a job posting.

    Parameters
    ----------
    job_posting    : str  — paste the full job description here (raw copy-paste is fine)
    extra_guidance : str  — optional steering, e.g. "emphasise the LLM experience"
    preview        : bool — print the letter text before saving the PDF (default True)
    """
    print("Generating cover letter…\n")
    letter_text = generate_cover_letter(job_posting, extra_guidance)

    if preview:
        if IN_JUPYTER:
            display(Markdown(letter_text))
        else:
            print(letter_text)
        print("\n" + "─" * 60 + "\n")

    pdf_path = generate_pdf(letter_text, job_posting)

    if IN_JUPYTER:
        try:
            display(FileLink(pdf_path, result_html_prefix="📥 Download: "))
        except Exception:
            pass
    else:
        print(f"\n📂 Full path: {os.path.abspath(pdf_path)}")

    return letter_text, pdf_path


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — PASTE JOB POSTING HERE AND RUN
# Copy the job description straight from the browser — no formatting needed.
# Add "Company: Name" on the first line if you want it in the filename.
# ─────────────────────────────────────────────────────────────────────────────

JOB_POSTING = """
Company: Acme Corp

Job Title: Senior Data Scientist
Location: Remote

About the Role:
We are looking for a Senior Data Scientist to join our growing AI team...

Responsibilities:
- Build and deploy ML models at scale
- Design and maintain LLM and RAG pipelines
- Partner with product and engineering teams

Requirements:
- 4+ years in data science or machine learning
- Strong Python skills
- Experience with NLP or LLMs

Preferred:
- LangChain, vector databases (Pinecone, Weaviate)
- AWS or GCP deployment experience
"""

# Optional: steer the model toward specific strengths
# e.g. "They mention RAG pipelines heavily — lead with that"
EXTRA_GUIDANCE = ""

generate(JOB_POSTING, EXTRA_GUIDANCE)
