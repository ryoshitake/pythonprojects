import whisper
print("Whisper imported successfully")
try:
    model = whisper.load_model("small")
    print("Model loaded successfully")
except Exception as e:
    print(f"Error loading model: {e}")
