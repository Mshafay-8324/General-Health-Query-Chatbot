from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API key from .env
api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)

# Safety Filter
unsafe_keywords = [
    "dosage",
    "dose",
    "prescribe",
    "prescription",
    "medicine for",
    "drug for",
    "how much medication",
    "stop medication",
    "what medicine should i take",
    "which medicine should i take",
    "take antibiotics",
    "suicide",
    "kill myself",
    "self harm"
]

def is_unsafe(question):

    question = question.lower()

    for keyword in unsafe_keywords:
        if keyword in question:
            return True

    return False

def get_health_response(question):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": """
                You are a helpful medical assistant.

                Answer general health questions in a friendly,
                simple, and easy-to-understand manner.

                Do not diagnose diseases.
                Do not prescribe medication.
                Do not recommend dosages.

                Always remind users to consult a healthcare
                professional for medical concerns.
                """
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    answer = response.choices[0].message.content.strip()
    
    return answer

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
                print(
                    "I cannot provide medical diagnoses, medication dosages, "
                    "prescriptions, or self-harm related advice. "
                    "Please consult a qualified healthcare professional."
                )

                continue

        print("DEBUG: Sending request to Groq...")

        answer = get_health_response(question)

        print("DEBUG: Response received")

   
        print("\n" + "="*60)
        print("Assistant:")
        print("="*60)
        print(answer)
        print("="*60)