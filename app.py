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

# Safety Filter
SAFETY_REFUSAL_MESSAGE = (
    "I cannot provide medical diagnoses, medication dosages, "
    "prescriptions, or self-harm related advice. "
    "Please consult a qualified healthcare professional."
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

Answer general health questions in a friendly,
simple, and easy-to-understand manner.

Do not diagnose diseases.
Do not prescribe, recommend, or name specific medications, drugs, pills, or over-the-counter medicines.
If asked what medication or pill to take, refuse to suggest any drug names and advise consulting a doctor or pharmacist.
Do not recommend dosages.

Always remind users to consult a healthcare
professional for medical concerns.
""".strip()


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
    """Return a complete health response, enforcing the safety filter first."""
    if is_unsafe(question):
        return SAFETY_REFUSAL_MESSAGE

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=build_messages(question, history),
    )

    return response.choices[0].message.content.strip()


def stream_health_response(question, history=None, usage_out=None):
    """Yield response text chunks from Groq, or yield the safety refusal if blocked.

    If ``usage_out`` dict is provided, it is populated with token/timing stats
    from the final stream chunk when available.
    """
    if is_unsafe(question):
        yield SAFETY_REFUSAL_MESSAGE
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
        if usage is not None and usage_out is not None:
            usage_out.update(
                {
                    "prompt_tokens": usage.prompt_tokens,
                    "completion_tokens": usage.completion_tokens,
                    "total_tokens": usage.total_tokens,
                    "total_time": usage.total_time,
                }
            )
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