import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import speech_recognition as sr
from pydub import AudioSegment

app = Flask(__name__)
CORS(app)

@app.route("/stt", methods=["POST"])
def stt():
    try:
        if "audio" not in request.files:
            return jsonify({"error": "No audio file"}), 400

        audio_file = request.files["audio"]

        # Lưu file gốc (dùng đuôi webm cho đúng)
        tmp_webm = f"temp_{uuid.uuid4()}.webm"
        audio_file.save(tmp_webm)

        # Convert sang wav
        tmp_wav = f"temp_{uuid.uuid4()}.wav"
        sound = AudioSegment.from_file(tmp_webm, format="webm")
        sound.export(tmp_wav, format="wav")
        os.remove(tmp_webm)

        # Nhận diện bằng SpeechRecognition
        recognizer = sr.Recognizer()
        with sr.AudioFile(tmp_wav) as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio, language="en-US")

        os.remove(tmp_wav)

        return jsonify({"text": text})

    except sr.UnknownValueError:
        return jsonify({"error": "Speech not recognized"}), 400
    except Exception as e:
        import traceback
        print("❌ ERROR:", traceback.format_exc())
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)