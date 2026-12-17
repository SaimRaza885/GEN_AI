from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path



pdf_path = Path(__file__).parent / "rag.pdf"

dock_loader = PyPDFLoader(file_path=pdf_path)

chucks = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)

documents = dock_loader.load()
splits = chucks.split_documents(documents)

embeddings = OpenAIEmbeddings(model="text-embedding-3-large")

vector_store = QdrantVectorStore.from_documents(
    documents=splits,
    url="http://vector-db:6333",
    collection_name="adv_rag",
    embedding=embeddings
)





