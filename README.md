ShopAssist AI is a customer support agent for an online store. It answers questions about orders, payments, delivery, refunds and store policies by calling tools instead of guessing.

What's inside:
- 10 tools: order lookup, customer lookup, payment/delivery status, order totals, shipping fee, refund eligibility, product stock, support tickets, and policy search over a text knowledge base
- Pydantic validation on tool inputs
- Guardrails: tool allowlist, blocked forbidden actions, max 4 model turns, and screening of tool outputs for prompt injection
- LangGraph workflow with fallback handling
- Streamlit chat frontend
