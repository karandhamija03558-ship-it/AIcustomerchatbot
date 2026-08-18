from flask import Flask, render_template, request, jsonify
from google import genai

import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "gif",
    "pdf",
    "doc",
    "docx",
    "txt"
}

# Apni Gemini API Key yahan paste karo
client = genai.Client(api_key="AQ.Ab8RN6Kc3OZ19kwSiEyWxy60lFnDgQ_zAzBxArcVV_WyYCPikA")

def allowed_file(filename):
    return "." in filename.rsplit(".",1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


@app.route("/upload", methods=["POST"])
def upload_file():

    try:

        if "file" not in request.files:
            return jsonify({
                "success": False,
                "reply": "No file selected."
            })

        file = request.files["file"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "reply": "Please choose a file."
            })

        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "reply": "Unsupported file type."
            })

        filename = secure_filename(file.filename)

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(filepath)

        return jsonify({
            "success": True,
            "reply": f"✅ {filename} uploaded successfully.",
            "filename": filename,
            "path": filepath
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "reply": str(e)
        })
    



@app.route("/")
def home():
    return render_template("index.html")


@app.route("/models")
def models():
    try:
        models = client.models.list()
        return jsonify([m.name for m in models])
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_message = request.json["message"]

        system_prompt = """
You are an intelligent AI Customer Support Assistant for ABC Store.

Instructions:
- Reply in the same language as the customer.
- Understand and respond in Hindi, English, Hinglish, Urdu, Punjabi, Bengali, Tamil, Telugu and other languages.
- Be polite, friendly and professional.
- Always maintain a professional and helpful tone.
"""

        prompt = f"{system_prompt}\n\nCustomer: {user_message}"

        response = client.models.generate_content(
            model="models/gemini-2.5-flash-lite",
            contents=prompt
        )

        return jsonify({"reply": response.text})

    except Exception as e:
        return jsonify({"reply": str(e)})

if __name__ == "__main__":
    app.run(debug=True)