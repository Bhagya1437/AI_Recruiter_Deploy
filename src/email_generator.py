import os
from pathlib import Path
from dotenv import load_dotenv
import openai

# Dynamically load the .env file from config folder
dotenv_path = Path(__file__).resolve().parents[1] / "config" / ".env"
load_dotenv(dotenv_path)

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError(f"OPENAI_API_KEY not found. Tried loading from {dotenv_path}")

# Set OpenAI key
openai.api_key = api_key

def summarize_recruiter_info(recruiter_text):
    """
    Sends recruiter info to GPT and gets a concise, readable summary.
    """
    prompt = f"""
    You are an assistant helping job applicants.
    Here is recruiter information:
    {recruiter_text}

    Summarize this in a short paragraph (2-3 sentences) highlighting:
    - Their role and company
    - Their interests or things they care about
    - Anything that can help personalize a cold email
    """

    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    summary = response.choices[0].message.content
    return summary

# Quick test
if __name__ == "__main__":
    sample_text = input("Paste recruiter info here: ")
    summary = summarize_recruiter_info(sample_text)
    print("\n🔹 GPT Summary:\n", summary)
