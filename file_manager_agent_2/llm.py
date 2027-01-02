from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
# Loads variables from .env into the environment
load_dotenv()

api_key = os.environ.get("api_key")


llm_qwen = ChatOpenAI(
    model="hf.co/unsloth/Qwen3.5-2B-GGUF:UD-Q4_K_XL",
    base_url="http://localhost:12434/engines/llama.cpp/v1",
    api_key="docker",
    extra_body={
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    },
    streaming=False,
    temperature=0.3,
)

llm_gemini= ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",  
    api_key=api_key,
    streaming=True,     # Replaces streaming=False
    timeout=300,
    max_retries = 2
#    thinking_budget = 0,
#    thinking_level = "minimal"
)