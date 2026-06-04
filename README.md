# General Health Query Chatbot

## Task Objective

The objective of this project was to build a General Health Query Chatbot capable of answering common health-related questions using a Large Language Model (LLM). The chatbot provides educational health information while applying prompt engineering and safety measures to prevent harmful medical advice.

---

## Dataset Used

No dataset was required for this project.

The chatbot generates responses using a pre-trained Large Language Model accessed through the Groq API. Knowledge is derived from the model's pre-trained understanding rather than a custom training dataset.

---

## Models Applied

### Large Language Model (LLM)

* Model: Llama 3.1 8B Instant
* Provider: Groq API
* Purpose: Generate natural language responses to user health-related questions

### Prompt Engineering

A custom system prompt was designed to instruct the model to:

* Act as a helpful medical assistant
* Provide friendly and easy-to-understand explanations
* Avoid diagnosing diseases
* Avoid prescribing medications
* Avoid recommending dosages
* Encourage consultation with healthcare professionals

### Safety Filters

Keyword-based safety filters were implemented to block requests involving:

* Medication dosages
* Prescriptions
* Drug recommendations
* Self-harm related questions

---

## System Features

* Health question answering chatbot
* Groq API integration
* Llama 3.1 LLM integration
* Prompt engineering for controlled responses
* Safety filtering mechanism
* Interactive Streamlit web interface
* Conversation history display
* Clear chat functionality

---

## Key Results and Findings

### Results

The chatbot successfully answered general health-related questions such as:

* What causes a sore throat?
* What is a headache?
* What causes migraine?

Responses were generated quickly through the Groq API and presented in a user-friendly Streamlit interface.

### Findings

* Prompt engineering significantly improved response quality and consistency.
* Safety filters effectively blocked potentially harmful medical queries.
* Large Language Models can provide useful educational health information but should not replace professional medical advice.
* Combining LLMs with safety mechanisms creates a more responsible AI-powered health assistant.

---

## Technologies Used

* Python
* Streamlit
* Groq API
* Llama 3.1 8B Instant
* python-dotenv

---

## Disclaimer

This chatbot is intended for educational purposes only and should not be used for medical diagnosis, treatment, prescriptions, or emergency situations. Users should consult qualified healthcare professionals for medical concerns.
