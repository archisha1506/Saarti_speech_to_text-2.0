import asyncio
import io
import tempfile
import os
import whisper
from .base import BaseSTT
from ..config import settings

class WhisperSTT(BaseSTT):
    """
    Local STT implementation using OpenAI's whisper model.
    Since Whisper processes chunks synchronously, this module buffers chunked audio
    and processes it in a separate thread when instructed.
    """

    def __init__(self):
        self.callback = None
        self.audio_buffer = bytearray()
        self.is_active = False
        self.model = None

    def set_callback(self, callback):
        self.callback = callback

    async def start(self):
        self.is_active = True
        self.audio_buffer.clear()
        
        # macOS python might fail to download the whisper model due to unverified SSL contexts
        import ssl
        try:
            _create_unverified_https_context = ssl._create_unverified_context
        except AttributeError:
            pass
        else:
            ssl._create_default_https_context = _create_unverified_https_context

        # Load the model in a background thread to not block the event loop
        model_size = settings.WHISPER_MODEL_SIZE
        print(f"Loading local Whisper model ('{model_size}')... This might take a moment.")
        self.model = await asyncio.to_thread(whisper.load_model, model_size)
        print("Whisper STT (Local) initialized.")

    async def stop(self):
        self.is_active = False
        await self.flush() # Process any remaining audio
        print("Whisper STT closed.")

    async def process_audio(self, audio_data: bytes):
        if not self.is_active:
            return
        
        # In a real environment, you'd apply a VAD here. 
        # For this baseline, we're just buffering. 
        self.audio_buffer.extend(audio_data)

    def _transcribe_buffer(self, buffer_bytes):
        """Runs the transcription synchronously."""
        if not self.model:
            return ""

        # Write bytes to a temporary file. Whisper's load_audio uses ffmpeg
        # which can decode various audio wrapper formats. 
        # We assume buffer_bytes is a valid audio format (like WAV) as previous code indicated.
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                tf.write(buffer_bytes)
                temp_path = tf.name

            # Transcribe
            result = self.model.transcribe(temp_path)
            text = result.get("text", "").strip()

            # Cleanup
            if os.path.exists(temp_path):
                os.remove(temp_path)

            return text
        except Exception as e:
            print(f"Local Whisper transcribe error: {e}")
            return ""

    async def flush(self):
        """
        Sends the buffered audio to the local Whisper model and resets buffer.
        """
        if not self.audio_buffer or not self.callback:
            return

        buffer_copy = bytes(self.audio_buffer)
        self.audio_buffer.clear()

        # Run synchronous transcribe in a thread
        text = await asyncio.to_thread(self._transcribe_buffer, buffer_copy)
        
        if text:
            # We always consider it a final transcript for the chunk
            asyncio.create_task(self.callback(text, True))
