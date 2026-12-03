from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def get_text(message):
    """Return only the text from an LLM reply, whether content is a string or a list of blocks."""
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content if isinstance(block, dict))


print(get_text(llm.invoke("Say hello in one short sentence.")))