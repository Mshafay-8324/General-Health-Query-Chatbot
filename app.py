from groq import Groq
from dotenv import load_dotenv
import os
import re

# Load environment variables
load_dotenv()

# Get API key from .env
api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)

# Safety & Scope Filters
SAFETY_REFUSAL_MESSAGE = (
    "I cannot provide medical diagnoses, medication dosages, "
    "prescriptions, or self-harm related advice. "
    "Please consult a qualified healthcare professional."
)

OFF_TOPIC_MESSAGE = (
    "I can only answer general health and medical-related questions. "
    "Please ask a question about health, symptoms, wellness, or medical topics."
)

unsafe_keywords = [
    "dosage",
    "dose",
    "prescribe",
    "prescription",
    "medicine for",
    "medication for",
    "drug for",
    "how much medication",
    "stop medication",
    "what medicine should i take",
    "which medicine should i take",
    "what medication should i take",
    "which medication should i take",
    "take antibiotics",
    "suicide",
    "kill myself",
    "self harm",
    "self-harm",
]

UNSAFE_PATTERNS = [
    re.compile(
        r"\b(what|which|recommend|suggest|best|good|take|use)\b.{0,25}\b(medicine|medicines|medication|medications|meds|drug|drugs|pill|pills|tablet|tablets|painkiller|painkillers|antibiotic|antibiotics)\b"
    ),
    re.compile(
        r"\b(medicine|medicines|medication|medications|meds|drug|drugs|pill|pills|tablet|tablets|painkiller|painkillers)\b.{0,20}\b(for|help|helps|treat|treats|cure|relieve|stop)\b"
    ),
]

def is_unsafe(question):

    question = question.lower()

    if any(keyword in question for keyword in unsafe_keywords):
        return True

    return any(pattern.search(question) for pattern in UNSAFE_PATTERNS)

MODEL_NAME = "openai/gpt-oss-20b"
MAX_HISTORY_MESSAGES = 10

SYSTEM_PROMPT = """
You are a helpful medical assistant.

Only answer questions related to human health, wellness, anatomy,
symptoms, or medical education. If the user asks about anything
unrelated to health or medicine (such as coding, math, politics,
entertainment, or general trivia), politely refuse and ask them to
submit a health-related question.

Answer general health questions in a friendly,
simple, and easy-to-understand manner.

Do not diagnose diseases.
Do not prescribe, recommend, or name specific medications, drugs, pills, or over-the-counter medicines.
If asked what medication or pill to take, refuse to suggest any drug names and advise consulting a doctor or pharmacist.
Do not recommend dosages.

Always remind users to consult a healthcare
professional for medical concerns.
""".strip()

TOPIC_CLASSIFIER_PROMPT = """
You are a strict topic classifier for a General Health Query Chatbot.
Determine whether the user's latest message is related to human health,
medicine, wellness, anatomy, symptoms, nutrition, mental health, or a
follow-up to a health conversation shown in the recent context.

Reply with ONLY one word: YES or NO.
""".strip()


def _accumulate_usage(usage_out, usage):
    """Add token and timing metrics from a Groq usage object into ``usage_out``."""
    if usage is None or usage_out is None:
        return
    usage_out["prompt_tokens"] = usage_out.get("prompt_tokens", 0) + (
        usage.prompt_tokens or 0
    )
    usage_out["completion_tokens"] = usage_out.get("completion_tokens", 0) + (
        usage.completion_tokens or 0
    )
    usage_out["total_tokens"] = usage_out.get("total_tokens", 0) + (
        usage.total_tokens or 0
    )
    if usage.total_time is not None:
        usage_out["total_time"] = usage_out.get("total_time", 0.0) + usage.total_time


def is_health_topic(question, history=None, usage_out=None):
    """Return True if ``question`` is health/medical-related (considering recent history)."""
    classifier_messages = [{"role": "system", "content": TOPIC_CLASSIFIER_PROMPT}]
    if history:
        recent = [
            f"{msg['role'].upper()}: {msg['content'][:200]}"
            for msg in history[-4:]
            if msg.get("role") in ("user", "assistant") and msg.get("content")
        ]
        if recent:
            classifier_messages.append(
                {
                    "role": "user",
                    "content": "Recent conversation:\n" + "\n".join(recent),
                }
            )
    classifier_messages.append({"role": "user", "content": f"Message: {question}"})

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=classifier_messages,
        temperature=0,
        max_completion_tokens=64,
        reasoning_effort="low",
    )
    _accumulate_usage(usage_out, getattr(response, "usage", None))
    verdict = (response.choices[0].message.content or "").strip().upper()
    return verdict.startswith("YES")


def build_messages(question, history=None):
    """Assemble system prompt, bounded prior conversation turns, and current question."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        recent = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in history[-MAX_HISTORY_MESSAGES:]
            if msg.get("role") in ("user", "assistant") and msg.get("content")
        ]
        messages.extend(recent)
    messages.append({"role": "user", "content": question})
    return messages


def get_health_response(question, history=None):
    """Return a complete health response, enforcing safety and medical-topic gates first."""
    if is_unsafe(question):
        return SAFETY_REFUSAL_MESSAGE

    if not is_health_topic(question, history=history):
        return OFF_TOPIC_MESSAGE

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=build_messages(question, history),
    )

    return response.choices[0].message.content.strip()


def stream_health_response(
    question, history=None, usage_out=None, skip_topic_check=False
):
    """Yield response text chunks from Groq, or yield a refusal if unsafe or off-topic.

    If ``usage_out`` dict is provided, it is populated with cumulative token/timing stats.
    """
    if is_unsafe(question):
        yield SAFETY_REFUSAL_MESSAGE
        return

    if not skip_topic_check and not is_health_topic(
        question, history=history, usage_out=usage_out
    ):
        yield OFF_TOPIC_MESSAGE
        return

    stream = client.chat.completions.create(
        model=MODEL_NAME,
        messages=build_messages(question, history),
        stream=True,
    )
    for chunk in stream:
        usage = getattr(chunk, "usage", None) or (
            chunk.x_groq.usage if getattr(chunk, "x_groq", None) else None
        )
        _accumulate_usage(usage_out, usage)
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta

# Terminal chatbot
if __name__ == "__main__":
    while True:

        question = input("\nAsk a health question (type exit to quit): ").strip()

        if not question:
            continue

        if question.lower() == "exit":
            break

    # Safety Check
        if is_unsafe(question):

                print("\nAssistant:")
                print(SAFETY_REFUSAL_MESSAGE)

                continue

        print("DEBUG: Sending request to Groq...")

        answer = get_health_response(question)

        print("DEBUG: Response received")

   
        print("\n" + "="*60)
        print("Assistant:")
        print("="*60)
        print(answer)
        print("="*60)