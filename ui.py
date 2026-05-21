import streamlit as st
from pypdf import PdfReader
from ollama import chat

st.title("📚 Study Buddy AI")

# ---------------------------
# Initialize chat history
# ---------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_chunks" not in st.session_state:
    st.session_state.pdf_chunks = []


# ---------------------------
# PDF Upload
# ---------------------------

uploaded_file = st.file_uploader(
    "Upload your PDF",
    type="pdf"
)

if uploaded_file:

    reader = PdfReader(uploaded_file)

    pdf_text = ""

    for page in reader.pages:

        text = page.extract_text()

        if text:
            pdf_text += text


    # Split PDF into chunks
    chunks = []

    chunk_size = 300

    for i in range(
        0,
        len(pdf_text),
        chunk_size
    ):
        chunks.append(
            pdf_text[i:i+chunk_size]
        )

    st.session_state.pdf_chunks = chunks

    st.success(
        "PDF uploaded successfully!"
    )


# ---------------------------
# Display old chat
# ---------------------------

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.write(
            message["content"]
        )


# ---------------------------
# User Input
# ---------------------------

user_input = st.chat_input(
    "Ask something..."
)


if user_input:

    # Show user message

    st.session_state.messages.append(
        {
            "role":"user",
            "content":user_input
        }
    )

    with st.chat_message(
        "user"
    ):
        st.write(
            user_input
        )


    # ---------------------------
    # Simple retrieval
    # ---------------------------

    context=""

    if st.session_state.pdf_chunks:

        relevant_chunks = (
            st.session_state.pdf_chunks[:2]
        )

        context = "\n".join(
            relevant_chunks
        )


    # ---------------------------
    # AI response
    # ---------------------------

    response = chat(
        model='phi3:mini',
        messages=[
            {
                "role":"system",
                "content":f"""
                You are a Study Buddy AI.

                Use these notes if useful:

                {context}
                """
            }
        ] + st.session_state.messages
    )

    answer = response[
        'message'
    ]['content']


    # Save AI message

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer
        }
    )


    # Show response

    with st.chat_message(
        "assistant"
    ):
        st.write(answer)


    # ---------------------------
    # Download button
    # ---------------------------

    st.download_button(
        label="📥 Download Answer",
        data=answer,
        file_name="study_notes.txt",
        mime="text/plain"
    )