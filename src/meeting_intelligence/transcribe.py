from deepgram import DeepgramClient
import os
from .config import Config, load_config


def transcribe_audio(audio_file: str) -> str:
    config = load_config()
    try:
        deepgramClient = DeepgramClient(api_key=config.deepgram_api_key)

        with open(audio_file, "rb") as f:
            audio = f.read()


        response = deepgramClient.listen.v1.media.transcribe_file(
            request=audio,
            model=config.deepgram_model,
            language=config.language,
            diarize=True,
            smart_format=True,
            paragraphs=True
        )


        transcript = response.results.channels[0].alternatives[0].paragraphs.transcript

    except Exception as e:
        print(f"Exception: {e}")

    return transcript



