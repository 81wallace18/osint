from typing import Callable, Optional
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.callbacks.base import BaseCallbackHandler
from ..config.llm_config import LLM_PROVIDERS # New import


class BufferedStreamingHandler(BaseCallbackHandler):
    def __init__(self, buffer_limit: int = 60, ui_callback: Optional[Callable[[str], None]] = None):
        self.buffer = ""
        self.buffer_limit = buffer_limit
        self.ui_callback = ui_callback

    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.buffer += token
        if "\n" in token or len(self.buffer) >= self.buffer_limit:
            print(self.buffer, end="", flush=True)
            if self.ui_callback:
                self.ui_callback(self.buffer)
            self.buffer = ""

    def on_llm_end(self, response, **kwargs) -> None:
        if self.buffer:
            print(self.buffer, end="", flush=True)
            if self.ui_callback:
                self.ui_callback(self.buffer)
            self.buffer = ""


# --- Configuration Data ---
# Instantiate common dependencies once
_common_callbacks = [BufferedStreamingHandler(buffer_limit=60)]

# Define common parameters for most LLMs
_common_llm_params = {
    "temperature": 0,
    "callbacks": _common_callbacks,
}

# Map input model choices (lowercased) to their configuration
# Each config includes the class and any model-specific constructor parameters
_llm_config_map = {}
for provider, data in LLM_PROVIDERS.items():
    for model_name in data["models"]:
        llm_class = None
        constructor_params = {}

        if provider == "openai":
            llm_class = ChatOpenAI
            constructor_params = {'model_name': model_name}
        elif provider == "google":
            llm_class = ChatGoogleGenerativeAI
            constructor_params = {'model': model_name}
        elif provider == "anthropic":
            llm_class = ChatAnthropic
            constructor_params = {'model': model_name}
        elif provider == "ollama":
            llm_class = ChatOllama
            constructor_params = {'model': model_name}

        if llm_class:
            _llm_config_map[model_name] = {
                'class': llm_class,
                'constructor_params': constructor_params
            }
