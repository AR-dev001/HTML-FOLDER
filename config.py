import os

from dotenv import load_dotenv

load_dotenv()


def _get_secret(name: str) -> str | None:
    value = os.getenv(name)
    if value:
        return value

    try:
        import streamlit as st

        return st.secrets.get(name)
    except (FileNotFoundError, KeyError):
        return None


GROQ_API_KEY = _get_secret("GROQ_API_KEY")
HF_API_KEY = _get_secret("HF_API_KEY")

HF_MODELS = [
    "Qwen/Qwen2.5-7B-Instruct"
]

GROQ_MODELS = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]
