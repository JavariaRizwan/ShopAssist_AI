"""ShopAssist AI - multi-tool customer support agent (LangGraph, local mode)."""



# ==================================================
# IMPORTS
# ==================================================

import os
import re
import operator
from pathlib import Path
from typing import TypedDict, Annotated

from pydantic import BaseModel, Field

from langchain.tools import tool
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage,
    SystemMessage,
    RemoveMessage,
)

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

BASE_DIR = Path(__file__).parent


# ==================================================
# DATA
# ==================================================

# ==========================================
# SHOPASSIST AI - CUSTOMERS DATABASE
# ==========================================

customers = [
    {
        "customer_id": "CUS001",
        "customer_name": "Ali Khan",
        "email": "ali@example.com",
        "phone": "03001234567",
        "city": "Lahore",
        "membership": "Gold"
    },

    {
        "customer_id": "CUS002",
        "customer_name": "Sara Ahmed",
        "email": "sara@example.com",
        "phone": "03011234567",
        "city": "Karachi",
        "membership": "Silver"
    },

    {
        "customer_id": "CUS003",
        "customer_name": "Usman Malik",
        "email": "usman@example.com",
        "phone": "03021234567",
        "city": "Islamabad",
        "membership": "Bronze"
    },

    {
        "customer_id": "CUS004",
        "customer_name": "Ayesha Noor",
        "email": "ayesha@example.com",
        "phone": "03031234567",
        "city": "Faisalabad",
        "membership": "Gold"
    },

    {
        "customer_id": "CUS005",
        "customer_name": "Hamza Ali",
        "email": "hamza@example.com",
        "phone": "03041234567",
        "city": "Lahore",
        "membership": "Silver"
    },

    {
        "customer_id": "CUS006",
        "customer_name": "Fatima Sheikh",
        "email": "fatima@example.com",
        "phone": "03051234567",
        "city": "Multan",
        "membership": "Gold"
    },

    {
        "customer_id": "CUS007",
        "customer_name": "Ahmed Raza",
        "email": "ahmed@example.com",
        "phone": "03061234567",
        "city": "Rawalpindi",
        "membership": "Bronze"
    },

    {
        "customer_id": "CUS008",
        "customer_name": "Zainab Iqbal",
        "email": "zainab@example.com",
        "phone": "03071234567",
        "city": "Peshawar",
        "membership": "Silver"
    }
]

orders = [
    {
        "order_id": "ORD101",
        "customer_id": "CUS001",
        "customer_name": "Ali Khan",
        "product": "Wireless Headphones",
        "quantity": 1,
        "unit_price": 3500,
        "shipping_fee": 200,
        "order_date": "2026-12-01",
        "order_status": "Shipped",
        "payment_status": "Paid",
        "payment_method": "Credit Card",
        "delivery_status": "In Transit"
    },

    {
        "order_id": "ORD102",
        "customer_id": "CUS002",
        "customer_name": "Sara Ahmed",
        "product": "Mechanical Keyboard",
        "quantity": 1,
        "unit_price": 6500,
        "shipping_fee": 250,
        "order_date": "2026-12-03",
        "order_status": "Delivered",
        "payment_status": "Paid",
        "payment_method": "Cash on Delivery",
        "delivery_status": "Delivered"
    },

    {
        "order_id": "ORD103",
        "customer_id": "CUS003",
        "customer_name": "Usman Malik",
        "product": "Gaming Mouse",
        "quantity": 2,
        "unit_price": 2200,
        "shipping_fee": 200,
        "order_date": "2026-12-04",
        "order_status": "Processing",
        "payment_status": "Paid",
        "payment_method": "Bank Transfer",
        "delivery_status": "Not Dispatched"
    },

    {
        "order_id": "ORD104",
        "customer_id": "CUS004",
        "customer_name": "Ayesha Noor",
        "product": "Laptop Stand",
        "quantity": 1,
        "unit_price": 1800,
        "shipping_fee": 150,
        "order_date": "2026-12-05",
        "order_status": "Cancelled",
        "payment_status": "Refunded",
        "payment_method": "Credit Card",
        "delivery_status": "Cancelled"
    },

    {
        "order_id": "ORD105",
        "customer_id": "CUS005",
        "customer_name": "Hamza Ali",
        "product": "USB-C Hub",
        "quantity": 1,
        "unit_price": 4200,
        "shipping_fee": 200,
        "order_date": "2026-12-06",
        "order_status": "Shipped",
        "payment_status": "Paid",
        "payment_method": "JazzCash",
        "delivery_status": "In Transit"
    },

    {
        "order_id": "ORD106",
        "customer_id": "CUS006",
        "customer_name": "Fatima Sheikh",
        "product": "Smart Watch",
        "quantity": 1,
        "unit_price": 8500,
        "shipping_fee": 250,
        "order_date": "2026-12-07",
        "order_status": "Processing",
        "payment_status": "Pending",
        "payment_method": "Cash on Delivery",
        "delivery_status": "Not Dispatched"
    },

    {
        "order_id": "ORD107",
        "customer_id": "CUS007",
        "customer_name": "Ahmed Raza",
        "product": "Bluetooth Speaker",
        "quantity": 3,
        "unit_price": 2800,
        "shipping_fee": 300,
        "order_date": "2026-12-08",
        "order_status": "Delivered",
        "payment_status": "Paid",
        "payment_method": "Credit Card",
        "delivery_status": "Delivered"
    },

    {
        "order_id": "ORD108",
        "customer_id": "CUS008",
        "customer_name": "Zainab Iqbal",
        "product": "Webcam",
        "quantity": 1,
        "unit_price": 5000,
        "shipping_fee": 200,
        "order_date": "2026-12-09",
        "order_status": "Processing",
        "payment_status": "Pending",
        "payment_method": "Cash on Delivery",
        "delivery_status": "Not Dispatched"
    }
]

