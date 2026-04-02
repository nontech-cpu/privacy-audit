def calculate_privacy_score(
    breach_result: dict,
    broker_result: dict,
    social_result: dict
) -> dict:
    """
    Takes results from all 3 agents and
    calculates an overall Privacy Score (0-100).
    Higher score = safer.
    Lower score = more exposed.
    """

    # Start with perfect score
    score = 100

    # ── Breach deductions ─────────────────────────
    breach_count = breach_result.get("breaches_found", 0)
    if breach_count == 0:
        breach_deduction = 0
    elif breach_count <= 2:
        breach_deduction = 20
    elif breach_count <= 5:
        breach_deduction = 35
    else:
        breach_deduction = 50

    # ── Broker deductions ─────────────────────────
    broker_count = broker_result.get("high_risk_listings", 0)
    if broker_count == 0:
        broker_deduction = 0
    elif broker_count <= 2:
        broker_deduction = 15
    elif broker_count <= 5:
        broker_deduction = 25
    else:
        broker_deduction = 35

    # ── Social deductions ─────────────────────────
    social_risk = social_result.get("risk_level", "LOW")
    if social_risk == "LOW":
        social_deduction = 0
    elif social_risk == "MEDIUM":
        social_deduction = 10
    elif social_risk == "HIGH":
        social_deduction = 20
    else:
        social_deduction = 30

    # ── Final score ───────────────────────────────
    total_deduction = breach_deduction + broker_deduction + social_deduction
    final_score = max(0, score - total_deduction)

    return {
        "privacy_score": final_score,
        "grade": get_grade(final_score),
        "breakdown": {
            "breach_deduction": breach_deduction,
            "broker_deduction": broker_deduction,
            "social_deduction": social_deduction,
            "total_deduction": total_deduction
        },
        "summary": get_summary(final_score)
    }


def get_grade(score: int) -> str:
    if score >= 80:
        return "SAFE"
    elif score >= 60:
        return "GOOD"
    elif score >= 40:
        return "AT RISK"
    elif score >= 20:
        return "DANGER"
    else:
        return "CRITICAL"


def get_summary(score: int) -> str:
    if score >= 80:
        return "Your digital privacy is well protected. Keep it up!"
    elif score >= 60:
        return "You have some exposure but nothing critical. Fix the flagged issues."
    elif score >= 40:
        return "You have significant exposure. Take action on the priority items."
    elif score >= 20:
        return "Your data is highly exposed. Immediate action needed."
    else:
        return "Critical exposure detected. Act immediately to protect yourself."


if __name__ == "__main__":
    # Test with sample data
    breach_result = {"breaches_found": 2}
    broker_result = {"high_risk_listings": 1}
    social_result = {"risk_level": "MEDIUM"}

    result = calculate_privacy_score(
        breach_result,
        broker_result,
        social_result
    )

    print(f"Privacy Score: {result['privacy_score']} / 100")
    print(f"Grade: {result['grade']}")
    print(f"Summary: {result['summary']}")
    print(f"\nScore Breakdown:")
    print(f"  Breach deduction:  -{result['breakdown']['breach_deduction']}")
    print(f"  Broker deduction:  -{result['breakdown']['broker_deduction']}")
    print(f"  Social deduction:  -{result['breakdown']['social_deduction']}")
    print(f"  Total deduction:   -{result['breakdown']['total_deduction']}")