from langchain_google_genai import ChatGoogleGenerativeAI
from config import LLM_MODEL_NAME, LLM_TEMPERATURE
from dotenv import load_dotenv

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        temperature = 0,
        max_retries=2
    )

if __name__ == "__main__":
    llm = get_llm()
    response = llm.invoke("Ek line mein Hindi mein hello bolo.")
    print(response.content)