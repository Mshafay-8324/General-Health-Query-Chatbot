import streamlit as st
from app import get_health_response

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="General Health Query Chatbot",
    page_icon="🏥",
    layout="centered"
)

# --------------------------------------------------
# Custom Styling
# --------------------------------------------------

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.chat-container {
    background-color: #2e2f2e;
    padding: 20px;
    border-radius: 12px;
}

.user-box {
    background-color: #3e3f3e;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
}

.assistant-box {
    background-color: #1e1e1e;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 20px;
}

.stButton button {
    width: 100%;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("🏥 General Health Query Chatbot")

st.markdown("""
Ask general health-related questions and receive
AI-generated educational information.

⚠️ This chatbot does **not** provide medical diagnosis,
prescriptions, or dosage recommendations.
""")

st.divider()

# --------------------------------------------------
# Session State
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------
# Input Area
# --------------------------------------------------

question = st.text_input(
    "Enter your health question:",
    placeholder="Example: What causes a sore throat?"
)

col1, col2 = st.columns([3, 1])

with col1:
    ask_button = st.button("Ask")

with col2:
    clear_button = st.button("Clear")

# --------------------------------------------------
# Clear Chat
# --------------------------------------------------

if clear_button:
    st.session_state.messages = []
    st.rerun()

# --------------------------------------------------
# Generate Response
# --------------------------------------------------

if ask_button and question:

    with st.spinner("Thinking..."):

        response = get_health_response(question)

        st.session_state.messages.append(
            {"user": question, "assistant": response}
        )

# --------------------------------------------------
# Chat History
# --------------------------------------------------

for chat in reversed(st.session_state.messages):

    st.markdown(
        f"""
        <div class="user-box">
        <strong>👤 You:</strong><br>
        {chat['user']}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="assistant-box">
        <strong>🤖 Assistant:</strong><br>
        {chat['assistant']}
        </div>
        """,
        unsafe_allow_html=True
    )

# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "Educational purposes only. Consult a qualified healthcare professional for medical concerns."
)