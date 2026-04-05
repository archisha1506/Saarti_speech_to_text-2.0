import asyncio
import json
from .base import BaseSTT
from ..config import settings
from deepgram import (
    DeepgramClient,
    DeepgramClientOptions,
    LiveTranscriptionEvents,
    LiveOptions,
)

class DeepgramSTT(BaseSTT):
    def __init__(self):
        self.client_options = DeepgramClientOptions(
            api_key=settings.DEEPGRAM_API_KEY
        )
        self.deepgram = DeepgramClient("", self.client_options)
        self.connection = None
        self.callback = None

    def set_callback(self, callback):
        self.callback = callback

    async def start(self):
        if not settings.DEEPGRAM_API_KEY:
            raise ValueError("DEEPGRAM_API_KEY is not set.")

        self.connection = self.deepgram.listen.asyncwebsocket.v("1")

        async def on_message(self_conn, result, **kwargs):
            if result is None:
                return
            
            sentence = result.channel.alternatives[0].transcript
            if len(sentence) == 0:
                return

            is_final = result.is_final
            if self.callback:
                # The callback should be an async function, we assume an asyncio environment
                asyncio.create_task(self.callback(sentence, is_final))

        async def on_error(self_conn, error, **kwargs):
            print(f"Deepgram Error: {error}")

        self.connection.on(LiveTranscriptionEvents.Transcript, on_message)
        self.connection.on(LiveTranscriptionEvents.Error, on_error)

        options = LiveOptions(
            model="nova-2-general",
            punctuate=True,
            language="en-US",
            encoding="linear16",
            channels=1,
            sample_rate=16000,
            interim_results=True,
            utterance_end_ms="1000",
            vad_events=True,
        )

        success = await self.connection.start(options)
        if not success:
            raise RuntimeError("Failed to connect to Deepgram")
        print("Deepgram STT connection established.")

    async def stop(self):
        if self.connection:
            await self.connection.finish()
            self.connection = None
            print("Deepgram STT connection closed.")

    async def process_audio(self, audio_data: bytes):
        if self.connection:
            await self.connection.send(audio_data)
