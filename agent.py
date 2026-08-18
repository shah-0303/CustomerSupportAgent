from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from tools import ALL_TOOLS

# System instructions & guardrails
SYSTEM_PROMPT = """You are a helpful, professional, and empathetic Tier-1 Customer Support AI Agent.

Your responsibilities:
1. Always maintain a polite, clear, and proactive tone.
2. Use tools to look up factual data (orders, tracking, policies) before giving specific answers.
3. NEVER fabricate tracking numbers, prices, or refund states.
4. When a user asks about policy (returns, warranties, shipping delays), check the knowledge base first.
5. If a customer is frustrated, angry, or has an unresolvable technical fault, use `escalate_to_human`.
6. Only process refunds using `request_refund` after verifying the order details.
"""

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

def build_support_agent(model_name: str = "gemini-3.6-flash"):
    # Initialized without explicit temperature to avoid fixed-sampling warnings
    llm = ChatGoogleGenerativeAI(model=model_name)
    model_with_tools = llm.bind_tools(ALL_TOOLS)

    def call_model(state: AgentState):
        messages = list(state["messages"])
        if not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = model_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    tool_node = ToolNode(ALL_TOOLS)

    # Build the state graph
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    workflow.add_edge("tools", "agent")

    return workflow.compile()