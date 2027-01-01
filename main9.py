import io

import streamlit as st

from groq import generate_response
from main8 import explain_image, is_safe


MATH_SYSTEM = """You are Math Genie, a friendly and patient math tutor.
Solve with clear step-by-step reasoning, correct notation, and a final answer.
Verify when possible; mention an alternative method briefly if relevant."""


def teaching_answer(question: str) -> str:
    return generate_response(
        question,
        temperature=0.3,
        max_tokens=1024,
    )


def math_answer(problem: str, level: str) -> str:
    prompt = (
        f"{MATH_SYSTEM}\n\n"
        f"Difficulty: {level}\n"
        f"Math Problem: {problem}"
    )
    return generate_response(
        prompt,
        temperature=0.1,
        max_tokens=1024,
    )


def word_answer(word: str) -> str:
    prompt = (
        "You are Word Wizard, a friendly vocabulary tutor. Explain the word "
        "in simple language, give one short example sentence, and provide "
        "exactly two synonyms. Use this format:\n"
        "Meaning: ...\n"
        "Example: ...\n"
        "Synonyms: ..., ...\n\n"
        f"Word: {word}"
    )
    return generate_response(
        prompt,
        temperature=0.3,
        max_tokens=512,
    )


def export_txt(history: list[dict[str, str]]) -> io.BytesIO:
    text = "".join(
        f"Q{i}: {item['question']}\nA{i}: {item['answer']}\n\n"
        for i, item in enumerate(history, start=1)
    )
    bio = io.BytesIO(text.encode("utf-8"))
    bio.seek(0)
    return bio


def run_ai_teaching_assistant() -> None:
    st.title("Study Buddy")
    st.session_state.setdefault("history_ata", [])

    question = st.text_input("Enter your question:", key="q_ata")
    if st.button("Ask", key="a_ata"):
        question = question.strip()
        if not question:
            st.warning("Enter a question first.")
        else:
            with st.spinner("Thinking..."):
                answer = teaching_answer(question)
            st.session_state.history_ata.insert(
                0,
                {"question": question, "answer": answer},
            )

    if st.session_state.history_ata:
        st.download_button(
            "Download conversation",
            data=export_txt(st.session_state.history_ata),
            file_name="teaching-assistant.txt",
            mime="text/plain",
        )
        if st.button("Clear conversation", key="clear_ata"):
            st.session_state.history_ata = []
            st.rerun()

        st.markdown("### Conversation")
        for index, item in enumerate(st.session_state.history_ata, start=1):
            st.markdown(f"**Question {index}:** {item['question']}")
            st.markdown(item["answer"])


def run_math_mastermind() -> None:
    st.title("Math Genie")
    st.session_state.setdefault("history_mm", [])
    st.session_state.setdefault("k_mm", 0)

    with st.form("mm_form", clear_on_submit=True):
        problem = st.text_area(
            "Math problem:",
            height=100,
            key=f"mm_{st.session_state.k_mm}",
        )
        input_column, level_column = st.columns([3, 1])
        solve = input_column.form_submit_button("Solve", use_container_width=True)
        level = level_column.selectbox(
            "Level",
            ["Curious Beginner", "Growing Thinker", "Problem-Solving Pro"],
            index=1,
        )

    if solve:
        problem = problem.strip()
        if not problem:
            st.warning("Enter a math problem first.")
        else:
            with st.spinner("Solving..."):
                answer = math_answer(problem, level)
            st.session_state.history_mm.insert(
                0,
                {"question": problem, "answer": answer, "level": level},
            )
            st.session_state.k_mm += 1
            st.rerun()

    if st.session_state.history_mm:
        math_history = [
            {"question": item["question"], "answer": item["answer"]}
            for item in st.session_state.history_mm
        ]
        st.download_button(
            "Export solutions",
            data=export_txt(math_history),
            file_name="math-mastermind.txt",
            mime="text/plain",
        )
        if st.button("Clear solutions", key="clear_mm"):
            st.session_state.history_mm = []
            st.rerun()

        st.markdown("### Solution History")
        for index, item in enumerate(st.session_state.history_mm, start=1):
            st.markdown(
                f"**Problem {index}** · {item['level']}: "
                f"{item['question']}"
            )
            st.markdown(item["answer"])


def run_word_wizard() -> None:
    st.title("Word Wizard")
    st.write("Learn a word's meaning, see it in a sentence, and find synonyms.")
    st.session_state.setdefault("history_ww", [])

    word = st.text_input("Enter a word:", key="word_ww")
    if st.button("Explain word", key="explain_ww"):
        word = word.strip()
        if not word:
            st.warning("Enter a word first.")
        else:
            with st.spinner("Looking up the word..."):
                answer = word_answer(word)
            st.session_state.history_ww.insert(
                0,
                {"question": word, "answer": answer},
            )

    if st.session_state.history_ww:
        st.download_button(
            "Export word history",
            data=export_txt(st.session_state.history_ww),
            file_name="word-wizard.txt",
            mime="text/plain",
        )
        if st.button("Clear word history", key="clear_ww"):
            st.session_state.history_ww = []
            st.rerun()

        st.markdown("### Word History")
        for index, item in enumerate(st.session_state.history_ww, start=1):
            st.markdown(f"**Word {index}:** {item['question']}")
            st.markdown(item["answer"])


def run_snap_and_explain() -> None:
    st.title("Snap & Explain")
    st.session_state.setdefault("history_se", [])

    uploaded = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"],
        key="image_se",
    )
    question = st.text_input(
        "What would you like to know about the image?",
        key="question_se",
    )

    if st.button("Explain", key="explain_se"):
        question = question.strip()
        safe, reason = is_safe(question)
        if not safe:
            st.warning(f"Cannot answer: {reason}.")
        elif uploaded is None:
            st.warning("Upload an image first.")
        else:
            with st.spinner("Looking at the image..."):
                answer, error = explain_image(uploaded.getvalue(), question)
            if error:
                st.error(error)
            else:
                st.session_state.history_se.insert(
                    0,
                    {"question": question, "answer": answer},
                )
                st.rerun()

    if st.session_state.history_se:
        st.download_button(
            "Download conversation",
            data=export_txt(st.session_state.history_se),
            file_name="snap-and-explain.txt",
            mime="text/plain",
        )
        if st.button("Clear conversation", key="clear_se"):
            st.session_state.history_se = []
            st.rerun()

        st.markdown("### Conversation")
        for index, item in enumerate(st.session_state.history_se, start=1):
            st.markdown(f"**Question {index}:** {item['question']}")
            st.markdown(item["answer"])


def main() -> None:
    st.set_page_config(
        page_title="My AI Toolbox",
        page_icon=":robot_face:",
        layout="centered",
    )
    st.sidebar.title("My AI Toolbox")
    option = st.sidebar.selectbox(
        "Choose a tool",
        ["Study Buddy", "Math Genie", "Snap & Explain", "Word Wizard"],
        label_visibility="collapsed",
    )

    if option == "Study Buddy":
        run_ai_teaching_assistant()
    elif option == "Math Genie":
        run_math_mastermind()
    elif option == "Snap & Explain":
        run_snap_and_explain()
    else:
        run_word_wizard()


if __name__ == "__main__":
    main()
