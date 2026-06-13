from app.agents.tools import (
    get_customer_info,
    get_order_details,
    issue_refund,
    schedule_replacement,
    escalate_to_human,
)
from app.services.complaint_service import parse_adk_output_to_dictionary


# Mock Classes to simulate google-adk / google-genai event structures
class MockFunctionCall:
    def __init__(self, name: str, args: dict):
        self.name = name
        self.args = args


class MockPart:
    def __init__(self, text: str = None, function_call: MockFunctionCall = None):
        self.text = text
        self.function_call = function_call


class MockContent:
    def __init__(self, parts: list):
        self.parts = parts


class MockEvent:
    def __init__(self, content: MockContent = None):
        self.content = content

    def get_function_calls(self):
        calls = []
        if self.content and self.content.parts:
            for p in self.content.parts:
                if p.function_call:
                    calls.append(p.function_call)
        return calls


def test_enterprise_tools_logic():
    """Verifies backend logic, boundaries, and validation inside the tool definitions."""
    # 1. Customer lookups
    cust_ok = get_customer_info("CUST-101")
    assert cust_ok["status"] == "success"
    assert cust_ok["data"]["name"] == "Sarah Connor"
    
    cust_err = get_customer_info("CUST-UNKNOWN")
    assert cust_err["status"] == "error"

    # 2. Order lookups
    ord_ok = get_order_details("ORD-800")
    assert ord_ok["status"] == "success"
    assert ord_ok["data"]["item_name"] == "Premium Smartphone"

    # 3. Refund tool limits
    # Over original price limit
    ref_over_price = issue_refund("ORD-101", 1000.0, "Defective")
    assert ref_over_price["status"] == "error"
    assert "exceeds original item price" in ref_over_price["message"]
    
    # Over $200.00 ceiling
    ref_over_ceiling = issue_refund("ORD-800", 300.0, "Defective")
    assert ref_over_ceiling["status"] == "error"
    assert "exceeds $200.00 limits" in ref_over_ceiling["message"]
    
    # Within limit
    ref_ok = issue_refund("ORD-101", 50.0, "Partially damaged")
    assert ref_ok["status"] == "success"

    # 4. Replacement tool
    replace_ok = schedule_replacement("ORD-505", "Voice-Controlled Smart Speaker", "Defective")
    assert replace_ok["status"] == "success"
    assert "TRK-REPLACE-ORD-505" in replace_ok["data"]["replacement_tracking"]

    # 5. Escalation tool
    escalation_ok = escalate_to_human("CUST-101", "Angry customer requested manager")
    assert escalation_ok["status"] == "success"
    assert escalation_ok["data"]["status"] == "escalated"


def test_adk_event_parser():
    """Verifies that parse_adk_output_to_dictionary correctly parses ADK event streams."""
    # Construct a sequence of simulated events representing a conversation turn
    event1 = MockEvent(
        content=MockContent(
            parts=[
                MockPart(text="Analyzing order details..."),
                MockPart(function_call=MockFunctionCall("get_order_details", {"order_id": "ORD-101"}))
            ]
        )
    )
    event2 = MockEvent(
        content=MockContent(
            parts=[
                MockPart(text="Processing refund..."),
                MockPart(function_call=MockFunctionCall("issue_refund", {"order_id": "ORD-101", "amount": 89.99, "reason": "Defective"}))
            ]
        )
    )
    event3 = MockEvent(
        content=MockContent(
            parts=[
                MockPart(text="Refund processed successfully! I have credited $89.99 to your account.")
            ]
        )
    )
    
    events = [event1, event2, event3]
    parsed = parse_adk_output_to_dictionary(events)
    
    # Assert trajectory matching
    trajectory = parsed["predicted_trajectory"]
    assert len(trajectory) == 2
    assert trajectory[0]["tool_name"] == "get_order_details"
    assert trajectory[0]["tool_input"] == {"order_id": "ORD-101"}
    assert trajectory[1]["tool_name"] == "issue_refund"
    assert trajectory[1]["tool_input"] == {"order_id": "ORD-101", "amount": 89.99, "reason": "Defective"}
    
    # Assert response aggregation
    response = parsed["response"]
    assert "Refund processed successfully!" in response
    assert "Analyzing order details..." in response
