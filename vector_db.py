from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import re

# pdf import
data = PyPDFLoader("Full_Project/ShopSphere_Knowledge_Base.pdf")
docs = data.load()
docs = docs[:-7]

# remove footer
for d in docs:
    text = re.sub(r"ShopSphere Knowledge Base \(dummy data for learning\)\s*Page \d+", "",
                   d.page_content)

#Splitting
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size = 500,
    chunk_overlap=70
)

# chunking
chunks = text_splitter.split_documents(documents=docs)

# Embedding Model
embed_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings":True}
)

# vector data base
vector_db = Chroma.from_documents(
    documents=chunks,
    embedding=embed_model,
    persist_directory="Chroma_db"
)