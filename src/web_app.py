import os
import streamlit as st
from dotenv import load_dotenv
from serpapi import GoogleSearch
from openai import OpenAI

# Load API keys
load_dotenv(dotenv_path="config/.env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

st.set_page_config(page_title="AI Recruiter Agent", page_icon="🤖", layout="centered")

st.title("🤖 AI Recruiter Outreach Agent")
st.write("Generate personalized cold emails to recruiters automatically!")

# --- User Inputs ---
name = st.text_input("Recruiter Name", placeholder="e.g. John Smith")
company = st.text_input("Company (optional)", placeholder="e.g. Google")
your_name = st.text_input("Your Name", placeholder="e.g. Bhagya Pamnani")
target_role = st.text_input("Target Role", placeholder="e.g. Data Analyst")

# --- Helper Functions ---
def search_recruiter_info(name, company=""):
    query = f"{name} recruiter {company}".strip()
    st.info(f"🔍 Searching for: {query}")

    search = GoogleSearch({"q": query, "api_key": SERPAPI_KEY})
    results = search.get_dict()

    info_list = []
    for result in results.get("organic_results", []):
        title = result.get("title", "")
        snippet = result.get("snippet", "")
        link = result.get("link", "")
        info_list.append(f"**{title}**\n{snippet}\n[Link]({link})\n")

    return "\n".join(info_list[:3]) if info_list else "No recruiter details found."

def summarize_recruiter_info(info_text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Summarize recruiter info for personalized outreach."},
            {"role": "user", "content": f"Summarize this info in 3-4 lines:\n{info_text}"}
        ]
    )
    return response.choices[0].message.content.strip()

def generate_cold_email(recruiter_summary, your_name, target_role):
    prompt = f"""
    You are an expert in professional communication.
    Write a personalized cold email for {your_name}, expressing interest in {target_role} roles.
    Tailor it based on this recruiter summary:
    {recruiter_summary}
    Keep it polite, professional, and concise.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional email writer."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


# --- Button Action ---
if st.button("🚀 Generate Email"):
    if not name or not your_name or not target_role:
        st.error("Please fill in at least Recruiter Name, Your Name, and Target Role.")
    else:
        with st.spinner("Collecting recruiter info..."):
            info_text = search_recruiter_info(name, company)

        with st.spinner("Summarizing recruiter profile..."):
            summary = summarize_recruiter_info(info_text)
            st.success("✅ Recruiter summary ready!")
            st.write(summary)

        with st.spinner("Generating personalized email..."):
            email = generate_cold_email(summary, your_name, target_role)
            st.success("✅ Email generated successfully!")
            st.markdown("### ✉️ Your Cold Email")
            st.text_area("Copy & Edit Email", email, height=300)
