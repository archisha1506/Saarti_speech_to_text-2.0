from abc import ABC, abstractmethod
from typing import Callable, Awaitable

class BaseSTT(ABC):
    """
    Abstract Base Class for Speech-to-Text streaming logic.
    """

    @abstractmethod
    async def start(self):
        """Initializes the connection or resources"""
        pass

    @abstractmethod
    async def stop(self):
        """Cleans up the connection or resources"""
        pass

    @abstractmethod
    async def process_audio(self, audio_data: bytes):
        """Processes incoming audio bytes."""
        pass

    @abstractmethod
    def set_callback(self, callback: Callable[[str, bool], Awaitable[None]]):
        """
        Sets the async callback function to handle transcriptions.
        The callback should take (transcript: str, is_final: bool)
        """
        pass