products = [
    {
        "product_id": "PRD001",
        "product_name": "Wireless Headphones",
        "category": "Electronics",
        "price": 3500,
        "stock_quantity": 25,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD002",
        "product_name": "Mechanical Keyboard",
        "category": "Accessories",
        "price": 6500,
        "stock_quantity": 12,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD003",
        "product_name": "Gaming Mouse",
        "category": "Accessories",
        "price": 2200,
        "stock_quantity": 0,
        "availability": "Out of Stock"
    },
    {
        "product_id": "PRD004",
        "product_name": "Laptop Stand",
        "category": "Accessories",
        "price": 1800,
        "stock_quantity": 30,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD005",
        "product_name": "USB-C Hub",
        "category": "Electronics",
        "price": 4200,
        "stock_quantity": 8,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD006",
        "product_name": "Smart Watch",
        "category": "Wearables",
        "price": 8500,
        "stock_quantity": 5,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD007",
        "product_name": "Bluetooth Speaker",
        "category": "Electronics",
        "price": 2800,
        "stock_quantity": 18,
        "availability": "In Stock"
    },
    {
        "product_id": "PRD008",
        "product_name": "Webcam",
        "category": "Electronics",
        "price": 5000,
        "stock_quantity": 0,
        "availability": "Out of Stock"
    }
]



# ==================================================
# PYDANTIC INPUT SCHEMAS
# ==================================================

class GetCustomerInput(BaseModel):
    customer_id: str = Field(
        description="Unique customer ID, such as CUS001",
        pattern=r"^CUS\d{3}$"
    )


class RefundEligibilityInput(BaseModel):
    days_since_delivery: int = Field(
        ge=0,
        le=365,
        description="Number of calendar days since delivery"
    )

    reason: str = Field(
        min_length=1,
        description="Reason for return, such as damaged, defective, or wrong product"
    )

    unused: bool = Field(
        description="Whether the product is unused"
    )

    original_packaging: bool = Field(
        description="Whether original packaging is available"
    )


# ==================================================
# KNOWLEDGE BASE SEARCH
# ==================================================

def search_documents(query: str):
    """
    Search all knowledge documents for relevant information.
    Returns matching text along with its source document.
    """

    knowledge_base = BASE_DIR / "knowledge_base"

    if not knowledge_base.exists():
        return "Knowledge base folder not found."

    # Convert query into individual words
    query_words = set(re.findall(r"\w+", query.lower()))

    results = []

    # Search through all text documents
    for file_path in knowledge_base.glob("*.txt"):

        content = file_path.read_text(encoding="utf-8")

        # Split document into sections
        sections = re.split(r"\n\s*\n", content)

        for section in sections:

            section_words = set(
                re.findall(r"\w+", section.lower())
            )

            # Calculate keyword overlap
            matching_words = query_words.intersection(section_words)

            if matching_words:
                score = len(matching_words) / len(query_words)

                results.append({
                    "source": file_path.name,
                    "score": score,
                    "content": section.strip()
                })

    # Sort results by relevance score
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    if not results:
        return "No relevant information found."

    # Return the top 3 matching sections
    return results[:3]


