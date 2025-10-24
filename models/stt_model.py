# models/stt_model.py
from transformers import pipeline

def get_stt_pipeline():
    """
    Loads and returns a multilingual Speech-to-Text pipeline.
    """
    return pipeline("automatic-speech-recognition", model="openai/whisper-small")