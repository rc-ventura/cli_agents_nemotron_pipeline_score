from langchain_openai import ChatOpenAI

from src.agent.config import AgentConfig


def create_chat_model(config: AgentConfig) -> ChatOpenAI:
    """Instantiate the LangChain ChatOpenAI model with configuration defaults."""
    if not config.llm_api_key:
        raise ValueError("NVIDIA_API_KEY not found. Please set it in your .env file.")

    return ChatOpenAI(
        model=config.llm_model_name,
        api_key=config.llm_api_key,
        base_url=config.llm_base_url,
        temperature=config.llm_temperature,
        top_p=config.llm_top_p,
        timeout=60,
        max_retries=2,
    )
