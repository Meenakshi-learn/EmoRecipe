# services/audio_processing.py
import tempfile
import os
from models.stt_model import get_stt_pipeline
from models.emotion_model import get_emotion_pipeline
from models.translation_model import get_translation_pipeline

# Initialize models globally to avoid reloading
stt_pipeline = get_stt_pipeline()
emotion_pipeline = get_emotion_pipeline()
# Initialize the translation pipeline only once
translation_pipeline = get_translation_pipeline()

def process_audio_and_get_emotion(audio_file, lang_code):
    """
    Transcribes audio, translates if necessary, and detects emotion.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, 'audio.wav')
        audio_file.save(file_path)
        
        # Step 1: Transcribe the audio to text
        transcription = stt_pipeline(file_path, generate_kwargs={"task": "transcribe", "language": lang_code})
        user_text = transcription['text']

        # Step 2: Translate the text to English if not already in English
        if lang_code != 'en':
            translated_text = translation_pipeline(user_text)
            text_for_emotion = translated_text[0]['translation_text']
        else:
            text_for_emotion = user_text
        
        # Step 3: Detect emotion from the (translated) English text
        emotion_prediction = emotion_pipeline(text_for_emotion)
        detected_emotion = emotion_prediction[0]['label']
        
        return user_text, detected_emotion