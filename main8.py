import base64
import io
import os
import re

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image, UnidentifiedImageError


GROQ_URL = "https://api.groq.com/openai/v1"
VISION_MODEL = os.getenv(
    "GROQ_VISION_MODEL",
    "meta-llama/llama-4-scout-17b-16e-instruct",
)

TUTOR = (
    "You are a friendly tutor for students aged 8 to 16. Look at the picture "
    "and answer the question simply, step by step. If the picture or question "
    "is not suitable for children, say that you cannot help with it."
)

BLOCKED_WORDS = (
    "weapon",
    "gun",
    "bomb",
    "drugs",
    "suicide",
    "self-harm",
    "nude",
    "naked",
    "gore",
)
BLOCKED_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(word) for word in BLOCKED_WORDS) + r")\b",
    re.IGNORECASE,
)


def get_api_key() -> str | None:
    load_dotenv()
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key

    try:
        return st.secrets.get("GROQ_API_KEY")
    except (FileNotFoundError, KeyError):
        return None


def get_client() -> OpenAI | None:
    key = get_api_key()
    if not key:
        return None
    return OpenAI(api_key=key, base_url=GROQ_URL)


def is_safe(question: str) -> tuple[bool, str]:
    if not question.strip():
        return False, "please enter a question"
    if BLOCKED_PATTERN.search(question):
        return False, "it uses blocked or unsafe wording"
    return True, ""


def shrink(image_bytes: bytes, max_side: int = 1024) -> str:
    """Resize an image and return it as a base64-encoded JPEG."""
    with Image.open(io.BytesIO(image_bytes)) as source:
        image = source.convert("RGB")
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def explain_image(
    image_bytes: bytes,
    question: str,
    max_tokens: int = 700,
) -> tuple[str, str]:
    """Return (answer, error). Only one value is populated."""
    safe, reason = is_safe(question)
    if not safe:
        return "", f"Cannot answer: {reason}."

    client = get_client()
    if client is None:
        return "", "GROQ_API_KEY is not configured in .env or Streamlit secrets."

    try:
        photo = shrink(image_bytes)
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"{TUTOR}\n\nQuestion: {question}"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{photo}",
                            },
                        },
                    ],
                }
            ],
            max_tokens=max_tokens,
        )
        answer = response.choices[0].message.content if response.choices else None
        if answer and answer.strip():
            return answer.strip(), ""
        return "", "The vision model returned an empty response."
    except UnidentifiedImageError:
        return "", "The uploaded file is not a valid image."
    except Exception as error:
        return "", f"Groq request failed: {error}"


def setup_ui() -> None:
    st.set_page_config(
        page_title="Photo Tutor",
        page_icon="📸",
        layout="centered",
    )
    st.title("📸 Photo Tutor")
    st.write("Upload a photo and ask a question about it.")
    st.session_state.setdefault("history", [])


def export_history() -> bytes:
    text = "\n\n".join(
        f"Q: {item['question']}\nA: {item['answer']}"
        for item in st.session_state.history
    )
    return text.encode("utf-8")


def main() -> None:
    setup_ui()

    if st.session_state.history:
        st.download_button(
            "Download conversation",
            data=export_history(),
            file_name="photo-tutor.txt",
            mime="text/plain",
        )

    with st.form("photo_tutor_form", clear_on_submit=True):
        photo = st.file_uploader(
            "Upload a photo",
            type=["png", "jpg", "jpeg"],
        )
        question = st.text_input("What would you like to know?")
        submitted = st.form_submit_button("Explain")

    if submitted:
        if photo is None:
            st.warning("Please upload a photo.")
        else:
            question = question.strip()
            with st.spinner("Looking at the photo..."):
                answer, error = explain_image(photo.getvalue(), question)

            if error:
                st.error(error)
            else:
                st.session_state.history.insert(
                    0,
                    {"question": question, "answer": answer},
                )
                st.rerun()

    if st.button("Clear conversation"):
        st.session_state.history = []
        st.rerun()

    if st.session_state.history:
        st.markdown("### Conversation")
        for index, item in enumerate(st.session_state.history, start=1):
            st.markdown(f"**Question {index}:** {item['question']}")
            st.markdown(item["answer"])


if __name__ == "__main__":
    main()
