# app/core/llm.py

from langchain_google_genai import ChatGoogleGenerativeAI
import os


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",   # fast + cheap (good for your pipeline)
        temperature=0.2,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )