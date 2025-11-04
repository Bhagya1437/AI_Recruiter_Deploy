import os
from pathlib import Path
from dotenv import load_dotenv
import openai

# Load API key
dotenv_path = Path(__file__).resolve().parents[1] / "config" / ".env"
load_dotenv(dotenv_path)
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError(f"OPENAI_API_KEY not found. Tried loading from {dotenv_path}")

openai.api_key = api_key

def generate_cold_email(recruiter_name, recruiter_summary, your_name, position):
    """
    Uses GPT to generate a personalized cold email text.
    """
    prompt = f"""
    Write a professional, friendly, and catchy cold email to {recruiter_name}.
    Their profile summary is:
    {recruiter_summary}

    I am {your_name}, applying for the {position} role.
    Include enthusiasm, personalization, and a call-to-action.
    Keep it concise (5-7 sentences).
    """
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role":"user","content":prompt}],
        temperature=0.7
    )

    email_text = response.choices[0].message.content
    return email_text

# Quick test
if __name__ == "__main__":
    recruiter_name = input("Recruiter Name: ")
    recruiter_summary = input("Paste recruiter summary here: ")
    your_name = input("Your Name: ")
    position = input("Position you are applying for: ")

    email_text = generate_cold_email(recruiter_name, recruiter_summary, your_name, position)
    print("\n🔹 Generated Cold Email:\n")
    print(email_text)
