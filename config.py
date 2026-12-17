import os
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# -----------Conversation memory---------
# POSTGRES_URI = st.secrets.get(
#     "DB_URL",
#     os.getenv("POSTGRES_URI")
# )

# ----------- Conversation memory -----------

try:
    POSTGRES_URI = st.secrets.get("DB_URL")
except (FileNotFoundError, KeyError):
    POSTGRES_URI = os.getenv("POSTGRES_URI")


# -----------Paths---------
BASE = Path(__file__).parent
CHROMA_DIR = BASE / "Chroma_db"
SQL_DB = BASE / "shopsphere.db"
PDF_PATH = BASE / "ShopSphere_Knowledge_Base.pdf"

#-----------Vector DB setting--------
EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 3

#----------LLM setting---------
LLM_MODEL_NAME = "gemini-3.5-flash"
LLM_TEMPERATURE = 0.3

if __name__ == "__main__":
    print("SQL DB  :",SQL_DB, "->",SQL_DB.exists())
    print("Chroma DB  :",CHROMA_DIR,"->",CHROMA_DIR.exists())
    print("PDF  :",PDF_PATH,"->",PDF_PATH.exists())
