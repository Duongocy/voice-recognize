import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import speech_recognition as sr
from pydub import AudioSegment
#pip install flask flask-cors SpeechRecognition pydub

app = Flask(__name__)
CORS(app)

@app.route("/stt", methods=["POST"])
def stt():
    try:
        if "audio" not in request.files:  #kiểm tra xem có file audio trong dữ liệu nhận về hay không
            return jsonify({"error": "No audio file"}), 400 #Nếu không có file audio nào thì trả lời lại client luôn là ko thấy file audio 

        audio_file = request.files["audio"] #trường hợp có file audio thì gán file đó cho biến audio_file 

        # Lưu file gốc (dùng đuôi webm cho đúng)
        tmp_webm = f"temp_{uuid.uuid4()}.webm"      #Tạo ra 1 cái tên file ngẫu nhiên dùng uuid
        audio_file.save(tmp_webm)  #Lưu file audio với tên vừa tạo

        # Convert sang wav
        tmp_wav = f"temp_{uuid.uuid4()}.wav" #đặt 1 tên file với uuid
        sound = AudioSegment.from_file(tmp_webm, format="webm")  #dùng AudioSegment để đọc nội dung file tmp_webm.webm vừa lưu phía trên 
        sound.export(tmp_wav, format="wav")   #convert file vừa đọc sang định dạng wav và lưu với tên tmp_wav
        os.remove(tmp_webm)   #Xóa file tmp_webm.webm trước đó để đỡ rác

        # Nhận diện bằng SpeechRecognition
        recognizer = sr.Recognizer() # Tạo 1 recognizer để xử lý file audio 
        with sr.AudioFile(tmp_wav) as source: #mở file tmp_wav.wav ở 1 tên đại diện là source 
            audio = recognizer.record(source) #lại đọc nội dung file audio và lưu vào biến audio
            text = recognizer.recognize_google(audio, language="en-US") #Gởi toàn bộ nội dung đọc được (audio) lên google và lưu nội dung nhận được vào biến text

        os.remove(tmp_wav) #xóa file tmp_wav cho đỡ rác

        return jsonify({"text": text}) #trả về client nội dung file text nhận từ google dưới dạng json

    except sr.UnknownValueError: #xử lý lỗi
        return jsonify({"error": "Speech not recognized"}), 400 #Nếu google ko hiểu giọng nói gì thì trả về mã 400 và câu speed not recognized
    except Exception as e:
        import traceback
        print("❌ ERROR:", traceback.format_exc())
        return jsonify({"error": str(e)}), 500
    
@app.route("/ping", methods=["GET", "POST"])
def ping():
    return jsonify({"response": "pong"}), 200    

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))  # Render sẽ tự set biến PORT
    app.run(host="0.0.0.0", port=port, debug=True)