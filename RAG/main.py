# Indexing

# Load document source

# Create chunks

# Create embeeding of the chunks

# Store the embeeding in the chucks

# Take query from user create vector embeeding and then search for items close to it  the retreive it 

# Add to system prompt and get the answer from llm 



from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from langchain_openai import OpenAIEmbeddings   
from dotenv import load_dotenv

from langchain_qdrant import QdrantVectorStore



load_dotenv()  


pdf_path = Path(__file__).parent / "git-guide.pdf"

loader = PyPDFLoader(file_path=pdf_path)
docs = loader.load()

# print(docs[0]) # docs loaded successfully

# Chucking 

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=256,
    chunk_overlap =30,
)
texts = text_splitter.split_documents(documents = docs)

# print(texts)  # Chucking done 


embeddings = OpenAIEmbeddings(
    model="text-embedding-3-large",
)

vector_db = QdrantVectorStore.from_documents(
    documents=texts,
    url="http://localhost:6333",
    collection_name="Rag-vectors",
    embedding=embeddings,
)



print("Indexing of Documents Done...")