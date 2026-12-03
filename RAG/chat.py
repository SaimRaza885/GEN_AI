import hashlib
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from main import DEFAULT_COLLECTION, index_pdf

load_dotenv()

st.title("RAG Chatbot")
st.write("Upload a PDF and ask questions about its content.")

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_hash" not in st.session_state:
    st.session_state.current_hash = None
if "current_name" not in st.session_state:
    st.session_state.current_name = None


@st.cache_resource(show_spinner="Indexing PDF...")
def build_vector_store(file_hash: str, pdf_path: str):
    return index_pdf(
        pdf_path=pdf_path,
        collection_name=DEFAULT_COLLECTION,
        force_recreate=True,
    )


with st.sidebar:
    st.header("Document")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])
    if st.session_state.current_name:
        st.caption(f"Active: {st.session_state.current_name}")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


vector_db = None

if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()[:12]
    pdf_path = UPLOAD_DIR / uploaded_file.name

    if file_hash != st.session_state.current_hash:
        pdf_path.write_bytes(file_bytes)
        st.session_state.messages = []
        st.session_state.current_hash = file_hash
        st.session_state.current_name = uploaded_file.name

    vector_db = build_vector_store(file_hash, str(pdf_path))
    st.caption(f"Using **{uploaded_file.name}**")


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if vector_db is None:
    st.info("Upload a PDF to start chatting.")
    st.stop()


user_input = st.chat_input("Ask a question about the PDF: ")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    similar_results = vector_db.similarity_search(query=user_input)

    context = "\n\n\n".join(
        f"Page Content: {result.page_content}\n"
        f"Page Number: {result.metadata.get('page_label', 'N/A')}\n"
        f"File Location: {result.metadata.get('source', 'N/A')}"
        for result in similar_results
    )

    SYSTEM_PROMPT = f"""
    You are a helpfull AI Assistant who asnweres user query based on the available context
    retrieved from a PDF file along with page_contents and page number.

    You should only ans the user based on the following context and navigate the user
    to open the right page number to know more.

    INSTRUCTIONS:
    Answer the QUESTION using only the information provided in the CONTEXT Below.
    Keep your answer grounded in the facts of the CONTEXT.
    If the CONTEXT doesn't contain enough information to fully answer the QUESTION, state: "I don't have enough information to answer this completely" and explain what's missing.
    Match the language of the user's QUESTION in your response.

    Provide a clear, factual answer based solely on the CONTEXT provided.

    Context:
    {context}
"""

    message = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ] + st.session_state.messages

    chat_completion = OpenAI().chat.completions.create(
        model="gpt-4.1",
        messages=message,
    )

    response = chat_completion.choices[0].message.content

    st.session_state.messages.append({"role": "assistant", "content": response})

    with st.chat_message("assistant"):
        st.markdown(response)
