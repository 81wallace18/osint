# LLM Model Configuration
LLM_PROVIDERS = {
    "openai": {
        "models": ["gpt4o", "gpt-4.1"],
        "config_keys": ["OPENAI_API_KEY"]
    },
    "google": {
        "models": ["gemini-2.5-flash"],
        "config_keys": ["GOOGLE_API_KEY"]
    },
    "anthropic": {
        "models": ["claude-3-5-sonnet-latest"],
        "config_keys": ["ANTHROPIC_API_KEY"]
    },
    "ollama": {
        "models": ["llama3.1"],
        "config_keys": [] # Ollama typically runs locally
    }
}

ALL_LLM_MODELS = [
    model for provider_data in LLM_PROVIDERS.values() for model in provider_data["models"]
]
