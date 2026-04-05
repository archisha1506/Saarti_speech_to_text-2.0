import os
from pydantic_settings import BaseSettings

class AudioSettings(BaseSettings):
    DEEPGRAM_API_KEY: str = os.getenv("DEEPGRAM_API_KEY", "")
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "") # For Whisper fallback
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "base")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = AudioSettings()
