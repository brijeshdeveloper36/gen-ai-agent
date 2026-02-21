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