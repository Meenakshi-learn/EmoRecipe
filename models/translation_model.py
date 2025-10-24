# models/translation_model.py
from transformers import pipeline

def get_translation_pipeline():
    """
    Loads and returns a multilingual translation pipeline (to English).
    """
    # Use a multilingual-to-English model to support various languages
    return pipeline("translation", model="Helsinki-NLP/opus-mt-mul-en")