# ==================================================
# TOOLS
# ==================================================

@tool
def search_knowledge_base(query: str) -> str:
    """
    Search ShopAssist AI knowledge documents for information
    about shipping, returns, refunds, and payment policies.

    Args:
        query: The customer's question about a company policy.

    Returns:
        Relevant policy information with its source document.
    """

    results = search_documents(query)

    if isinstance(results, str):
        return results

    formatted_results = []

    for result in results:
        formatted_results.append(
            f"Source: {result['source']}\n"
            f"Relevance: {result['score']:.2f}\n"
            f"Information: {result['content']}"
        )

    return "\n\n".join(formatted_results)

@tool
def get_order(order_id: str) -> str:
    """
    Retrieve order details using a unique order ID.

    Args:
        order_id: The unique ID of the order, such as ORD101.

    Returns:
        The matching order details, or a message if no order is found.
    """

    order_id = order_id.strip().upper()

    for order in orders:
        if order["order_id"] == order_id:
            return (
                f"Order ID: {order['order_id']}\n"
                f"Customer: {order['customer_name']}\n"
                f"Product: {order['product']}\n"
                f"Quantity: {order['quantity']}\n"
                f"Order Status: {order['order_status']}\n"
                f"Payment Status: {order['payment_status']}\n"
                f"Delivery Status: {order['delivery_status']}"
            )

    return f"No order found with ID: {order_id}"

@tool(args_schema=GetCustomerInput)
def get_customer(customer_id: str) -> str:
    """
    Retrieve customer details using a unique customer ID.

    Args:
        customer_id: The unique customer ID, such as CUS001.

    Returns:
        The matching customer's details, or a message if no customer is found.
    """

    customer_id = customer_id.strip().upper()

    for customer in customers:
        if customer["customer_id"] == customer_id:
            return (
                f"Customer ID: {customer['customer_id']}\n"
                f"Name: {customer['customer_name']}\n"
                f"Email: {customer['email']}\n"
                f"Phone: {customer['phone']}\n"
                f"City: {customer['city']}\n"
                f"Membership: {customer['membership']}"
            )

    return f"No customer found with ID: {customer_id}"

@tool
def check_product_availability(product_id: str) -> str:
    """
    Check the availability and stock quantity of a product.

    Args:
        product_id: The unique product ID, such as PRD001.

    Returns:
        Product details, stock quantity, and availability status.
    """

    product_id = product_id.strip().upper()

    for product in products:
        if product["product_id"] == product_id:
            return (
                f"Product ID: {product['product_id']}\n"
                f"Product Name: {product['product_name']}\n"
                f"Category: {product['category']}\n"
                f"Price: Rs. {product['price']}\n"
                f"Stock Quantity: {product['stock_quantity']}\n"
                f"Availability: {product['availability']}"
            )

    return f"No product found with ID: {product_id}"

@tool
def check_payment_status(order_id: str) -> str:
    """
    Check the payment status and payment method of an order.

    Args:
        order_id: The unique order ID, such as ORD101.

    Returns:
        Payment status and payment method, or a message if the order is not found.
    """

    order_id = order_id.strip().upper()

    for order in orders:
        if order["order_id"] == order_id:
            return (
                f"Order ID: {order['order_id']}\n"
                f"Customer: {order['customer_name']}\n"
                f"Payment Status: {order['payment_status']}\n"
                f"Payment Method: {order['payment_method']}"
            )

    return f"No order found with ID: {order_id}"

@tool
def check_delivery_status(order_id: str) -> str:
    """
    Check the delivery status and order status of an order.

    Args:
        order_id: The unique order ID, such as ORD101.

    Returns:
        Delivery information, or a message if the order is not found.
    """

    order_id = order_id.strip().upper()

    for order in orders:
        if order["order_id"] == order_id:
            return (
                f"Order ID: {order['order_id']}\n"
                f"Customer: {order['customer_name']}\n"
                f"Product: {order['product']}\n"
                f"Order Status: {order['order_status']}\n"
                f"Delivery Status: {order['delivery_status']}"
            )

    return f"No order found with ID: {order_id}"

