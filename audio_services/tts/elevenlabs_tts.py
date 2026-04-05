import asyncio
from typing import AsyncGenerator
from elevenlabs.client import AsyncElevenLabs
from .base import BaseTTS
from ..config import settings



class ElevenLabsTTS(BaseTTS):
    def __init__(self, voice_id: str = "21m00Tcm4TlvDq8ikWAM"): # Default voice Rachel
        self.client = AsyncElevenLabs(api_key=settings.ELEVENLABS_API_KEY)
        self.voice_id = voice_id
        self._is_stopped = False

    async def generate_audio_stream(self, text_stream: AsyncGenerator[str, None]) -> AsyncGenerator[bytes, None]:
        self._is_stopped = False
        if not settings.ELEVENLABS_API_KEY:
            raise ValueError("ELEVENLABS_API_KEY is not set.")

        try:
            audio_generator = await self.client.generate(
                text=self._convert_to_sync_iterable(text_stream),
                voice=self.voice_id,
                stream=True,
                output_format="pcm_16000", # suitable for WS streaming standard in web
            )

            async for chunk in audio_generator:
                if self._is_stopped:
                    break
                if chunk:
                    yield chunk
        except Exception as e:
            print(f"ElevenLabs TTS Error: {e}")

    def stop(self):
        self._is_stopped = True

    async def _convert_to_sync_iterable(self, async_gen: AsyncGenerator[str, None]):
        """
        Since ElevenLabs Python SDK `generate` method might expect async iterator for input streaming.
        This helper bridges it.
        """
        async for item in async_gen:
            if self._is_stopped:
                break
            yield item
