import os
from dotenv import load_dotenv
from serpapi import GoogleSearch
from openai import OpenAI

# Load environment variables
load_dotenv(dotenv_path="config/.env")

# Initialize API keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

if not OPENAI_API_KEY:
    raise ValueError("❌ Missing OPENAI_API_KEY in config/.env")

if not SERPAPI_KEY:
    raise ValueError("❌ Missing SERPAPI_KEY in config/.env")

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)


def search_recruiter_info(name, company=""):
    """Search recruiter info using SerpAPI"""
    query = f"{name} recruiter {company}".strip()
    print(f"\n🔍 Searching for: {query}\n")

    search = GoogleSearch({
        "q": query,
        "api_key": SERPAPI_KEY
    })
    results = search.get_dict()
    info_list = []

    for result in results.get("organic_results", []):
        title = result.get("title", "")
        snippet = result.get("snippet", "")
        link = result.get("link", "")
        info_list.append(f"Title: {title}\nSnippet: {snippet}\nLink: {link}\n")

    if not info_list:
        return "No recruiter details found online."

    return "\n".join(info_list[:3])  # summarize top 3 results


def summarize_recruiter_info(info_text):
    """Summarize recruiter info using GPT"""
    print("✨ Summarizing recruiter details...")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an assistant that summarizes recruiter details for personalized outreach."},
            {"role": "user", "content": f"Summarize this recruiter info in 3-4 lines:\n{info_text}"}
        ]
    )

    summary = response.choices[0].message.content.strip()
    print("✅ Summary generated successfully!\n")
    return summary


def generate_cold_email(recruiter_summary, your_name, target_role):
    """Generate a cold email using GPT"""
    print("💡 Generating personalized cold email...")

    prompt = f"""
    You are an expert in professional networking.
    Write a personalized cold email for {your_name}, expressing interest in opportunities related to {target_role}.
    Use this recruiter summary to tailor the email:
    {recruiter_summary}
    Keep the tone warm, concise, and professional.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful career assistant."},
            {"role": "user", "content": prompt}
        ]
    )

    email = response.choices[0].message.content.strip()
    print("✅ Cold email created!\n")
    return email


def main():
    print("🚀 AI Recruiter Agent - End-to-End Cold Email Generator\n")

    name = input("Enter recruiter name: ").strip()
    company = input("Enter company (optional): ").strip()
    your_name = input("Enter your name: ").strip()
    target_role = input("Enter your target role: ").strip()

    print("\n--- Step 1: Searching Recruiter Info ---")
    info_text = search_recruiter_info(name, company)

    print("\n--- Step 2: Summarizing Recruiter Info ---")
    summary = summarize_recruiter_info(info_text)
    print(f"\nRecruiter Summary:\n{summary}")

    print("\n--- Step 3: Generating Personalized Email ---")
    email = generate_cold_email(summary, your_name, target_role)

    print("\n📨 FINAL EMAIL OUTPUT:\n")
    print(email)
    print("\n✅ Done! You can now copy and send this email manually.")


if __name__ == "__main__":
    main()
