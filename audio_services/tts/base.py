from abc import ABC, abstractmethod
from typing import AsyncGenerator

class BaseTTS(ABC):
    """
    Abstract Base Class for Text-to-Speech streaming logic.
    """

    @abstractmethod
    async def generate_audio_stream(self, text_stream: AsyncGenerator[str, None]) -> AsyncGenerator[bytes, None]:
        """
        Takes an async generator of text chunks (e.g. from an LLM)
        and yields synthesized audio byte chunks in real-time.
        """
        pass
    
    @abstractmethod
    def stop(self):
        """
        Signals the TTS engine to halt processing (useful for barge-in).
        """
        pass
