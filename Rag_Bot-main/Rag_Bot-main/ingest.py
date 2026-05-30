import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader

PDF_PATH = "knowledge_base/"
CHROMA_PATH = "chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def load_and_split_pdf(pdf_folder: str):
    all_chunks = []
    for filename in os.listdir(pdf_folder):
        if filename.endswith(".pdf"):
            filepath = os.path.join(pdf_folder, filename)
            print(f"Loading: {filename}")
            loader = PyPDFLoader(filepath)
            pages = loader.load()
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP,
                separators=["\n\n", "\n", ".", " "]
            )
            chunks = splitter.split_documents(pages)
            all_chunks.extend(chunks)
            print(f"  → {len(chunks)} chunks created from {filename}")
    return all_chunks

def store_embeddings(chunks):
    print("\nGenerating embeddings and storing in ChromaDB...")
    embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=CHROMA_PATH
    )
    print(f"✅ {len(chunks)} chunks stored in ChromaDB at '{CHROMA_PATH}'")
    return vectorstore

def run_ingestion():
    print("=" * 50)
    print("RAG Ingestion Pipeline Starting...")
    print("=" * 50)
    chunks = load_and_split_pdf(PDF_PATH)
    if not chunks:
        print("❌ No PDF files found in knowledge_base/ folder.")
        print("   Please add a PDF file and try again.")
        return
    print(f"\nTotal chunks created: {len(chunks)}")
    store_embeddings(chunks)
    print("\n✅ Ingestion complete! Ready to answer queries.")

if __name__ == "__main__":
    run_ingestion()