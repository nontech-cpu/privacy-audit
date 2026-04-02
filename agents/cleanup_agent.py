from langchain_groq import ChatGroq
from rag.retriever import search_knowledge_base
from dotenv import load_dotenv
import os

load_dotenv()

def generate_cleanup_plan(
    breach_result: dict,
    broker_result: dict,
    social_result: dict,
    score_result: dict
) -> dict:
    """
    Takes all agent findings and generates
    a personalised cleanup action plan.
    Uses RAG to find relevant Indian privacy law
    and Groq LLM to generate plain English advice.
    """

    print("Generating cleanup plan...")

    # Step 1 - Build context from RAG
    rag_context = search_knowledge_base(
        "data breach penalty opt out privacy rights India DPDP Act"
    )

    # Step 2 - Build the prompt
    prompt = f"""
You are an Indian privacy expert. Based on the following findings, 
generate a clear action plan in simple English.

PRIVACY SCORE: {score_result['privacy_score']} / 100
GRADE: {score_result['grade']}

FINDINGS:
1. Data Breaches: {breach_result.get('breaches_found', 0)} breaches found
   Breaches: {breach_result.get('breaches', [])}

2. Public Listings: {broker_result.get('total_listings', 0)} listings found
   High risk: {broker_result.get('high_risk_listings', 0)}

3. Social Footprint: {social_result.get('total_profiles', 0)} profiles found
   Risk level: {social_result.get('risk_level', 'LOW')}

RELEVANT INDIAN PRIVACY LAW:
{rag_context}

Generate a cleanup plan with exactly 3 sections:

PRIORITY 1 - DO TODAY (urgent actions, max 3 items)
PRIORITY 2 - DO THIS WEEK (important actions, max 3 items)  
PRIORITY 3 - DO THIS MONTH (good practice actions, max 3 items)

For each action:
- Write in simple plain English
- Make it specific and actionable
- Mention Indian apps/services where relevant
- Keep each action to 2 sentences maximum

End with one sentence of encouragement.
"""

    # Step 3 - Call Groq LLM
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3
    )

    response = llm.invoke(prompt)
    cleanup_plan = response.content

    return {
        "cleanup_plan": cleanup_plan,
        "privacy_score": score_result['privacy_score'],
        "grade": score_result['grade'],
        "summary": score_result['summary']
    }


if __name__ == "__main__":
    # Test with sample data
    breach_result = {
        "breaches_found": 2,
        "breaches": [
            {"name": "Zomato 2017", "date": "2017"},
            {"name": "LinkedIn 2021", "date": "2021"}
        ]
    }
    broker_result = {
        "total_listings": 3,
        "high_risk_listings": 1
    }
    social_result = {
        "total_profiles": 2,
        "risk_level": "MEDIUM"
    }
    score_result = {
        "privacy_score": 55,
        "grade": "AT RISK",
        "summary": "You have significant exposure."
    }

    result = generate_cleanup_plan(
        breach_result,
        broker_result,
        social_result,
        score_result
    )

    print(f"\nPrivacy Score: {result['privacy_score']} / 100")
    print(f"Grade: {result['grade']}")
    print(f"\n{result['cleanup_plan']}")