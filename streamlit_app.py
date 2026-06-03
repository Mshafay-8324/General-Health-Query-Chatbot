import streamlit as st
from app import is_unsafe, get_health_response

# Page settings
st.set_page_config(
    page_title="General Health Query Chatbot",
    page_icon="🩺",
    layout="centered"
)

# Header
st.title("General Health Query Chatbot")

st.write(
    "Ask general health-related questions and receive educational information."
)

# User Input
question = st.text_input(
    "Enter your health question:"
)

# Ask Button
if st.button("Ask"):

    if not question.strip():
        st.warning("Please enter a question.")

    elif is_unsafe(question):
        st.error(
            "I cannot provide medical diagnoses, medication dosages, "
            "prescriptions, or self-harm related advice. "
            "Please consult a qualified healthcare professional."
        )

    else:

        with st.spinner("Generating response..."):

            try:

                answer = get_health_response(question)

                st.subheader("Assistant")

                st.write(answer)

            except Exception as e:

                st.error(f"Error: {e}")

# Disclaimer
st.markdown("---")

st.caption(
    "Disclaimer: This chatbot provides general educational "
    "information only and is not a substitute for professional "
    "medical advice, diagnosis, or treatment."
)