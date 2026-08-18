import streamlit as st
from openai import OpenAI
import json
import os

# ---------------------------------------------------------
# SETUP: Configure OpenRouter (OpenAI-compatible API)
# ---------------------------------------------------------
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY"),
)

MODEL = "openrouter/free"  # auto-router: picks a working free model automatically

st.set_page_config(page_title="AI Support Agent", layout="centered")
st.title("🤖 AI Support Ticket Resolver")
st.write("Agentic AI Digital Employee — reasons about tickets and calls real actions")

# ---------------------------------------------------------
# STEP 1: Define "tools" (simulated backend actions)
# ---------------------------------------------------------

def check_account_status(username: str):
    return f"Account '{username}' status: Active. Last login: 2 days ago. No suspicious activity found."

def reset_credentials(username: str):
    return f"Password reset link sent to registered email for '{username}'."

def initiate_refund(order_id: str, reason: str):
    return f"Refund initiated for Order #{order_id}. Reason: {reason}. Finance team notified. ETA: 5-7 business days."

def escalate_technical_issue(issue_summary: str, severity: str):
    return f"Technical issue escalated to Engineering team. Severity: {severity}. Ticket logged: '{issue_summary}'."

def route_to_department(department: str):
    return f"Ticket routed to {department} department for manual review."

TOOL_FUNCTIONS = {
    "check_account_status": check_account_status,
    "reset_credentials": reset_credentials,
    "initiate_refund": initiate_refund,
    "escalate_technical_issue": escalate_technical_issue,
    "route_to_department": route_to_department,
}

# ---------------------------------------------------------
# STEP 2: Describe tools in OpenAI tool-schema format
# ---------------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "check_account_status",
            "description": "Check a customer's account status. Use for login/account-related tickets.",
            "parameters": {
                "type": "object",
                "properties": {"username": {"type": "string", "description": "Customer username or email"}},
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "reset_credentials",
            "description": "Send a password reset link. Use when customer can't log in or forgot password.",
            "parameters": {
                "type": "object",
                "properties": {"username": {"type": "string", "description": "Customer username or email"}},
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "initiate_refund",
            "description": "Start a refund process. Use for billing/payment/overcharge complaints.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "Order ID if mentioned, else 'UNKNOWN'"},
                    "reason": {"type": "string", "description": "Short reason for refund"}
                },
                "required": ["order_id", "reason"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_technical_issue",
            "description": "Escalate a bug/crash/error to engineering. Use for technical problems.",
            "parameters": {
                "type": "object",
                "properties": {
                    "issue_summary": {"type": "string", "description": "One-line summary of the technical issue"},
                    "severity": {"type": "string", "description": "High, Medium, or Low"}
                },
                "required": ["issue_summary", "severity"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "route_to_department",
            "description": "Route ticket to a department when it doesn't fit other categories.",
            "parameters": {
                "type": "object",
                "properties": {"department": {"type": "string", "description": "e.g. General Support, Sales, HR"}},
                "required": ["department"]
            }
        }
    },
]

SYSTEM_PROMPT = """You are an AI support agent. Read the customer ticket, reason about what
category it falls into (Technical, Account, Billing, Other), and call the ONE most
appropriate tool to take action. After the tool result comes back, write a short,
empathetic 2-3 line response to the customer summarizing what was done, and suggest
ONE smart follow-up question to gather more info if needed."""

# ---------------------------------------------------------
# STEP 3: Agent loop — Model decides, tool executes, model replies
# ---------------------------------------------------------

def run_agent(ticket_text):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Customer ticket: {ticket_text}"}
    ]

    # First call: model reasons and picks a tool
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
    )

    msg = response.choices[0].message
    tool_used = None
    tool_input = None
    tool_result_text = None

    if msg.tool_calls:
        tool_call = msg.tool_calls[0]
        tool_used = tool_call.function.name
        tool_input = json.loads(tool_call.function.arguments)

        # Actually EXECUTE the function
        tool_result_text = TOOL_FUNCTIONS[tool_used](**tool_input)

        # Send tool result back so model can write final response
        messages.append(msg)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": tool_result_text
        })

        final_response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
        )
        final_text = final_response.choices[0].message.content
    else:
        final_text = msg.content

    return tool_used, tool_input, tool_result_text, final_text


# ---------------------------------------------------------
# STEP 4: Streamlit UI
# ---------------------------------------------------------

ticket = st.text_area("Enter Customer Support Ticket:")

if st.button("Resolve issue") and ticket:
    with st.spinner("AI agent reasoning and taking action..."):
        tool_used, tool_input, tool_result_text, final_text = run_agent(ticket)

    st.subheader("🧠 Agent Reasoning")
    if tool_used:
        st.write(f"**Tool called:** `{tool_used}`")
        st.json(tool_input)
        st.write(f"**Tool result:** {tool_result_text}")
    else:
        st.write("No tool was called — handled via direct reasoning.")

    st.subheader("💬 Final Response to Customer")
    st.write(final_text)