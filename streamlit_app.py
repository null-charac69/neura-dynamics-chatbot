import streamlit as st

from app.graph import run_query


st.set_page_config(page_title="Neura Dynamics Agent", page_icon="🤖")

st.title("Neura Dynamics – Weather & PDF RAG Agent")
st.write(
    "Ask about **current weather** (e.g., 'What is the weather in Berlin?') or "
    "questions that should be answered from the **PDF document** "
    "(e.g., 'Summarize the key ideas from the PDF.')."
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for role, content in st.session_state.chat_history:
    if role == "user":
        st.chat_message("user").markdown(content)
    else:
        st.chat_message("assistant").markdown(content)

if prompt := st.chat_input("Type your question here..."):
    # Add user message to history
    st.session_state.chat_history.append(("user", prompt))
    st.chat_message("user").markdown(prompt)

    with st.spinner("Thinking..."):
        answer = run_query(prompt, thread_id="streamlit")

    st.session_state.chat_history.append(("assistant", answer))
    st.chat_message("assistant").markdown(answer)


