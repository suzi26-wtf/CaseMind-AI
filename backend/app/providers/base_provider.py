from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any, List, Optional


class BaseAIProvider(ABC):
    """
    Abstract AI Provider Protocol for multi-modal reasoning and investigation synthesis.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        pass

    @abstractmethod
    async def generate_reasoning(
        self,
        prompt: str,
        context_items: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        """
        Executes reasoning and returns structured response containing:
        - content (Markdown)
        - reasoning_steps (List[str])
        - cited_evidence_ids (List[str])
        - confidence_score (float)
        - alternative_hypotheses (List[str])
        - token_count (int)
        - latency_ms (int)
        """
        pass

    @abstractmethod
    async def stream_reasoning(
        self,
        prompt: str,
        context_items: List[Dict[str, Any]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.2,
    ) -> AsyncGenerator[str, None]:
        """
        Streams response chunks over Server-Sent Events (SSE).
        """
        pass
