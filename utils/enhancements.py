from googletrans import Translator
from textblob import TextBlob

# Translator setup
translator = Translator()

# Custom gestures mapping
custom_gestures = {
    "ONE": "A",
    "TWO": "B",
    "THREE": "C",
    "FOUR": "Hello",
    "FIVE": "👍"
}

def autocorrect_and_predict(word):
    """Auto-correct + basic word predictions using TextBlob."""
    blob = TextBlob(word)
    corrected = str(blob.correct())
    suggestions = [corrected, word.capitalize(), word.lower()]
    return corrected, list(set(suggestions))

def translate_text(text, lang_code="en"):
    """Translate text to a target language (default: English)."""
    if lang_code != "en" and text.strip():
        try:
            translated = translator.translate(text, dest=lang_code)
            return translated.text
        except Exception:
            return text
    return text
