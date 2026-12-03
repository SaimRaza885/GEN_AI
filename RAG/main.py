from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

QDRANT_URL = "http://localhost:6333"
DEFAULT_COLLECTION = "Rag-vectors"


def get_embeddings():
    return OpenAIEmbeddings(model="text-embedding-3-large")


def index_pdf(pdf_path, collection_name=DEFAULT_COLLECTION, force_recreate=False):
    loader = PyPDFLoader(file_path=str(pdf_path))
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=256,
        chunk_overlap=30,
    )
    texts = text_splitter.split_documents(documents=docs)

    vector_db = QdrantVectorStore.from_documents(
        documents=texts,
        url=QDRANT_URL,
        collection_name=collection_name,
        embedding=get_embeddings(),
        force_recreate=force_recreate,
    )
    return vector_db


def get_vector_store(collection_name=DEFAULT_COLLECTION):
    return QdrantVectorStore.from_existing_collection(
        collection_name=collection_name,
        embedding=get_embeddings(),
        url=QDRANT_URL,
    )
