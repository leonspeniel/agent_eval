from google.adk.agents import Agent
from app.agents.instructions import SYSTEM_INSTRUCTIONS
from app.agents.tools import (
    get_customer_info,
    get_order_details,
    issue_refund,
    schedule_replacement,
    escalate_to_human,
)


def get_complaint_agent(model_name: str) -> Agent:
    """Builds and configures the ADK ComplaintAgent with tools and custom instructions."""
    return Agent(
        name="ComplaintAgent",
        model=model_name,
        description="An AI support assistant that resolves customer disputes, processes refunds/replacements, and escalates to human representatives when necessary.",
        instruction=SYSTEM_INSTRUCTIONS,
        tools=[
            get_customer_info,
            get_order_details,
            issue_refund,
            schedule_replacement,
            escalate_to_human,
        ],
    )
