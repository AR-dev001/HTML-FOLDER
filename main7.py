import html
import io

import streamlit as st

from groq import generate_response


SYSTEM_PROMPT = """You are a Math Mastermind. For every math problem:
1) Show a step-by-step solution
2) Explain the reasoning
3) Give an alternate method when useful
4) Verify the answer when possible
5) Use proper mathematical notation
6) Break complex problems into clear parts

Format: Problem -> Steps -> **Final Answer** -> Concepts used.
Be precise and educational."""

PAGE_STYLES = """
<style>
.solution-box {
    max-height: 500px;
    overflow-y: auto;
    border: 2px solid #4CAF50;
    padding: 12px;
    background: #f7fbff;
    border-radius: 10px;
}
.question {
    font-weight: 700;
    color: #2E7D32;
    margin-top: 12px;
}
.level {
    display: inline-block;
    background: #FF9800;
    color: #fff;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 12px;
    margin-left: 8px;
}
.answer {
    white-space: pre-wrap;
    color: #1B5E20;
    background: #fff;
    padding: 12px;
    border-left: 4px solid #4CAF50;
    margin: 6px 0 14px;
}
</style>
"""


def math_generate(
    problem: str,
    level: str,
    temperature: float = 0.1,
    max_tokens: int = 1024,
) -> str:
    prompt = f"{SYSTEM_PROMPT}\n\nMath Problem ({level}): {problem}"
    return generate_response(
        prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    )


def export_txt(history: list[dict[str, str]]) -> io.BytesIO:
    lines = [
        f"Q{i}: {item['q']}\nA{i}: {item['a']}"
        for i, item in enumerate(history, start=1)
    ]
    return io.BytesIO("\n\n".join(lines).encode("utf-8"))


def render_history(history: list[dict[str, str]]) -> None:
    parts = ['<div class="solution-box">']
    for index, item in enumerate(history, start=1):
        question = html.escape(item["q"])
        level = html.escape(item["lvl"])
        answer = html.escape(item["a"])
        parts.append(
            f'<div class="question">Q{index}: {question}'
            f'<span class="level">{level}</span></div>'
            f'<div class="answer">{answer}</div>'
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def setup_ui() -> None:
    st.set_page_config(
        page_title="Math Mastermind",
        page_icon="🧮",
        layout="centered",
    )
    st.title("🧮 Math Mastermind")
    st.write("Solve any math problem with a clear, step-by-step explanation.")
    st.markdown(PAGE_STYLES, unsafe_allow_html=True)

    st.session_state.setdefault("history", [])
    st.session_state.setdefault("k", 0)

    with st.expander("📌 Examples"):
        st.markdown(
            '- Algebra: "Solve 2x² + 5x − 3 = 0"\n'
            '- Calculus: "Derivative of sin(x²) + ln(x)"\n'
            '- Geometry: "Area of triangle (0,0), (3,4), (6,0)"\n'
            '- Probability: "P(sum=7 with two dice)"'
        )

    with st.form("math_form", clear_on_submit=True):
        problem = st.text_area(
            "📝 Enter your math problem:",
            height=100,
            placeholder="Example: Solve x² + 5x + 6 = 0",
            key=f"problem_{st.session_state.k}",
        )
        input_column, level_column = st.columns([3, 1])
        solve = input_column.form_submit_button(
            "🧠 Solve",
            use_container_width=True,
        )
        level = level_column.selectbox(
            "Level",
            ["Basic", "Intermediate", "Advanced"],
            index=1,
        )

    if solve:
        problem = problem.strip()
        if not problem:
            st.warning("⚠️ Enter a problem first.")
        else:
            with st.spinner("Solving..."):
                answer = math_generate(problem, level)
            st.session_state.history.insert(
                0,
                {"q": problem, "a": answer, "lvl": level},
            )
            st.session_state.k += 1
            st.rerun()

    clear_column, export_column = st.columns([1, 2])
    if clear_column.button("🗑️ Clear"):
        st.session_state.history = []
        st.rerun()

    if st.session_state.history:
        export_column.download_button(
            "📄 Export",
            export_txt(st.session_state.history),
            "Math_Mastermind_Solutions.txt",
            "text/plain",
        )

    if st.session_state.history:
        st.markdown("### 🧾 Solution History (Latest First)")
        render_history(st.session_state.history)


if __name__ == "__main__":
    setup_ui()
