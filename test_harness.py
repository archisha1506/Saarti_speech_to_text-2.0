import asyncio
import os
from audio_services.stt.whisper_stt import WhisperSTT
from audio_services.tts.elevenlabs_tts import ElevenLabsTTS
from audio_services.audio_stream import AudioStreamManager

async def mock_llm_stream():
    """Mock an LLM returning text tokens"""
    tokens = ["Hello,", " how", " are", " you", " doing", " today?"]
    for token in tokens:
        await asyncio.sleep(0.1) # Simulate generation latency
        yield token

async def test_callback(transcript: str, is_final: bool):
    if is_final:
        print(f"\n[STT Final Transcript]: {transcript}")
        # In a real app, this triggers LLM -> TTS pipeline
    else:
        print(f"\r[STT Interim Transcript]: {transcript}", end="", flush=True)

async def main():
    print("Initializing components...")
    
    # We pass placeholder API keys if env is not set just to load objects
    os.environ.setdefault("DEEPGRAM_API_KEY", "dummy")
    os.environ.setdefault("ELEVENLABS_API_KEY", "dummy")
    
    stt = WhisperSTT()
    stt.set_callback(test_callback)
    
    tts = ElevenLabsTTS()
    manager = AudioStreamManager(stt_engine=stt, tts_engine=tts)

    print("\n--- Audio Module Test Harness ---")
    print("1. STT instance created:", stt.__class__.__name__)
    print("2. TTS instance created:", tts.__class__.__name__)
    print("3. Manager instance created:", manager.__class__.__name__)
    
    # Simulate an LLM streaming to TTS
    print("\nSimulating TTS generation stream:")
    try:
        if os.environ.get("ELEVENLABS_API_KEY") != "dummy":
            async for chunk in tts.generate_audio_stream(mock_llm_stream()):
                print(f"Yielded TTS audio chunk of size: {len(chunk)} bytes")
        else:
            print("[Warning] valid ELEVENLABS_API_KEY not found. Skipping network audio request.")
    except Exception as e:
        print(f"Handled error (likely due to missing API keys): {e}")

    print("\nSimulating STT usage locally:")
    await stt.start()
    try:
        use_mic = input("Do you want to speak into your microphone for 5 seconds? (y/n) [n]: ").lower().strip() == 'y'
        
        if use_mic:
            import sounddevice as sd
            import io
            import wave

            sample_rate = 16000
            duration = 5
            print(f"\n[🎙️] Recording for {duration} seconds... Please speak now!")
            myrecording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
            sd.wait()
            print("[✅] Recording finished. Transcribing...")

            # Pack it as a WAV file in memory
            wav_io = io.BytesIO()
            with wave.open(wav_io, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(myrecording.tobytes())

            await stt.process_audio(wav_io.getvalue())
            await stt.flush()
            print("Whisper processed the microphone audio successfully!")

        elif os.path.exists("test_audio.wav"):
            print("Found 'test_audio.wav'! Transcribing real audio...")
            with open("test_audio.wav", "rb") as f:
                audio_data = f.read()
            
            await stt.process_audio(audio_data)
            await stt.flush() # Should trigger the callback
            print("Whisper processed the real audio file successfully!")
        else:
            print("No 'test_audio.wav' found. Generating silent dummy audio instead...")
            import wave
            import struct
            # Generate 1 second of silent dummy audio
            sample_rate = 16000
            with wave.open("audio.wav", "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(sample_rate)
                # Create a short 0.1s silence
                for _ in range(int(sample_rate * 0.1)):
                    f.writeframes(struct.pack('<h', 0))

            with open("audio.wav", "rb") as f:
                dummy_data = f.read()
                
            await stt.process_audio(dummy_data)
            await stt.flush() # Should trigger the callback
            print("Whisper processed the raw audio block successfully!")
            
    except Exception as e:
        print(f"Handled STT warning for dummy data: {e}")
    finally:
        await stt.stop()
        if os.path.exists("audio.wav"):
            os.remove("audio.wav")


if __name__ == "__main__":
    asyncio.run(main())
