# agentic ap add agent with styling

ai-agent-add-styling/
│
├── app.py
├── agents.py
├── utils.py
├── style.css
└── requirements.txt
└── .streamlit->secrets.toml

# set app on venv and activate it
1. python -m venv venv
2. venv\Scripts\activate
3. pip install -r requirements.txt
4. pip install streamlit google-generativeai pypdf pandas tenacity
5. .streamlit->secrets.toml
# agents.py

```
import google.generativeai as genai
import json
import time

# ===== RETRY DECORATOR =====

def retry(func):
    def wrapper(*args,**kwargs):
        for _ in range(2):
            try:
                return func(*args,**kwargs)
            except Exception:
                time.sleep(2)
        return None
    return wrapper

# ===== PROFILE EXTRACTION =====

@retry
def extract_profile_json(resume_text, api_key):

    if not api_key:
        return {"role":"Developer","skills":[],"experience_level":"junior"}

    genai.configure(api_key=api_key)

    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
Return JSON:
{{role,skills,experience_level}}

Resume:
{resume_text}
"""

    res = model.generate_content(prompt)

    try:
        return json.loads(res.text)
    except:
        return {"role":"Developer","skills":[],"experience_level":"junior"}

# ===== COVER LETTER SAFE =====

@retry
def generate_cover_letter_safe(resume_text, job, api_key):

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt=f"""
Write unique cover letter.
Match skills to company {job['company']}.
Resume:
{resume_text}
"""

        res=model.generate_content(prompt)
        return res.text, False

    except:
        return f"""
Dear {job['company']},
I am excited to apply for {job['title']}.
Regards
""", True

# ===== INTERVIEW QUESTIONS =====

@retry
def generate_interview_questions(role, api_key):

    if not api_key:
        return ["Explain your projects"]

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt=f"Generate 10 interview questions for {role}"
    res=model.generate_content(prompt)
    return res.text
```

# utils.py
```
from pypdf import PdfReader
import smtplib
from email.message import EmailMessage

# ===== CSS =====

def load_css():
    with open("style.css") as f:
        import streamlit as st
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ===== PDF =====

def extract_pdf_text(path):
    reader=PdfReader(path)
    text=""
    for p in reader.pages:
        text+=p.extract_text() or ""
    return text

# ===== MOCK JOBS =====

def mock_jobs(role,location):
    return [
        {"title":f"{role} Intern","company":"StartupAI","email":"hr@startupai.com"},
        {"title":f"{role} Engineer","company":"TechNova","email":"hr@technova.com"},
        {"title":f"{role} Associate","company":"FutureSoft","email":"hr@futuresoft.com"},
    ]

# ===== SMTP SAFE =====

def send_email_safe(sender,password,receiver,subject,body,attachment):

    msg=EmailMessage()
    msg["Subject"]=subject
    msg["From"]=sender
    msg["To"]=receiver
    msg.set_content(body)

    try:
        with open(attachment,"rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename="resume.pdf"
            )

        with smtplib.SMTP_SSL("smtp.gmail.com",465) as smtp:
            smtp.login(sender,password)
            smtp.send_message(msg)

        return "sent"

    except smtplib.SMTPAuthenticationError:
        return "auth_error"

    except:
        return "failed"
```

# style.css
```
.stApp{
background:linear-gradient(135deg,#e1f5fe,#b3e5fc);
animation:oceanWave 20s infinite;
}

@keyframes oceanWave{
0%{background-position:0% 50%;}
50%{background-position:100% 50%;}
100%{background-position:0% 50%;}
}

.glass-card{
background:rgba(255,255,255,0.85);
backdrop-filter:blur(12px);
border-radius:16px;
padding:16px;
box-shadow:0 8px 30px rgba(0,0,0,0.08);
}

[data-testid="stMetric"]{
background:rgba(255,255,255,0.85);
backdrop-filter:blur(12px);
border-radius:14px;
padding:10px;
}
```
# app.py

```
import streamlit as st
import pandas as pd
import time

from agents import (
    extract_profile_json,
    generate_cover_letter_safe,
    generate_interview_questions
)

from utils import (
    extract_pdf_text,
    send_email_safe,
    load_css,
    mock_jobs
)

# ================= UI =================

st.set_page_config(layout="wide")
load_css()

st.title("TOPS Technologies — Agentic AI Job Application")

# ===== SECRET FIRST =====

api_key = st.secrets.get("GEMINI_API_KEY", None)

if not api_key:
    api_key = st.sidebar.text_input("Gemini API Key", type="password")

# ===== SIDEBAR OVERRIDE =====

manual_role = st.sidebar.text_input("Override Role")

uploaded = st.file_uploader("Upload Resume PDF", type=["pdf"])

if "tracker" not in st.session_state:
    st.session_state.tracker = pd.DataFrame(
        columns=["job","company","fallback","email"]
    )

logs = []

# ================= STEP 1 =================

if uploaded:

    with open(uploaded.name,"wb") as f:
        f.write(uploaded.read())

    resume_text = extract_pdf_text(uploaded.name)

    profile = extract_profile_json(resume_text, api_key)

    role = manual_role or (profile.get("role") if profile else "Software Developer")

    st.success(f"Detected Role: {role}")

    # ================= STEP 2 =================

    jobs = mock_jobs(role,"India")

    st.subheader("Jobs Identified")
    st.write(jobs)

    # ================= STEP 3 DISPATCH LOOP =================

    sender = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("App Password", type="password")

    if st.button("Run Agent Dispatch"):

        for job in jobs:

            logs.append(f"[JOB] Processing {job['company']}")
            st.write(logs[-1])

            letter, fallback = generate_cover_letter_safe(
                resume_text,
                job,
                api_key
            )

            status = send_email_safe(
                sender,
                password,
                job["email"],
                f"Application — {job['title']}",
                letter,
                uploaded.name
            )

            st.session_state.tracker.loc[len(st.session_state.tracker)] = [
                job["title"],
                job["company"],
                fallback,
                status
            ]

            logs.append(f"[EMAIL] {status}")
            st.write(logs[-1])

            time.sleep(1)

    # ================= STEP 4 =================

    if st.button("Generate Interview Questions"):
        questions = generate_interview_questions(role, api_key)
        st.write(questions)

st.subheader("Tracker")
st.dataframe(st.session_state.tracker)
```
# requirements.txt

```
streamlit==1.37.0
google-generativeai==0.7.2
Note:gemini-1.5-flash-latest (used latest model)
pip install google-genai
pypdf==4.2.0
pandas==2.2.2
tenacity==8.3.0

```