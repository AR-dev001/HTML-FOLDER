import html
import io

import streamlit as st

from groq import generate_response


CSS = """
<style>
.history-wrap {
    max-height: 420px;
    overflow-y: auto;
    padding-right: 6px;
}
.qa-card {
    background: #f8f9fb;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    margin-bottom: 12px;
    padding: 14px;
}
.q {
    color: #1f2937;
    font-weight: 700;
    margin-bottom: 8px;
}
.a {
    color: #374151;
    white-space: pre-wrap;
}
</style>
"""


def export_bytes(history):
    text = "".join(
        f"Q{i}: {item['question']}\nA{i}: {item['answer']}\n\n"
        for i, item in enumerate(history, 1)
    )
    return io.BytesIO(text.encode("utf-8"))


def setup_ui():
    st.set_page_config(
        page_title="AI Teaching Assistant",
        page_icon="🤖",
        layout="centered",
    )
    st.title("🤖 AI Teaching Assistant")
    st.write(
        "Ask me anything about various subjects, and I'll provide an "
        "insightful answer."
    )
    st.session_state.setdefault("history", [])


def render_history():
    st.markdown("### Conversation History")

    cards = []
    for i, item in enumerate(st.session_state.history, 1):
        question = html.escape(str(item["question"]))
        answer = html.escape(str(item["answer"]))
        cards.append(
            '<div class="qa-card">'
            f'<div class="q">Q{i}: {question}</div>'
            f'<div class="a">{answer}</div>'
            "</div>"
        )

    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="history-wrap">' + "".join(cards) + "</div>",
        unsafe_allow_html=True,
    )


def main():
    setup_ui()

    col_clear, col_export = st.columns([1, 2])
    with col_clear:
        if st.button("🧹 Clear Conversation"):
            st.session_state.history = []
            st.rerun()

    with col_export:
        if st.session_state.history:
            st.download_button(
                label="📤 Export Chat History",
                data=export_bytes(st.session_state.history),
                file_name="AI_Teaching_Assistant_Conversation.txt",
                mime="text/plain",
            )

    user_input = st.text_input("Enter your question here:")
    if st.button("Ask"):
        question = user_input.strip()
        if question:
            base_prompt = (
                "Answer clearly and completely. "
                "Do not cut sentences.\n\n"
                f"Question: {question}"
            )
            with st.spinner("Generating AI response..."):
                answer = generate_response(base_prompt, temperature=0.3)
            st.session_state.history.insert(
                0,
                {"question": question, "answer": answer},
            )
            st.rerun()
        else:
            st.warning("⚠️ Please enter a question before clicking Ask.")

    render_history()


if __name__ == "__main__":
    main()
