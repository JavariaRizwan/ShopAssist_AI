import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from agent import run_agent

st.set_page_config(page_title="ShopAssist AI", page_icon="🛍️")
st.title("🛍️ ShopAssist AI")
st.caption("Orders, payments, delivery, refunds & policies")

if "history" not in st.session_state:
    st.session_state.history = []

for m in st.session_state.history:
    role = "user" if isinstance(m, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(m.content)

if prompt := st.chat_input("Ask about an order, e.g. Where is ORD101?"):
    st.session_state.history.append(HumanMessage(content=prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, tool_log = run_agent(st.session_state.history)
        st.markdown(answer)
        if tool_log:
            with st.expander("Tools used"):
                for t in tool_log:
                    st.code(f"{t['tool_name']}({t['arguments']})")

    st.session_state.history.append(AIMessage(content=answer))