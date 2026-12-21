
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    
