"""Fábrica de LLM e embeddings. O provedor vem do .env (LLM_PROVIDER) e os
nomes de modelo do config/config.yaml; o resto do código não sabe qual é."""

import os

from dotenv import load_dotenv

from src.utils.config import CONFIG_PATH, load_config

load_dotenv(CONFIG_PATH.parents[1] / ".env")


class ProviderConfigError(RuntimeError):
    """Provedor/chave ausente ou desconhecido (erro de configuração)."""


def _provider_settings() -> tuple[str, dict, dict]:
    cfg = load_config()
    env_name = cfg["rag"]["llm_provider_env"]
    provider = os.getenv(env_name, "").strip().lower()
    providers = cfg["llm"]["providers"]
    if provider not in providers:
        raise ProviderConfigError(
            f"{env_name}={provider!r} inválido; use um de {sorted(providers)}."
        )
    settings = providers[provider]
    key = os.getenv(settings["api_key_env"], "").strip()
    if not key:
        raise ProviderConfigError(
            f"Defina {settings['api_key_env']} no .env para usar '{provider}'."
        )
    return provider, settings, {"key": key, "llm": cfg["llm"]}


def embedding_fingerprint() -> str:
    """Identifica provedor+modelo de embeddings (invalida o cache do índice)."""
    provider, settings, _ = _provider_settings()
    return f"{provider}:{settings['embedding_model']}"


def get_chat_model():
    """Cria o modelo de chat do provedor ativo."""
    provider, settings, extra = _provider_settings()
    temperature = extra["llm"].get("temperature", 0)
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings["chat_model"],
            google_api_key=extra["key"],
            temperature=temperature,
        )
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings["chat_model"],
            api_key=extra["key"],
            temperature=temperature,
        )
    raise ProviderConfigError(f"Provedor '{provider}' sem implementação em llm.py.")


def get_embeddings():
    """Cria o modelo de embeddings do provedor ativo."""
    provider, settings, extra = _provider_settings()
    if provider == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=settings["embedding_model"],
            google_api_key=extra["key"],
        )
    if provider == "openai":
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            model=settings["embedding_model"],
            api_key=extra["key"],
        )
    raise ProviderConfigError(f"Provedor '{provider}' sem implementação em llm.py.")
