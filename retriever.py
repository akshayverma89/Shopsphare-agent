from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from config import CHROMA_DIR, SQL_DB, PDF_PATH, TOP_K, EMBED_MODEL_NAME

# embedding model
def get_vector_db():
    embed_model = HuggingFaceEmbeddings(
        model_name = EMBED_MODEL_NAME,
        encode_kwargs = {"normalize_embeddings":True}
    )
    # only use Existing db, no create new
    return Chroma(
        persist_directory= str(CHROMA_DIR),
        embedding_function=embed_model
    )

def get_retriever():
    return get_vector_db().as_retriever(search_kwargs={"k":4})

# testing
if __name__ == "__main__":
    retriever = get_retriever()
    question = [
        "Fashion items ka return window kitna hai?",
        "COD limit kya hai?",
        "Plus membership ke benefits kya hain?",
    ]
    for q in question:
        print("\nQ: ",q)
        for doc in retriever.invoke(q):
            print(f"[page {doc.metadata.get('page')}] {doc.page_content[:-7]!r}")