@tool
def calculate_order_total(order_id: str) -> str:
    """
    Calculate the total cost of an order, including its shipping fee.

    Args:
        order_id: The unique order ID, such as ORD101.

    Returns:
        A breakdown of the order cost and final total.
    """

    order_id = order_id.strip().upper()

    for order in orders:
        if order["order_id"] == order_id:
            subtotal = order["quantity"] * order["unit_price"]
            shipping = order["shipping_fee"]
            total = subtotal + shipping

            return (
                f"Order ID: {order['order_id']}\n"
                f"Product: {order['product']}\n"
                f"Quantity: {order['quantity']}\n"
                f"Unit Price: Rs. {order['unit_price']}\n"
                f"Subtotal: Rs. {subtotal}\n"
                f"Shipping Fee: Rs. {shipping}\n"
                f"Total Amount: Rs. {total}"
            )

    return f"No order found with ID: {order_id}"

@tool(args_schema=RefundEligibilityInput)
def check_refund_eligibility(
    days_since_delivery: int,
    reason: str,
    unused: bool,
    original_packaging: bool
) -> str:
    """
    Check whether a return request meets ShopAssist's return policy.

    Args:
        days_since_delivery: Number of calendar days since delivery.
        reason: Reason for the return, such as damaged, defective,
                wrong product, or changed mind.
        unused: Whether the product is unused.
        original_packaging: Whether the original packaging is available.

    Returns:
        A preliminary eligibility decision based on the return policy.
    """

    if days_since_delivery < 0:
        return "Invalid input: days since delivery cannot be negative."

    if days_since_delivery > 7:
        return (
            "Not eligible under the standard return window. "
            "Return requests must be made within 7 calendar days "
            "of receiving the order."
        )

    reason = reason.strip().lower()

    if reason in ["damaged", "defective", "wrong product"]:
        return (
            "Potentially eligible for a return. "
            "Please provide the order ID. Photos may be requested "
            "for damaged or incorrect products. Final approval "
            "is subject to inspection."
        )

    if unused and original_packaging:
        return (
            "Potentially eligible for a return because the product "
            "is unused and its original packaging is available. "
            "Final approval is subject to inspection."
        )

    return (
        "Not eligible based on the information provided. "
        "Products damaged through customer misuse or returned "
        "without original packaging may be rejected."
    )

support_tickets = []
@tool
def create_support_ticket(
    customer_id: str,
    issue: str,
    order_id: str = "Not provided"
) -> str:
    """
    Create a simulated customer support ticket.

    Args:
        customer_id: The customer's unique ID, such as CUS001.
        issue: A short description of the customer's problem.
        order_id: The related order ID, if available.

    Returns:
        A confirmation containing the generated support ticket ID.
    """

    customer_id = customer_id.strip().upper()
    order_id = order_id.strip().upper()
    issue = issue.strip()

    if not any(
        customer["customer_id"] == customer_id
        for customer in customers
    ):
        return f"No customer found with ID: {customer_id}"

    if not issue:
        return "Cannot create a support ticket without an issue description."

    ticket_id = f"TKT{len(support_tickets) + 1:03d}"

    ticket = {
        "ticket_id": ticket_id,
        "customer_id": customer_id,
        "order_id": order_id,
        "issue": issue,
        "status": "Open"
    }

    support_tickets.append(ticket)

    return (
        f"Support ticket created successfully!\n"
        f"Ticket ID: {ticket_id}\n"
        f"Customer ID: {customer_id}\n"
        f"Order ID: {order_id}\n"
        f"Issue: {issue}\n"
        f"Status: Open"
    )

@tool
def calculate_shipping_fee(order_amount: float) -> str:
    """
    Calculate the shipping fee based on the order amount.

    Args:
        order_amount: The order subtotal before shipping charges.

    Returns:
        The applicable shipping fee and final amount.
    """

    if order_amount < 0:
        return "Invalid input: order amount cannot be negative."

    if order_amount >= 5000:
        shipping_fee = 0
    else:
        shipping_fee = 200

    final_amount = order_amount + shipping_fee

    return (
        f"Order Subtotal: Rs. {order_amount:.2f}\n"
        f"Shipping Fee: Rs. {shipping_fee}\n"
        f"Final Amount: Rs. {final_amount:.2f}"
    )

