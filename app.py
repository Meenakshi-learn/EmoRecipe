import os
import sqlite3
from flask import Flask, request, jsonify, render_template

# Import our modular services
from services.audio_processing import process_audio_and_get_emotion
from services.recipe_generator import get_recipe_for_emotion

# Database setup
DB_NAME = 'recipes.db'
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transcription TEXT NOT NULL,
                emotion TEXT NOT NULL,
                recipe TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                feedback TEXT
            )
        ''')
        conn.commit()

app = Flask(__name__)

# Recipe data store
RECIPES = {
    "joy": {
        "title": "Paneer Tikka Skewers",
        "lang_text": {
            "en": {
                "dish_name": "Paneer Tikka Skewers",
                "description": "A delightful and celebratory grilled appetizer to match your happy mood.",
                "details_label": "Recipe Details",
                "ingredients": ["Paneer cubes", "Yogurt", "Spices", "Bell peppers", "Onions"],
                "steps": ["Marinate paneer and vegetables in yogurt and spices.", "Skewers and grill until golden brown.", "Serve hot with mint chutney."],
                "calories": "350 kcal"
            },
            "hi": {
                "dish_name": "पनीर टिक्का",
                "description": "यह एक स्वादिष्ट और आनंददायक ग्रिल्ड ऐपेटाइजर है, जो आपके खुशमिजाज मन से मेल खाता है।",
                "details_label": "रेसिपी विवरण",
                "ingredients": ["पनीर क्यूब्स", "दही", "मसाले", "शिमला मिर्च", "प्याज"],
                "steps": ["पनीर और सब्जियों को दही और मसालों में मैरीनेट करें।", "सींकों पर लगाकर सुनहरा होने तक ग्रिल करें।", "पुदीने की चटनी के साथ गरमागरम परोसें।"],
                "calories": "350 kcal"
            },
            "kn": {
                "dish_name": "ಪನ್ನೀರ್ ಟಿಕ್ಕಾ",
                "description": "ನಿಮ್ಮ ಸಂತೋಷದ ಮನಸ್ಥಿತಿಗೆ ಹೊಂದಿಕೆಯಾಗುವಂತಹ ರುಚಿಕರವಾದ ಮತ್ತು ಆನಂದದಾಯಕ ಗ್ರಿಲ್ಡ್ ಅಪೆಟೈಸರ್.",
                "details_label": "ಪಾಕವಿಧಾನದ ವಿವರಗಳು",
                "ingredients": ["ಪನ್ನೀರ್ ತುಂಡುಗಳು", "ಮೊಸರು", "ಮಸಾಲೆಗಳು", "ಮೆಣಸು", "ಈರುಳ್ಳಿ"],
                "steps": ["ಪನ್ನೀರ್ ಮತ್ತು ತರಕಾರಿಗಳನ್ನು ಮೊಸರು ಮತ್ತು ಮಸಾಲೆಗಳಲ್ಲಿ ಮ್ಯಾರಿನೇಟ್ ಮಾಡಿ.", "ಶೀಷ್ ಮೇಲೆ ಹಾಕಿ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಗ್ರಿಲ್ ಮಾಡಿ.", "ಪುದೀನ ಚಟ್ನಿಯೊಂದಿಗೆ ಬಿಸಿಯಾಗಿ ಬಡಿಸಿ."],
                "calories": "350 kcal"
            }
        },
    },
    "sadness": {
        "title": "Warm Chocolate Depression Cake",
        "lang_text": {
            "en": {
                "dish_name": "Warm Chocolate Depression Cake",
                "description": "A rich and comforting chocolate cake, perfect for a cozy, reflective moment.",
                "details_label": "Recipe Details",
                "ingredients": ["Flour", "Cocoa powder", "Sugar", "Oil", "Vinegar"],
                "steps": ["Mix dry ingredients.", "Add wet ingredients and stir.", "Bake until a toothpick comes out clean."],
                "calories": "450 kcal"
            },
            "hi": {
                "dish_name": "चॉकलेट केक",
                "description": "एक स्वादिष्ट और सुकून देने वाला चॉकलेट केक, जो एकांत और सुकून के लिए बेहतरीन है।",
                "details_label": "रेसिपी विवरण",
                "ingredients": ["आटा", "कोको पाउडर", "चीनी", "तेल", "सिरका"],
                "steps": ["सूखी सामग्री मिलाएं।", "गीली सामग्री मिलाकर हिलाएं।", "टूथपिक साफ बाहर आने तक बेक करें।"],
                "calories": "450 kcal"
            },
            "kn": {
                "dish_name": "ಚಾಕೊಲೇಟ್ ಕೇಕ್",
                "description": "ಇದು ಒಂದು ಶ್ರೀಮಂತ ಮತ್ತು ಸಮಾಧಾನ ನೀಡುವ ಚಾಕೊಲೇಟ್ ಕೇಕ್, ಪ್ರಶಾಂತ ಕ್ಷಣಕ್ಕೆ ಸೂಕ್ತವಾಗಿದೆ.",
                "details_label": "ಪಾಕವಿಧಾನದ ವಿವರಗಳು",
                "ingredients": ["ಹಿಟ್ಟು", "ಕೋಕೋ ಪೌಡರ್", "ಸಕ್ಕರೆ", "ಎಣ್ಣೆ", "ವಿನೆಗರ್"],
                "steps": ["ಒಣ ಪದಾರ್ಥಗಳನ್ನು ಮಿಶ್ರಣ ಮಾಡಿ.", "ಒದ್ದೆ ಪದಾರ್ಥಗಳನ್ನು ಸೇರಿಸಿ ಮತ್ತು ಕಲೆಸಿ.", "ಟೂತ್‌ಪಿಕ್ ಸ್ವಚ್ಛವಾಗಿ ಬರುವವರೆಗೆ ಬೇಕ್ ಮಾಡಿ."],
                "calories": "450 kcal"
            }
        },
    },
    "anger": {
        "title": "Spicy Aloo Jeera",
        "lang_text": {
            "en": {
                "dish_name": "Spicy Aloo Jeera",
                "description": "A fiery and flavorful potato dish to channel your energetic emotions.",
                "details_label": "Recipe Details",
                "ingredients": ["Potatoes", "Cumin seeds", "Turmeric powder", "Chili powder"],
                "steps": ["Boil and dice potatoes.", "Temper cumin seeds in oil.", "Add spices and potatoes, and sauté."],
                "calories": "300 kcal"
            },
            "hi": {
                "dish_name": "आलू जीरा",
                "description": "यह एक तीखा और स्वादिष्ट आलू की सब्ज़ी है, जो आपकी ऊर्जावान भावनाओं को सही दिशा देगी।",
                "details_label": "रेसिपी विवरण",
                "ingredients": ["आलू", "जीरा", "हल्दी पाउडर", "मिर्च पाउडर"],
                "steps": ["आलू उबालकर टुकड़े करें।", "तेल में जीरे का तड़का लगाएं।", "मसाले और आलू डालकर भूनें।"],
                "calories": "300 kcal"
            },
            "kn": {
                "dish_name": "ಖಾರವಾದ ಆಲೂ ಜೀರಾ",
                "description": "ನಿಮ್ಮ ಕೋಪದ ಭಾವನೆಗಳನ್ನು ನಿಯಂತ್ರಿಸಲು, ಇದು ಖಾರ ಮತ್ತು ರುಚಿಕರವಾದ ಆಲೂಗಡ್ಡೆ ಖಾದ್ಯ.",
                "details_label": "ಪಾಕವಿಧಾನದ ವಿವರಗಳು",
                "ingredients": ["ಆಲೂಗಡ್ಡೆ", "ಜೀರಿಗೆ", "ಅರಿಶಿನ", "ಖಾರದ ಪುಡಿ"],
                "steps": ["ಆಲೂಗಡ್ಡೆಗಳನ್ನು ಕುದಿಸಿ ಮತ್ತು ತುಂಡು ಮಾಡಿ.", "ಎಣ್ಣೆಯಲ್ಲಿ ಜೀರಿಗೆಯನ್ನು ಒಗ್ಗರಣೆ ಮಾಡಿ.", "ಮಸಾಲೆಗಳು ಮತ್ತು ಆಲೂಗಡ್ಡೆಗಳನ್ನು ಸೇರಿಸಿ, ಹುರಿಯಿರಿ."],
                "calories": "300 kcal"
            }
        },
    },
    "surprise": {
        "title": "Traditional Karnataka Obbattu",
        "lang_text": {
            "en": {
                "dish_name": "Traditional Karnataka Obbattu",
                "description": "A traditional sweet flatbread filled with a delightful lentil and jaggery paste, a perfect surprise.",
                "details_label": "Recipe Details",
                "ingredients": ["Wheat flour", "Chana dal", "Jaggery", "Cardamom", "Ghee"],
                "steps": ["Cook chana dal and jaggery to form a paste (hoorana).", "Knead dough with flour and a pinch of salt.", "Stuff the dough with hoorana and roll into flatbreads.", "Cook on a griddle with ghee."],
                "calories": "400 kcal"
            },
            "hi": {
                "dish_name": "ओब्बट्टू",
                "description": "यह एक पारंपरिक मीठी रोटी जिसमें स्वादिष्ट दाल और गुड़ का मिश्रण भरा होता है, एक बेहतरीन आश्चर्य।",
                "details_label": "रेसिपी विवरण",
                "ingredients": ["गेहूं का आटा", "चना दाल", "गुड़", "इलायची", "घी"],
                "steps": ["चना दाल और गुड़ को पकाकर एक पेस्ट (पूरण) बनाएं।", "आटा गूंदें और थोड़ा नमक डालें।", "आटे में पूरण भरकर रोटी बनाएं।", "तवे पर घी के साथ सेकें।"],
                "calories": "400 kcal"
            },
            "kn": {
                "dish_name": "ಬೆಳೆ ಒಬ್ಬಟ್ಟು",
                "description": "ಬೆಲ್ಲ ಮತ್ತು ಬೇಳೆಯಿಂದ ಮಾಡಿದ ರುಚಿಕರವಾದ ಒಬ್ಬಟ್ಟು, ಇದು ಒಂದು ಸಿಹಿ ಆಶ್ಚರ್ಯ.",
                "details_label": "ಪಾಕವಿಧಾನದ ವಿವರಗಳು",
                "ingredients": ["ಗೋಧಿ ಹಿಟ್ಟು", "ಕಡಲೆ ಬೇಳೆ", "ಬೆಲ್ಲ", "ಏಲಕ್ಕಿ", "ತುಪ್ಪ"],
                "steps": ["ಕಡಲೆ ಬೇಳೆ ಮತ್ತು ಬೆಲ್ಲ ಬೇಯಿಸಿ ಹೂರಣ ತಯಾರಿಸಿ.", "ಗೋಧಿ ಹಿಟ್ಟನ್ನು ಕಲಸಿ, ಚಿಟಿಕೆ ಉಪ್ಪು ಸೇರಿಸಿ.", "ಹೂರಣವನ್ನು ಹಿಟ್ಟಿನಲ್ಲಿ ತುಂಬಿಸಿ, ಒಬ್ಬಟ್ಟನ್ನು ಲಟ್ಟಿಸಿ.", "ತುಪ್ಪದೊಂದಿಗೆ ಕಾವಲಿಯಲ್ಲಿ ಬೇಯಿಸಿ."],
                "calories": "400 kcal"
            } 
        },
    }
}

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400
        
        audio_file = request.files['audio']
        lang_code = request.form.get('lang', 'en')
        
        try:
            transcription, detected_emotion = process_audio_and_get_emotion(audio_file, lang_code)
            
            recipe_data = get_recipe_for_emotion(detected_emotion, lang_code, RECIPES)
            
            # After getting recipe_data, save to history
            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO history (transcription, emotion, recipe) VALUES (?, ?, ?)",
                               (transcription, detected_emotion, recipe_data['title']))
                conn.commit()
                history_id = cursor.lastrowid
                
            return jsonify({
                "transcription": transcription,
                "emotion": detected_emotion,
                "recipe": recipe_data,
                "history_id": history_id
            })
        except Exception as e:
            app.logger.error(f"An error occurred: {e}")
            return jsonify({"error": f"An internal error occurred: '{e}'"}), 500
    
    return render_template('index.html')
@app.route('/history', methods=['GET', 'POST'])
def history():
    if request.method == 'POST':
        # Handle user feedback
        data = request.json
        feedback = data.get('feedback')
        history_id = data.get('id')
        if feedback in ['like', 'dislike'] and history_id:
            with sqlite3.connect(DB_NAME) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE history SET feedback = ? WHERE id = ?", (feedback, history_id))
                conn.commit()
                return jsonify({"status": "success"})
        return jsonify({"status": "error"}), 400

    # Handle history dashboard view
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM history ORDER BY timestamp DESC")
        history_records = cursor.fetchall()
        
    return render_template('history.html', records=history_records)

if __name__ == '__main__':
    if not os.path.exists('static'):
        os.makedirs('static')
    init_db()  # Call the database initialization function here
    app.run(debug=True)