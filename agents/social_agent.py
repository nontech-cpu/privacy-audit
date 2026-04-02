from ddgs import DDGS
from dotenv import load_dotenv

load_dotenv()

def check_social_footprint(name: str, email: str = "", city: str = "") -> dict:
    """
    Searches for old accounts, forgotten profiles,
    and public posts that reveal personal information.
    """

    print(f"Checking social footprint for: {name}")

    findings = []

    search_queries = [
        f'"{name}" site:linkedin.com',
        f'"{name}" site:facebook.com',
        f'"{name}" site:instagram.com',
        f'"{name}" "{city}" profile',
        f'"{name}" old account forum',
    ]

    if email:
        search_queries.append(f'"{email}" profile')

    try:
        ddgs = DDGS()

        for query in search_queries:
            print(f"Searching: {query}")
            results = ddgs.text(query, max_results=2)

            for result in results:
                finding = {
                    "platform": get_platform(result.get("href", "")),
                    "title": result.get("title", ""),
                    "url": result.get("href", ""),
                    "snippet": result.get("body", "")[:200],
                    "risk": assess_social_risk(result.get("href", ""))
                }
                findings.append(finding)

    except Exception as e:
        print(f"Search error: {e}")

    # Remove duplicates
    seen_urls = set()
    unique_findings = []
    for f in findings:
        if f["url"] not in seen_urls:
            seen_urls.add(f["url"])
            unique_findings.append(f)

    high_risk = [f for f in unique_findings if f["risk"] == "HIGH"]
    medium_risk = [f for f in unique_findings if f["risk"] == "MEDIUM"]

    return {
        "name": name,
        "total_profiles": len(unique_findings),
        "findings": unique_findings,
        "risk_level": get_overall_risk(len(high_risk), len(medium_risk))
    }


def get_platform(url: str) -> str:
    """
    Identifies which platform a URL belongs to.
    """
    platforms = {
        "linkedin.com": "LinkedIn",
        "facebook.com": "Facebook",
        "instagram.com": "Instagram",
        "twitter.com": "Twitter",
        "reddit.com": "Reddit",
        "shaadi.com": "Shaadi",
        "jeevansathi.com": "Jeevansathi",
        "quora.com": "Quora",
        "github.com": "GitHub"
    }

    for domain, name in platforms.items():
        if domain in url.lower():
            return name

    return "Other"


def assess_social_risk(url: str) -> str:
    """
    Assesses risk level of a social profile being public.
    """
    high_risk = [
        "shaadi.com",
        "jeevansathi.com",
        "matrimonial"
    ]

    medium_risk = [
        "facebook.com",
        "instagram.com",
        "reddit.com",
        "quora.com"
    ]

    url_lower = url.lower()

    for site in high_risk:
        if site in url_lower:
            return "HIGH"

    for site in medium_risk:
        if site in url_lower:
            return "MEDIUM"

    return "LOW"


def get_overall_risk(high_count: int, medium_count: int) -> str:
    if high_count >= 2:
        return "CRITICAL"
    elif high_count >= 1:
        return "HIGH"
    elif medium_count >= 2:
        return "MEDIUM"
    else:
        return "LOW"


if __name__ == "__main__":
    name = input("Enter your full name: ")
    city = input("Enter your city (optional, press Enter to skip): ")
    email = input("Enter email (optional, press Enter to skip): ")

    result = check_social_footprint(name, email, city)

    print(f"\nResults for {result['name']}:")
    print(f"Total profiles found: {result['total_profiles']}")
    print(f"Risk level: {result['risk_level']}")

    if result['findings']:
        print("\nProfiles found:")
        for f in result['findings'][:5]:
            print(f"  [{f['risk']}] {f['platform']} - {f['title']}")
            print(f"  URL: {f['url']}")
            print()
    else:
        print("\nNo public profiles found!")
