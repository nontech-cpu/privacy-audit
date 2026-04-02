import requests
import os
from dotenv import load_dotenv

load_dotenv()

def check_email_breach(email: str) -> dict:
    """
    Checks if an email has been in any data breaches.
    Uses a free public API - no key needed.
    
    Returns a dictionary with:
    - breaches found
    - what was exposed
    - risk level
    """

    print(f"Checking breaches for: {email}")

    # Using free breach check API (no key required)
    url = f"https://leakcheck.io/api/public?check={email}"
    
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()

        breaches = []

        if data.get("found", 0) > 0:
            for source in data.get("sources", []):
                breach = {
                    "name": source.get("name", "Unknown"),
                    "date": source.get("date", "Unknown"),
                }
                breaches.append(breach)

        result = {
            "email": email,
            "breaches_found": len(breaches),
            "breaches": breaches,
            "risk_level": get_risk_level(len(breaches))
        }

        return result

    except Exception as e:
        return {
            "email": email,
            "breaches_found": 0,
            "breaches": [],
            "risk_level": "UNKNOWN",
            "error": str(e)
        }


def get_risk_level(breach_count: int) -> str:
    """
    Converts number of breaches to a risk level.
    """
    if breach_count == 0:
        return "LOW"
    elif breach_count <= 2:
        return "MEDIUM"
    elif breach_count <= 5:
        return "HIGH"
    else:
        return "CRITICAL"


if __name__ == "__main__":
    # Test with a sample email
    email = input("Enter email to check: ")
    result = check_email_breach(email)
    
    print(f"\nResults for {result['email']}:")
    print(f"Breaches found: {result['breaches_found']}")
    print(f"Risk level: {result['risk_level']}")
    
    if result['breaches']:
        print("\nBreaches:")
        for breach in result['breaches']:
            print(f"  - {breach['name']} ({breach['date']})")
    else:
        print("No breaches found!")