import os
from dotenv import load_dotenv
from serpapi import GoogleSearch

# Load environment variables
load_dotenv(dotenv_path="config/.env")

serpapi_key = os.getenv("SERPAPI_KEY")

if not serpapi_key:
    print("⚠️ SerpAPI key not found in .env file.")
    exit()

def get_recruiter_info(name, company=None):
    query = f"{name} recruiter"
    if company:
        query += f" {company}"

    print(f"\n🔍 Searching for: {query}\n")

    search = GoogleSearch({
        "q": query,
        "location": "United States",
        "api_key": serpapi_key
    })
    results = search.get_dict()

    # Extract relevant info
    info = []
    if "organic_results" in results:
        for res in results["organic_results"][:3]:  # top 3 results
            title = res.get("title", "")
            link = res.get("link", "")
            snippet = res.get("snippet", "")
            info.append(f"🧠 {title}\n🔗 {link}\n📄 {snippet}\n")

    if info:
        print("🔹 Recruiter Info Summary:\n")
        for i in info:
            print(i)
    else:
        print("⚠️ No relevant information found.")

if __name__ == "__main__":
    name = input("Enter recruiter's name: ")
    company = input("Enter company (optional): ")
    get_recruiter_info(name, company)
