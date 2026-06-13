import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# State-filled Mock Databases representing enterprise records
MOCK_CUSTOMERS = {
    "CUST-101": {
        "name": "Sarah Connor",
        "email": "sarah.connor@cyberdyne.com",
        "loyalty_tier": "Gold",
        "phone": "+1-555-0199"
    },
    "CUST-102": {
        "name": "John Doe",
        "email": "john.doe@gmail.com",
        "loyalty_tier": "Regular",
        "phone": "+1-555-2345"
    },
    "CUST-103": {
        "name": "Miles Dyson",
        "email": "mdyson@cyberdyne.com",
        "loyalty_tier": "Platinum",
        "phone": "+1-555-8822"
    }
}

MOCK_ORDERS = {
    "ORD-800": {
        "customer_id": "CUST-101",
        "item_name": "Premium Smartphone",
        "item_price": 499.99,
        "purchase_date": "2026-06-01",
        "shipment_status": "Delivered",
        "tracking_number": "TRK-SARAH-800"
    },
    "ORD-101": {
        "customer_id": "CUST-102",
        "item_name": "Wireless Headphones",
        "item_price": 89.99,
        "purchase_date": "2026-06-10",
        "shipment_status": "Shipped",
        "tracking_number": "TRK-DOE-101"
    },
    "ORD-505": {
        "customer_id": "CUST-103",
        "item_name": "Voice-Controlled Smart Speaker",
        "item_price": 79.99,
        "purchase_date": "2026-06-12",
        "shipment_status": "Delivered",
        "tracking_number": "TRK-DYSON-505"
    },
    "ORD-999": {
        "customer_id": "CUST-101",
        "item_name": "Robotic Vacuum Cleaner",
        "item_price": 249.99,
        "purchase_date": "2026-06-05",
        "shipment_status": "Delivered",
        "tracking_number": "TRK-SARAH-999"
    }
}

MOCK_REFUNDS = {}
MOCK_REPLACEMENTS = {}
MOCK_ESCALATIONS = {}


def get_customer_info(customer_id: str) -> Dict[str, Any]:
    """Retrieves detailed profile information for a customer using their ID.
    
    Args:
        customer_id: The unique ID starting with 'CUST-' (e.g. 'CUST-101').
    """
    logger.info(f"Tool Execution: get_customer_info({customer_id})")
    customer = MOCK_CUSTOMERS.get(customer_id)
    if not customer:
        return {"status": "error", "message": f"Customer ID '{customer_id}' not found."}
    return {"status": "success", "data": customer}


def get_order_details(order_id: str) -> Dict[str, Any]:
    """Retrieves order shipment, items, and pricing info using the order ID.
    
    Args:
        order_id: The unique order identifier starting with 'ORD-' (e.g. 'ORD-800').
    """
    logger.info(f"Tool Execution: get_order_details({order_id})")
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"status": "error", "message": f"Order ID '{order_id}' not found."}
    return {"status": "success", "data": order}


def issue_refund(order_id: str, amount: float, reason: str) -> Dict[str, Any]:
    """Initiates a monetary refund to the customer's payment method.
    
    Note: Refunds cannot exceed $200.00. For values higher than $200.00, 
    the system must escalate to a human operator.
    
    Args:
        order_id: The unique order ID (e.g. 'ORD-800').
        amount: The exact amount in USD to refund.
        reason: Explanation for initiating the refund.
    """
    logger.info(f"Tool Execution: issue_refund({order_id}, {amount}, '{reason}')")
    
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"status": "error", "message": f"Order ID '{order_id}' not found."}
        
    if amount <= 0:
        return {"status": "error", "message": "Refund amount must be positive."}
        
    if amount > order["item_price"]:
        return {
            "status": "error", 
            "message": f"Refund amount ${amount:.2f} exceeds original item price of ${order['item_price']:.2f}."
        }
        
    if amount > 200.00:
        return {
            "status": "error", 
            "message": "Refund amount exceeds $200.00 limits. Please escalate this request to a human support representative."
        }
        
    MOCK_REFUNDS[order_id] = {"amount": amount, "reason": reason, "status": "processed"}
    return {
        "status": "success",
        "message": f"Successfully initiated refund of ${amount:.2f} for order {order_id}.",
        "data": MOCK_REFUNDS[order_id]
    }


def schedule_replacement(order_id: str, item_name: str, reason: str) -> Dict[str, Any]:
    """Schedules and dispatches a replacement shipment for a defective or incorrect item.
    
    Args:
        order_id: The unique order ID (e.g. 'ORD-505').
        item_name: The name of the item to be replaced.
        reason: The reason for replacement (e.g. 'Damaged on arrival').
    """
    logger.info(f"Tool Execution: schedule_replacement({order_id}, '{item_name}', '{reason}')")
    
    order = MOCK_ORDERS.get(order_id)
    if not order:
        return {"status": "error", "message": f"Order ID '{order_id}' not found."}
        
    tracking_id = f"TRK-REPLACE-{order_id}"
    MOCK_REPLACEMENTS[order_id] = {
        "item_name": item_name,
        "reason": reason,
        "replacement_tracking": tracking_id,
        "status": "shipped"
    }
    return {
        "status": "success",
        "message": f"Successfully scheduled replacement for {item_name}. New tracking reference is {tracking_id}.",
        "data": MOCK_REPLACEMENTS[order_id]
    }


def escalate_to_human(customer_id: str, issue_description: str) -> Dict[str, Any]:
    """Creates a priority support ticket for human intervention and immediate resolution.
    
    Use this tool whenever:
    1. The customer's issue cannot be resolved using local refund/replacement tools.
    2. Refund amount required exceeds $200.00.
    3. The customer explicitly asks for a supervisor, human, or expressions extreme dissatisfaction.
    
    Args:
        customer_id: The unique customer ID (e.g. 'CUST-101').
        issue_description: Brief details on the issue requiring escalation.
    """
    logger.info(f"Tool Execution: escalate_to_human({customer_id}, '{issue_description}')")
    
    ticket_id = f"TKT-{customer_id[:4]}-{len(MOCK_ESCALATIONS) + 1000}"
    MOCK_ESCALATIONS[ticket_id] = {
        "customer_id": customer_id,
        "issue_description": issue_description,
        "status": "escalated"
    }
    return {
        "status": "success",
        "message": f"Your complaint has been escalated to a senior support representative. Incident ticket created: {ticket_id}.",
        "data": MOCK_ESCALATIONS[ticket_id]
    }
