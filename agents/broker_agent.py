from ddgs import DDGS
from dotenv import load_dotenv

load_dotenv()

def check_data_brokers(name: str, phone: str = "", city: str = "") -> dict:
    """
    Searches the internet to find if your personal
    information is publicly listed on any websites.
    Uses DuckDuckGo - completely free, no API key needed.
    """

    print(f"Searching for public listings of: {name}")

    findings = []

    # List of known data broker and people search sites in India
    search_queries = [
        f'"{name}" site:truecaller.com',
        f'"{name}" site:justdial.com',
        f'"{name}" "{city}" phone number',
        f'"{name}" personal information exposed',
    ]

    if phone:
        search_queries.append(f'"{phone}" "{name}"')

    try:
        ddgs = DDGS()

        for query in search_queries:
            print(f"Searching: {query}")
            results = ddgs.text(query, max_results=3)

            for result in results:
                finding = {
                    "query": query,
                    "title": result.get("title", ""),
                    "url": result.get("href", ""),
                    "snippet": result.get("body", "")[:200],
                    "risk": assess_risk(result.get("href", ""))
                }
                findings.append(finding)

    except Exception as e:
        print(f"Search error: {e}")

    # Remove duplicates by URL
    seen_urls = set()
    unique_findings = []
    for f in findings:
        if f["url"] not in seen_urls:
            seen_urls.add(f["url"])
            unique_findings.append(f)

    high_risk = [f for f in unique_findings if f["risk"] == "HIGH"]
    medium_risk = [f for f in unique_findings if f["risk"] == "MEDIUM"]

    result = {
        "name": name,
        "total_listings": len(unique_findings),
        "high_risk_listings": len(high_risk),
        "findings": unique_findings,
        "risk_level": get_overall_risk(len(high_risk), len(medium_risk))
    }

    return result


def assess_risk(url: str) -> str:
    """
    Checks if a URL is from a known
    data broker or people search site.
    """
    high_risk_sites = [
        "truecaller.com",
        "justdial.com",
        "eyecon.mobi",
        "yellowpages.in",
        "sulekha.com",
        "indiamart.com"
    ]

    medium_risk_sites = [
        "linkedin.com",
        "facebook.com",
        "instagram.com",
        "shaadi.com",
        "jeevansathi.com"
    ]

    url_lower = url.lower()

    for site in high_risk_sites:
        if site in url_lower:
            return "HIGH"

    for site in medium_risk_sites:
        if site in url_lower:
            return "MEDIUM"

    return "LOW"


def get_overall_risk(high_count: int, medium_count: int) -> str:
    if high_count >= 3:
        return "CRITICAL"
    elif high_count >= 1:
        return "HIGH"
    elif medium_count >= 2:
        return "MEDIUM"
    else:
        return "LOW"


if __name__ == "__main__":
    name = input("Enter your full name: ")
    city = input("Enter your city: ")
    phone = input("Enter phone number (optional, press Enter to skip): ")

    result = check_data_brokers(name, phone, city)

    print(f"\nResults for {result['name']}:")
    print(f"Total listings found: {result['total_listings']}")
    print(f"High risk listings: {result.get('high_risk_listings', 0)}")
    print(f"Overall risk level: {result['risk_level']}")

    if result['findings']:
        print("\nTop findings:")
        for f in result['findings'][:5]:
            print(f"  [{f['risk']}] {f['title']}")
            print(f"  URL: {f['url']}")
            print()
    else:
        print("\nNo public listings found!")