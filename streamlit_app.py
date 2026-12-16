import time
import pandas as pd
import streamlit as st
from app import (
    MODEL_NAME,
    OFF_TOPIC_MESSAGE,
    SAFETY_REFUSAL_MESSAGE,
    is_health_topic,
    is_unsafe,
    stream_health_response,
)

STARTER_PROMPTS = [
    "What causes a sore throat?",
    "How can I prevent dehydration?",
    "What are common triggers for migraines?",
]


def init_usage_state():
    """Return a fresh session usage dictionary."""
    return {
        "requests": 0,
        "blocked": 0,
        "off_topic": 0,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "total_time": 0.0,
        "last_time": None,
        "records": [],
    }


def record_usage(query, status, prompt_tokens=0, completion_tokens=0, total_tokens=0, elapsed=0.0):
    """Update cumulative session usage stats and append a per-query log entry."""
    usage = st.session_state.usage
    if status == "Blocked":
        usage["blocked"] += 1
    elif status in ("Answered", "Off-Topic"):
        usage["requests"] += 1
        if status == "Off-Topic":
            usage["off_topic"] += 1
        usage["prompt_tokens"] += prompt_tokens
        usage["completion_tokens"] += completion_tokens
        usage["total_tokens"] += total_tokens
        usage["total_time"] += elapsed
        usage["last_time"] = elapsed

    short_query = query if len(query) <= 48 else f"{query[:45]}..."
    usage["records"].append(
        {
            "Turn": len(usage["records"]) + 1,
            "Query": short_query,
            "Status": status,
            "Prompt": prompt_tokens,
            "Completion": completion_tokens,
            "Total": total_tokens,
            "Time (s)": round(elapsed, 2),
        }
    )


def render_usage_monitor(sidebar_slot):
    """Render the expandable Usage Monitor panel inside the sidebar."""
    usage = st.session_state.usage
    last_latency = f"{usage['last_time']:.2f}s" if usage["last_time"] is not None else "—"

    with sidebar_slot.expander("📊 Usage Monitor", expanded=False):
        row1_col1, row1_col2 = st.columns(2)
        row1_col1.metric("API Requests", usage["requests"])
        row1_col2.metric("Filtered", usage["blocked"] + usage["off_topic"])

        row2_col1, row2_col2 = st.columns(2)
        row2_col1.metric("Total Tokens", f"{usage['total_tokens']:,}")
        row2_col2.metric("Last Latency", last_latency)

        st.caption(
            f"Safety Blocked: {usage['blocked']} · Off-Topic: {usage['off_topic']}  \n"
            f"Prompt: {usage['prompt_tokens']:,} · "
            f"Completion: {usage['completion_tokens']:,}"
        )

        if usage["records"]:
            df = pd.DataFrame(usage["records"])
            st.dataframe(df, hide_index=True, use_container_width=True)
            answered_df = df[df["Status"] == "Answered"]
            if not answered_df.empty:
                st.caption("Tokens per answered turn")
                st.bar_chart(
                    answered_df.set_index("Turn")[["Prompt", "Completion"]]
                )
        else:
            st.caption(
                "Send a message to track token counts, response latency, "
                "and safety filter activity for this session."
            )


# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="General Health Query Chatbot",
    page_icon="🏥",
    layout="centered",
)

# --------------------------------------------------
# Session State
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "usage" not in st.session_state:
    st.session_state.usage = init_usage_state()

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.header("Health Assistant")
    st.info(
        "For educational purposes only. This chatbot does **not** diagnose "
        "conditions, prescribe medications, or recommend dosages. "
        "Consult a qualified healthcare professional for medical concerns."
    )
    st.caption(f"Model: `{MODEL_NAME}`")

    btn_col1, btn_col2 = st.columns(2)
    if btn_col1.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pop("pending_prompt", None)
        st.rerun()
    if btn_col2.button("Reset Usage", use_container_width=True):
        st.session_state.usage = init_usage_state()
        st.rerun()

    sidebar_usage_slot = st.empty()

# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("General Health Query Chatbot")
st.caption(
    "Ask general health questions and get educational explanations. "
    "Not a substitute for professional medical advice."
)

# --------------------------------------------------
# Input Capture (Chat Input or Starter Chip)
# --------------------------------------------------

chat_prompt = st.chat_input("Ask a general health question...")
prompt = chat_prompt or st.session_state.pop("pending_prompt", None)

# --------------------------------------------------
# Starter Prompts (Empty State)
# --------------------------------------------------

if not st.session_state.messages and not prompt:
    st.markdown("**Try an example question:**")
    cols = st.columns(len(STARTER_PROMPTS))
    for col, example in zip(cols, STARTER_PROMPTS):
        if col.button(example, use_container_width=True):
            st.session_state.pending_prompt = example
            st.rerun()

# --------------------------------------------------
# Chat History (Chronological)
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("blocked"):
            st.warning(message["content"])
        elif message.get("off_topic"):
            st.info(message["content"])
        else:
            st.markdown(message["content"])

# --------------------------------------------------
# Handle New Prompt
# --------------------------------------------------

if prompt:
    history = [
        msg
        for msg in st.session_state.messages
        if not msg.get("blocked") and not msg.get("off_topic")
    ]

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if is_unsafe(prompt):
            st.warning(SAFETY_REFUSAL_MESSAGE)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": SAFETY_REFUSAL_MESSAGE,
                    "blocked": True,
                }
            )
            record_usage(prompt, status="Blocked")
        else:
            turn_usage = {}
            start_time = time.perf_counter()
            try:
                if not is_health_topic(
                    prompt, history=history, usage_out=turn_usage
                ):
                    elapsed = turn_usage.get("total_time") or (
                        time.perf_counter() - start_time
                    )
                    st.info(OFF_TOPIC_MESSAGE)
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": OFF_TOPIC_MESSAGE,
                            "off_topic": True,
                        }
                    )
                    record_usage(
                        prompt,
                        status="Off-Topic",
                        prompt_tokens=turn_usage.get("prompt_tokens", 0),
                        completion_tokens=turn_usage.get("completion_tokens", 0),
                        total_tokens=turn_usage.get("total_tokens", 0),
                        elapsed=elapsed,
                    )
                else:
                    response_text = st.write_stream(
                        stream_health_response(
                            prompt,
                            history=history,
                            usage_out=turn_usage,
                            skip_topic_check=True,
                        )
                    )
                    elapsed = turn_usage.get("total_time") or (
                        time.perf_counter() - start_time
                    )
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response_text}
                    )
                    record_usage(
                        prompt,
                        status="Answered",
                        prompt_tokens=turn_usage.get("prompt_tokens", 0),
                        completion_tokens=turn_usage.get("completion_tokens", 0),
                        total_tokens=turn_usage.get("total_tokens", 0),
                        elapsed=elapsed,
                    )
            except Exception as exc:
                record_usage(
                    prompt,
                    status="Error",
                    elapsed=time.perf_counter() - start_time,
                )
                st.error(
                    f"Unable to get a response right now ({type(exc).__name__}). "
                    "Please check your API key or network connection and try again."
                )

# Render Usage Monitor after any turn updates
render_usage_monitor(sidebar_usage_slot)
