from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API key from .env
api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)

while True:

    question = input("\nAsk a health question (type exit to quit): ").strip()

    if not question:
        continue

    if question.lower() == "exit":
        break

    print("DEBUG: Sending request to Groq...")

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

    print("DEBUG: Response received")

    answer = response.choices[0].message.content.strip()

    print("\n" + "="*60)
    print("Assistant:")
    print("="*60)
    print(answer)
    print("="*60)