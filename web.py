from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "ON Downloader server is running!"

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "project": "ON Downloader"
    })
    
