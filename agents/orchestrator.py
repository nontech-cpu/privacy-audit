from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
from agents.dark_web_agent import check_email_breach
from agents.broker_agent import check_data_brokers
from agents.social_agent import check_social_footprint
from agents.risk_scorer import calculate_privacy_score
from agents.cleanup_agent import generate_cleanup_plan
from dotenv import load_dotenv

load_dotenv()

# ── State definition ──────────────────────────────────────────
# This is like a shared notebook that all agents read and write to
class PrivacyAuditState(TypedDict):
    # User inputs
    name: str
    email: str
    phone: Optional[str]
    city: Optional[str]

    # Agent results
    breach_result: Optional[dict]
    broker_result: Optional[dict]
    social_result: Optional[dict]
    score_result: Optional[dict]
    cleanup_result: Optional[dict]

    # Status
    current_step: str
    is_complete: bool


# ── Agent node functions ──────────────────────────────────────
# Each function = one node in the graph
# Each node reads from state, does its job, writes back to state

def run_dark_web_agent(state: PrivacyAuditState) -> PrivacyAuditState:
    """Node 1 - Check email breaches"""
    print("\n[1/5] Running Dark Web Agent...")
    result = check_email_breach(state["email"])
    return {
        **state,
        "breach_result": result,
        "current_step": "dark_web_complete"
    }


def run_broker_agent(state: PrivacyAuditState) -> PrivacyAuditState:
    """Node 2 - Check data broker listings"""
    print("\n[2/5] Running Broker Agent...")
    result = check_data_brokers(
        state["name"],
        state.get("phone", ""),
        state.get("city", "")
    )
    return {
        **state,
        "broker_result": result,
        "current_step": "broker_complete"
    }


def run_social_agent(state: PrivacyAuditState) -> PrivacyAuditState:
    """Node 3 - Check social footprint"""
    print("\n[3/5] Running Social Footprint Agent...")
    result = check_social_footprint(
        state["name"],
        state["email"],
        state.get("city", "")
    )
    return {
        **state,
        "social_result": result,
        "current_step": "social_complete"
    }


def run_risk_scorer(state: PrivacyAuditState) -> PrivacyAuditState:
    """Node 4 - Calculate privacy score"""
    print("\n[4/5] Calculating Privacy Score...")
    result = calculate_privacy_score(
        state["breach_result"],
        state["broker_result"],
        state["social_result"]
    )
    return {
        **state,
        "score_result": result,
        "current_step": "scoring_complete"
    }


def run_cleanup_agent(state: PrivacyAuditState) -> PrivacyAuditState:
    """Node 5 - Generate cleanup plan"""
    print("\n[5/5] Generating Cleanup Plan...")
    result = generate_cleanup_plan(
        state["breach_result"],
        state["broker_result"],
        state["social_result"],
        state["score_result"]
    )
    return {
        **state,
        "cleanup_result": result,
        "current_step": "complete",
        "is_complete": True
    }


# ── Build the LangGraph ───────────────────────────────────────
def build_graph():
    """
    Creates the LangGraph state machine.
    Defines the order agents run in.
    """
    graph = StateGraph(PrivacyAuditState)

    # Add all nodes (agents) to the graph
    graph.add_node("dark_web_agent", run_dark_web_agent)
    graph.add_node("broker_agent", run_broker_agent)
    graph.add_node("social_agent", run_social_agent)
    graph.add_node("risk_scorer", run_risk_scorer)
    graph.add_node("cleanup_agent", run_cleanup_agent)

    # Define the flow — which agent runs after which
    graph.set_entry_point("dark_web_agent")
    graph.add_edge("dark_web_agent", "broker_agent")
    graph.add_edge("broker_agent", "social_agent")
    graph.add_edge("social_agent", "risk_scorer")
    graph.add_edge("risk_scorer", "cleanup_agent")
    graph.add_edge("cleanup_agent", END)

    return graph.compile()


# ── Main run function ─────────────────────────────────────────
def run_privacy_audit(name: str, email: str,
                      phone: str = "", city: str = "") -> dict:
    """
    Main function to run the full privacy audit.
    Call this from main.py or the frontend.
    """
    print(f"\nStarting Privacy Audit for {name}...")
    print("=" * 50)

    # Initial state
    initial_state = {
        "name": name,
        "email": email,
        "phone": phone,
        "city": city,
        "breach_result": None,
        "broker_result": None,
        "social_result": None,
        "score_result": None,
        "cleanup_result": None,
        "current_step": "starting",
        "is_complete": False
    }

    # Build and run the graph
    graph = build_graph()
    final_state = graph.invoke(initial_state)

    print("\n" + "=" * 50)
    print("Privacy Audit Complete!")

    return final_state


if __name__ == "__main__":
    name  = input("Enter your full name: ")
    email = input("Enter your email: ")
    city  = input("Enter your city (optional): ")
    phone = input("Enter phone (optional): ")

    result = run_privacy_audit(name, email, phone, city)

    print(f"\nFinal Privacy Score: {result['score_result']['privacy_score']} / 100")
    print(f"Grade: {result['score_result']['grade']}")
    print(f"\nCleanup Plan:\n{result['cleanup_result']['cleanup_plan']}")