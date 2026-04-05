import asyncio

class AudioStreamManager:
    """
    Manages the lifecycle of audio streaming over WebSockets,
    including passing data from STT to LLM to TTS, preventing overlap,
    and handling barge-in (interruption) signals.
    """
    def __init__(self, stt_engine, tts_engine):
        self.stt_engine = stt_engine
        self.tts_engine = tts_engine
        self.barge_in_flag = False

    def trigger_barge_in(self):
        """Immediately interrupt AI output if user speaks over it."""
        self.barge_in_flag = True
        self.tts_engine.stop()

    def reset_barge_in(self):
        self.barge_in_flag = False

    async def run_stt_pipeline(self):
        """Initializes components"""
        await self.stt_engine.start()

    async def stop(self):
        """Shuts down all components"""
        await self.stt_engine.stop()
        self.tts_engine.stop()
