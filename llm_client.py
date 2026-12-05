import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Explicitly load .env from the project root directory
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

def get_groq_llm(temperature: float = 0.2, model: str = "openai/gpt-oss-120b") -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            f"Missing GROQ_API_KEY. Checked for .env at: {env_path} (Exists: {env_path.exists()})"
        )

    return ChatGroq(
        model=model,
        api_key=api_key,
        temperature=temperature,
        max_retries=3,
    )