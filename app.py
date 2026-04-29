import streamlit as st


st.set_page_config(page_title="AI Support Agent with Rule-based Reasoning", layout="centered")

st.title("🤖 AI Support Ticket Resolver")
st.write("Mini Digital Employee that reads, reasons, and acts")

ticket = st.text_area("Enter Customer Support Ticket:")

if st.button("Resolve issue") and ticket:

    with st.spinner("Thinking like an AI agent..."):

        ticket_lower = ticket.lower()

        # Category detection
        if "payment" in ticket_lower or "charged" in ticket_lower or "refund" in ticket_lower:
            category = "Billing"
            priority = "High"
            actions = """
- Verify transaction logs
- Initiate refund
- Notify finance team
"""
        elif "login" in ticket_lower or "password" in ticket_lower or "account" in ticket_lower:
            category = "Account"
            priority = "Medium"
            actions = """
- Check account status
- Reset credentials
- Assist user with login
"""
        elif "error" in ticket_lower or "crash" in ticket_lower or "bug" in ticket_lower:
            category = "Technical"
            priority = "High"
            actions = """
- Reproduce the issue
- Check system logs
- Escalate to engineering team
"""
        else:
            category = "Other"
            priority = "Low"
            actions = """
- Gather more information
- Route to appropriate department
"""

        response_text = f"""
We apologize for the inconvenience. Our team is actively looking into your issue related to {category.lower()} concerns and will resolve it shortly.
"""

        output = f"""
Category: {category}\n
Priority: {priority}

Response:
{response_text}

Actions:
{actions}

Confidence: 85%
"""

    # Display output AFTER processing
    st.subheader("🧠 AI Agent Output")
    st.write(output)

    # Follow-up question 
    followup_prompt = f"""
    Based on this ticket: "{ticket}"
    Ask ONE smart follow-up question to better resolve the issue.
    """
    question = "Could you please provide more details about your issue so we can assist you better? or any additional issue related to your ticket"
    st.subheader("❓ Suggested Follow-up Question")
    st.write(question)
    st.subheader("💬 Continue Conversation")

user_reply = st.text_input("Reply")

if user_reply:
    st.write("Thank you for the information. Our team will  resolve your issue as soon as possible.")