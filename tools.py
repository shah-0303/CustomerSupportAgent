from langchain_core.tools import tool
from database import get_order_by_id, record_support_ticket, process_refund_record
from knowledge_base import search_policy_docs

@tool
def lookup_order_status(order_id: str) -> str:
    """Retrieve full details, delivery updates, tracking info, and customer tier for a given order ID (e.g., ORD-9011)."""
    order = get_order_by_id(order_id)
    if not order:
        return f"Order ID '{order_id}' was not found in the database. Please verify the ID with the customer."
    
    return (
        f"Order Summary for {order['order_id']}:\n"
        f"- Customer: {order['customer_name']} (Tier: {order['customer_tier']}, ID: {order['customer_id']})\n"
        f"- Product: {order['product_name']}\n"
        f"- Price: ${order['price']:.2f}\n"
        f"- Order Date: {order['order_date']}\n"
        f"- Status: {order['status']}\n"
        f"- Carrier: {order['carrier']} | Tracking: {order['tracking_number']}\n"
        f"- Estimated Delivery: {order['delivery_estimate']}"
    )

@tool
def search_knowledge_base(query: str) -> str:
    """Search company support policies, warranty rules, shipping timelines, returns, and FAQs."""
    return search_policy_docs(query)

@tool
def request_refund(order_id: str, reason: str) -> str:
    """Initiate a formal refund for an order if it meets policy criteria."""
    order = get_order_by_id(order_id)
    if not order:
        return f"Cannot process refund: Order '{order_id}' not found."
    
    if order["status"] == "Refunded":
        return f"Order '{order_id}' has already been refunded."
    
    success = process_refund_record(order_id)
    if success:
        return (
            f"Success: Refund processed for Order {order_id} ({order['product_name']}) "
            f"for the amount of ${order['price']:.2f}. Reason logged: {reason}. "
            f"Notification email sent to {order['customer_email']}."
        )
    return "Failed to process refund due to internal database error."

@tool
def escalate_to_human(order_id: str, customer_id: str, issue_description: str, urgency: str = "High") -> str:
    """Escalate unresolved, complex, or emotionally sensitive issues to a live human representative."""
    ticket_id = record_support_ticket(
        order_id=order_id or "N/A",
        customer_id=customer_id or "Unknown",
        summary=issue_description,
        urgency=urgency
    )
    return (
        f"Escalation Ticket #{ticket_id} created successfully with priority [{urgency}]. "
        f"A human support specialist has been dispatched and will take over or follow up within 2 hours."
    )

ALL_TOOLS = [lookup_order_status, search_knowledge_base, request_refund, escalate_to_human]