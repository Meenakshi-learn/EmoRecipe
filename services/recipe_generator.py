# services/recipe_generator.py
from gtts import gTTS
import os

def get_recipe_for_emotion(emotion, lang_code, recipes_data):
    """
    Selects a recipe based on emotion and generates its details and audio.
    """
    recipe_info = recipes_data.get(emotion, recipes_data["joy"])
    
    # Get the localized data for the selected language
    localized_data = recipe_info["lang_text"].get(lang_code, recipe_info["lang_text"]["en"])
    
    # Use the localized data for the TTS audio
    tts_text = f"{localized_data['dish_name']}. {localized_data['description']}. {localized_data['details_label']}. {', '.join(localized_data['ingredients'])}. {'. '.join(localized_data['steps'])}."
    
    audio_path = f"static/recipe_{emotion}_{lang_code}.mp3"
    try:
        tts = gTTS(text=tts_text, lang=lang_code)
        tts.save(audio_path)
    except Exception as e:
        print(f"Error generating gTTS audio: {e}")
        audio_path = None
    
    return {
        "title": localized_data["dish_name"],  # Localized dish name
        "description": localized_data["description"],  # Localized description
        "details_label": localized_data["details_label"], # Localized "Recipe Details"
        "details": {
            "ingredients": localized_data["ingredients"], # Localized ingredients
            "steps": localized_data["steps"],  # Localized steps
        },
        "calories": localized_data.get("calories", "N/A"), # Corrected line: gets calories from the localized data
        "audio_url": audio_path
    }