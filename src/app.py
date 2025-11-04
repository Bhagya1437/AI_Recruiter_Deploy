# src/app.py
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
import os
from openai import OpenAI
from docx import Document
import pdfplumber
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# -------------------------------
# Load environment variables
# -------------------------------
dotenv_path = Path(__file__).resolve().parents[1] / "config" / ".env"
load_dotenv(dotenv_path)

api_key = os.getenv("OPENAI_API_KEY")
gmail_user = os.getenv("MAIL_USERNAME")
gmail_pass = os.getenv("MAIL_PASSWORD")

if not api_key:
    st.error("❌ OPENAI_API_KEY not found in .env file")

client = OpenAI(api_key=api_key)

# -------------------------------
# Streamlit Page Setup
# -------------------------------
st.set_page_config(page_title="AI Recruiter Outreach Agent", page_icon="🤖", layout="centered")

st.markdown("""
    <style>
    body {
        background: radial-gradient(circle at top left, #0f2027, #203a43, #2c5364);
        color: #f0f0f0;
        font-family: 'Poppins', sans-serif;
    }
    .main { background-color: transparent; }
    .title {
        text-align: center;
        font-size: 2.5em;
        font-weight: 800;
        background: linear-gradient(90deg, #00f5d4, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 20px;
    }
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {
        background-color: #1c1c1c;
        color: #fff;
        border-radius: 10px;
        border: 1px solid #444;
    }
    .stButton>button {
        background: linear-gradient(90deg, #8b5cf6, #00f5d4);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        border: none;
        padding: 0.6em 1.2em;
        transition: 0.3s ease-in-out;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0px 0px 12px #00f5d4;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">🤖 AI Recruiter Outreach Agent</div>', unsafe_allow_html=True)
st.write("Generate, edit, and send personalized recruiter outreach emails — with your resume attached!")

# -------------------------------
# Helper Functions
# -------------------------------
def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def generate_email(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional assistant writing personalized recruiter outreach emails."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"(Simulated response – API limit reached)\n\nHi [Recruiter], I'm reaching out regarding opportunities at your company. — [Your Name]"

def send_email_with_attachment(to_email, subject, body, attachment_path=None):
    try:
        msg = MIMEMultipart()
        msg["From"] = gmail_user
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        # Attach resume if exists
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
            msg.attach(part)
        else:
            st.warning("⚠️ Resume file not found. Email will be sent without attachment.")

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(gmail_user, gmail_pass)
            server.send_message(msg)
        return True
    except Exception as e:
        st.error(f"❌ Email sending failed: {e}")
        return False

# -------------------------------
# Streamlit Inputs
# -------------------------------
recruiter_name = st.text_input("Recruiter Name", placeholder="e.g. John Smith")
company = st.text_input("Company (optional)", placeholder="e.g. Google")
recruiter_email = st.text_input("Recruiter Email", placeholder="e.g. john.smith@google.com")
your_name = st.text_input("Your Name", placeholder="e.g. Bhagya Pamnani")
target_role = st.text_input("Target Role", placeholder="e.g. Data Analyst")
uploaded_resume = st.file_uploader("Upload your resume (.pdf or .docx)", type=["pdf", "docx"])

# -------------------------------
# Email Generation & Editing
# -------------------------------
email_text = ""
resume_path = None

if st.button("🚀 Generate Email"):
    if not recruiter_name or not your_name or not target_role:
        st.warning("Please fill in all required fields.")
    else:
        resume_text = ""
        if uploaded_resume:
            os.makedirs("uploads", exist_ok=True)
            resume_path = Path("uploads") / uploaded_resume.name
            with open(resume_path, "wb") as f:
                f.write(uploaded_resume.getbuffer())
            if uploaded_resume.name.endswith(".docx"):
                resume_text = extract_text_from_docx(resume_path)
            elif uploaded_resume.name.endswith(".pdf"):
                resume_text = extract_text_from_pdf(resume_path)

        prompt = f"""
        Write a short, polite recruiter outreach email.

        Recruiter: {recruiter_name}
        Company: {company}
        Candidate: {your_name}
        Target Role: {target_role}
        Resume Summary: {resume_text[:2000]}
        """
        with st.spinner("Generating your custom email..."):
            email_text = generate_email(prompt)
        st.session_state["email_text"] = email_text
        st.session_state["resume_path"] = str(resume_path) if resume_path else None

# -------------------------------
# Editable Email + Sending
# -------------------------------
if "email_text" in st.session_state:
    st.subheader("✉️ Generated Email (Editable)")
    edited_email = st.text_area("Edit your email below:", st.session_state["email_text"], height=300)
    st.session_state["email_text"] = edited_email

    col1, col2 = st.columns(2)
    with col1:
        st.download_button("⬇️ Download Email as Text", edited_email, file_name="recruiter_email.txt")
    with col2:
        if st.button("📨 Send Email with Resume"):
            if not recruiter_email:
                st.warning("Please enter the recruiter's email address.")
            elif not gmail_user or not gmail_pass:
                st.error("⚠️ Missing MAIL_USERNAME or MAIL_PASSWORD in .env file.")
            else:
                resume_file = st.session_state.get("resume_path")
                sent = send_email_with_attachment(
                    recruiter_email,
                    "Follow-up from Candidate",
                    edited_email,
                    attachment_path=resume_file
                )
                if sent:
                    st.success(f"✅ Email sent successfully to {recruiter_email}!")
