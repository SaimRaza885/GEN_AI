from langchain_community.document_loaders import WebBaseLoader
import streamlit as st
import os

os.environ["USER_AGENT"] = "GEN_AI_CHAI_CODE/1.0"


user_input = st.text_input("Enter a URL to load: ")
loader = WebBaseLoader( web_path = user_input)

docs =[]



content = loader.lazy_load()


for doc in content:
    docs.append(doc)


doc  = docs[0]

