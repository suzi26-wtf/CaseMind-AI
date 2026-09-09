from typing import Optional
from app.providers.base_provider import BaseAIProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.mock_provider import MockForensicProvider
from app.core.config import settings
from app.core.logging import logger


class AIProviderRegistry:
    """
    Provider Registry Factory for selecting active AI Reasoning Provider.
    Defaults to Google Gemini when API key is provided, or seamlessly falls back
    to high-fidelity local forensic intelligence engine.
    """

    @classmethod
    def get_provider(cls, requested_provider: Optional[str] = None) -> BaseAIProvider:
        # Check if Gemini key is available and requested or default
        if settings.GEMINI_API_KEY and (not requested_provider or requested_provider.lower() == "gemini"):
            try:
                logger.info("Using Google Gemini Provider.")
                return GeminiProvider()
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini Provider: {e}. Falling back to Local Engine.")

        logger.info("Using Local CaseMind Forensic Provider.")
        return MockForensicProvider()