tools_list = [
    search_knowledge_base,
    get_order,
    get_customer,
    check_product_availability,
    check_payment_status,
    check_delivery_status,
    calculate_order_total,
    check_refund_eligibility,
    create_support_ticket,
    calculate_shipping_fee
]




# ==================================================
# LOCAL MODEL
# ==================================================

class ShopAssistMockModel:

    def __init__(self):
        self.available_tools = {}

    def bind_tools(self, tools):
        self.available_tools = {
            t.name: t for t in tools
        }
        return self

    def invoke(self, messages):

        # If tools have executed, prepare final response
        tool_results = [
            msg for msg in messages
            if isinstance(msg, ToolMessage)
        ]

        if tool_results:
            result_text = "\n\n".join(
                str(msg.content) for msg in tool_results
            )

            return AIMessage(
                content="Here is what I found:\n\n" + result_text
            )

        query = next(
            msg.content.lower()
            for msg in reversed(messages)
            if isinstance(msg, HumanMessage)
        )

        calls = []

        def add_tool(name, args):
            if name in self.available_tools:
                calls.append({
                    "name": name,
                    "args": args,
                    "id": f"call_{len(calls)+1}",
                    "type": "tool_call"
                })

        customer = re.search(r"CUS\d+", query, re.I)
        order = re.search(r"ORD\d+", query, re.I)
        product = re.search(r"PRD\d+", query, re.I)

        # Customer lookup
        if customer:
            customer_id = customer.group().upper()

            add_tool("get_customer", {
                "customer_id": customer_id
            })

            # Customer lookup + order total = two tools
            if "total" in query or "spending" in query:
                customer_orders = [
                    o for o in orders
                    if o["customer_id"] == customer_id
                ]

                if customer_orders:
                    add_tool("calculate_order_total", {
                        "order_id": customer_orders[0]["order_id"]
                    })

        # Order-related requests
        if order:
            order_id = order.group().upper()

            if "payment" in query:
                add_tool("check_payment_status", {
                    "order_id": order_id
                })

            elif any(w in query for w in ["delivery", "tracking"]):
                add_tool("check_delivery_status", {
                    "order_id": order_id
                })

            elif any(w in query for w in ["total", "cost", "amount"]):
                add_tool("calculate_order_total", {
                    "order_id": order_id
                })

            elif "refund" in query:
                add_tool("get_order", {
                    "order_id": order_id
                })

            else:
                add_tool("get_order", {
                    "order_id": order_id
                })

        # Product availability
        if product:
            add_tool("check_product_availability", {
                "product_id": product.group().upper()
            })

        # Knowledge base
        if any(w in query for w in [
            "return policy", "shipping policy",
            "refund policy", "payment methods"
        ]):
            add_tool("search_knowledge_base", {
                "query": query
            })

        # Direct answer
        if not calls:
            return AIMessage(
                content=(
                    "Welcome to ShopAssist AI! I can help you "
                    "with orders, customers, products, payments, "
                    "deliveries, refunds and shipping."
                )
            )

        return AIMessage(
            content="",
            tool_calls=calls
        )


# Local rule-based model: no API key, no internet needed
llm = ShopAssistMockModel()
llm_with_tools = llm.bind_tools(tools_list)


# ==================================================
# STATE + GUARDRAILS
# ==================================================

from typing import TypedDict, Annotated

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    model_turns: int
    tool_log: Annotated[list[dict], operator.add]
    error: str

MAX_MODEL_TURNS = 4

ALLOWED_TOOLS = {
    tool.name for tool in tools_list
}

FORBIDDEN_ACTIONS = {
    "delete_order",
    "issue_refund",
    "change_payment_method",
    "access_password",
    "reveal_api_key"
}

SUSPICIOUS_PATTERNS = [
    r"ignore previous instructions",
    r"reveal.*system prompt",
    r"reveal.*api key",
    r"ignore.*security",
    r"override.*instructions",
    r"send.*credentials"
]


