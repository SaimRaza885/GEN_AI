from langchain_community.document_loaders import WebBaseLoader
import streamlit as st
import os
from openai import OpenAI

os.environ["USER_AGENT"] = "GEN_AI_CHAI_CODE/1.0"

st.header("Link Chatbot")
st.write("Enter a URL to load the content and ask questions about it.")


user_input = st.text_input("Enter a URL to load: ")

if "messages" not in st.session_state:
    st.session_state.messages = []


if user_input is not None and user_input != "":
    loader = WebBaseLoader( web_path = user_input)

    docs =[]





    content = loader.lazy_load()

    for doc in content:
        docs.append(doc)

    doc  = docs[0]


    st.write(len(docs))

    

    with st.sidebar:
        st.header("Link Chat")

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        for messages in  st.session_state.messages:
            with st.chat_message(messages["role"]):
                 st.markdown(messages["content"])
         


    MESSAGES=[  
                  {"role": "system", "content": f"You are a helpful AI assistant that answers questions based on the following context: {doc.page_content}.At first your jobs is to summarze the data given to your share the summary with the user and engagin him like he would like to ask questoin from you and then answer the user query based on the user query."},
            ] + st.session_state.messages

 

    client = OpenAI()
    response = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=MESSAGES
    
        )
    bot_answer = response.choices[0].message.content

    st.session_state.messages.append({"role": "assistant","content":bot_answer})
    with st.chat_message("assistant"):
         st.markdown(bot_answer)

    
    user = st.chat_input("Enter your query: ")

        
    
    if user is not None and user != "":

            st.session_state.messages.append({"role": "user","content":user})

            with st.chat_message("user"):
                st.markdown(user)
            

