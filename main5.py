import streamlit as st

from groq import generate_response

st.title("AI Teaching Assistant")
st.write("Welcome! You can ask me anything about various subjects, and I'll provide an answer.")

user_input = st.text_input("Enter your question here:")

if st.button("Ask"):
    question = user_input.strip()
    if not question:
        st.warning("Please enter a question.")
    else:
        base_prompt = (
            "Answer clearly in numbered points. "
            "Do not cut sentences. Finish each point fully.\n\n"
            f"Question: {question}"
        )
        response = generate_response(
            base_prompt,
            temperature=0.3,
            max_tokens=1024,
        )
        st.write(f"**Your question:** {question}")
        st.write("**AI's answer:**")
        st.markdown(response)

elif not user_input:
    st.info("Please enter a question to ask.")