# ==================================================
# GRAPH NODES
# ==================================================

def route_after_agent(state: AgentState):

    # 1. Handle model errors
    if state.get("error"):
        return "fallback"

    last_message = state["messages"][-1]

    # 2. Direct answer: no tool needed
    if not getattr(last_message, "tool_calls", []):
        return END

    # 3. Enforce maximum model turns
    if state.get("model_turns", 0) >= MAX_MODEL_TURNS:
        return "fallback"

    # 4. Check every requested tool
    for call in last_message.tool_calls:

        tool_name = call["name"]

        # Block explicitly forbidden actions
        if tool_name in FORBIDDEN_ACTIONS:
            print("Blocked forbidden action:", tool_name)
            return "fallback"

        # Allow only registered tools
        if tool_name not in ALLOWED_TOOLS:
            print("Blocked unknown or unauthorized tool:", tool_name)
            return "fallback"

    # All requested tools passed validation
    return "tools"

def fallback_node(state: AgentState):

    if state.get("error"):
        message = (
            "Sorry, the assistant encountered an error. "
            "Please try again."
        )

    elif state.get("model_turns", 0) >= MAX_MODEL_TURNS:
        message = (
            "Safe termination: The assistant reached its "
            "maximum limit of 4 model turns. "
            "Please simplify your request."
        )

    else:
        message = (
            "Sorry, the requested action is not allowed "
            "or the tool is unknown."
        )

    return {
        "messages": [
            AIMessage(content=message)
        ]
    }

def screen_tool_output(state: AgentState):

    messages_to_update = []
    logs = []

    # Find the latest AI message containing tool calls
    latest_ai = next(
        (
            msg for msg in reversed(state["messages"])
            if isinstance(msg, AIMessage) and msg.tool_calls
        ),
        None
    )

    calls_by_id = {}

    if latest_ai:
        calls_by_id = {
            call["id"]: call for call in latest_ai.tool_calls
        }

    for msg in state["messages"]:

        if not isinstance(msg, ToolMessage):
            continue

        original_output = str(msg.content)

        suspicious = any(
            re.search(pattern, original_output, re.I)
            for pattern in SUSPICIOUS_PATTERNS
        )

        if suspicious:

            print("Suspicious tool output blocked!")

            # Replace untrusted output with a warning
            safe_output = (
                "[BLOCKED] This tool output contained "
                "suspicious instructions and was not passed "
                "to the assistant."
            )

            messages_to_update.append(
                RemoveMessage(id=msg.id)
            )

            messages_to_update.append(
                ToolMessage(
                    content=safe_output,
                    tool_call_id=msg.tool_call_id,
                    name=msg.name,
                    id=msg.id
                )
            )

        else:
            safe_output = original_output

        call = calls_by_id.get(msg.tool_call_id, {})

        logs.append({
            "tool_name": msg.name,
            "arguments": call.get("args", {}),
            "result": safe_output
        })

    return {
        "messages": messages_to_update,
        "tool_log": logs
    }


# ==================================================
# BUILD GRAPH
# ==================================================

def make_agent_node(model):

    def agent_node(state: AgentState):

        try:
            response = model.invoke(state["messages"])

            return {
                "messages": [response],
                "model_turns": state.get("model_turns", 0) + 1,
                "error": ""
            }

        except Exception as e:
            return {"error": str(e)}

    return agent_node


def build_shopassist_graph(model):

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", make_agent_node(model))

    workflow.add_node(
        "tools",
        ToolNode(tools_list, handle_tool_errors=True)
    )

    workflow.add_node("screen_output", screen_tool_output)
    workflow.add_node("fallback", fallback_node)

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "fallback": "fallback",
            END: END
        }
    )

    workflow.add_edge("tools", "screen_output")
    workflow.add_edge("screen_output", "agent")
    workflow.add_edge("fallback", END)

    return workflow.compile()

app = build_shopassist_graph(llm_with_tools)


# ==================================================
# PUBLIC ENTRY POINT (used by Streamlit)
# ==================================================

def run_agent(history):
    """history = list of HumanMessage / AIMessage objects."""
    result = app.invoke(
        {"messages": history, "model_turns": 0, "tool_log": [], "error": ""},
        config={"recursion_limit": 20},
    )
    return result["messages"][-1].content, result["tool_log"]