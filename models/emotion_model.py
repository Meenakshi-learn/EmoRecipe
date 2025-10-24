# models/emotion_model.py
from transformers import pipeline

def get_emotion_pipeline():
    """
    Loads and returns an English-only emotion classification pipeline.
    """
    return pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")