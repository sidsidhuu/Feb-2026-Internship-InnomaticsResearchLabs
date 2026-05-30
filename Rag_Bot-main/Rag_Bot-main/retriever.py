from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

CHROMA_PATH = "chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 4


def get_vectorstore():
    embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embedding_model
    )
    return vectorstore


def retrieve_chunks(query: str):
    vectorstore = get_vectorstore()
    results = vectorstore.similarity_search_with_score(query, k=TOP_K)
    return results


def get_context_and_score(query: str):
    results = retrieve_chunks(query)

    if not results:
        return "", 1.0, []

    context_parts = []
    sources = []

    for doc, score in results:
        context_parts.append(doc.page_content)
        sources.append({
            "source": doc.metadata.get("source", "unknown"),
            "page": doc.metadata.get("page", "?"),
            "score": round(score, 4)
        })

    context = "\n\n---\n\n".join(context_parts)
    best_score = results[0][1]

    return context, best_score, sources