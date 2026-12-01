
# create embedding of user input then search in the db and attach that to system prompt. and get the answer

from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI

user_input = input("Enter your query About Git: ")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-large",
)

vector_db = QdrantVectorStore.from_existing_collection(
    collection_name="Rag-vectors",
    embedding=embeddings,
    url="http://localhost:6333",
)


similar_results = vector_db.similarity_search(
    query=user_input
)


context = "\n\n\n".join([f"Page Content: {result.page_content}\nPage Number: {result.metadata['page_label']}\nFile Location: {result.metadata['source']}" for result in similar_results])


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

chat_completion = OpenAI().chat.completions.create(
    model="gpt-4.1",
    messages=[
        { "role": "system", "content": SYSTEM_PROMPT },
        { "role": "user", "content": user_input },
    ]
)

print(f"🤖: {chat_completion.choices[0].message.content}")
