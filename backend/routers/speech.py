from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

router = APIRouter()


class TranscribeResponse(BaseModel):
    transcript: str
    note: str


class TTSResponse(BaseModel):
    text: str
    note: str


@router.post('/transcribe', response_model=TranscribeResponse)
def transcribe_audio(file: UploadFile = File(...)):
    if not file.content_type.startswith('audio/'):
        raise HTTPException(status_code=400, detail='Only audio files are supported')

    # Placeholder response for offline/stub workflow.
    return TranscribeResponse(
        transcript=f'Audio transcription placeholder for {file.filename}',
        note='Replace this stub with Whisper ASR or OpenAI audio transcription for real audio input.',
    )


@router.post('/tts', response_model=TTSResponse)
def generate_tts(text: str):
    return TTSResponse(
        text=text,
        note='Browser speech synthesis is recommended for local playback in the frontend.',
    )
