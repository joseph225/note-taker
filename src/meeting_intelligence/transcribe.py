from deepgram import DeepgramClient
import os


def transcribe_audio(audio_file: str) -> str:
    try:
        deepgramClient = DeepgramClient(api_key=os.getenv("DEEPGRAM_API_KEY"))

        with open(audio_file, "rb") as f:
            audio = f.read()


        response = deepgramClient.listen.v1.media.transcribe_file(
            request=audio,
            model="nova-3",
            language="hi",
            diarize=True,
            smart_format=True,
            paragraphs=True
        )


        transcript = response.results.channels[0].alternatives[0].paragraphs.transcript

    except Exception as e:
        print(f"Exception: {e}")

    return transcript



