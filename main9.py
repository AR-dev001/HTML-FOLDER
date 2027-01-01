import io

import streamlit as st

from groq import generate_response
from main8 import explain_image, is_safe


MATH_SYSTEM = """You are a Math Mastermind.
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


def export_txt(history: list[dict[str, str]]) -> io.BytesIO:
    text = "".join(
        f"Q{i}: {item['question']}\nA{i}: {item['answer']}\n\n"
        for i, item in enumerate(history, start=1)
    )
    bio = io.BytesIO(text.encode("utf-8"))
    bio.seek(0)
    return bio


def run_ai_teaching_assistant() -> None:
    st.title("AI Teaching Assistant")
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
    st.title("Math Mastermind")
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
            ["Basic", "Intermediate", "Advanced"],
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
                f"**Problem {index}** ({item['level']}): "
                f"{item['question']}"
            )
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
        page_title="AI Study Assistant",
        page_icon=":robot_face:",
        layout="centered",
    )
    st.sidebar.title("Choose AI Feature")
    option = st.sidebar.selectbox(
        "Feature",
        ["AI Teaching Assistant", "Math Mastermind", "Snap & Explain"],
        label_visibility="collapsed",
    )

    if option == "AI Teaching Assistant":
        run_ai_teaching_assistant()
    elif option == "Math Mastermind":
        run_math_mastermind()
    else:
        run_snap_and_explain()


if __name__ == "__main__":
    main()
