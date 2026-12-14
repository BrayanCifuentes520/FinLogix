from api.app import app
from flask import send_from_directory
from pathlib import Path
web = Path(__file__).resolve().parent / 'web'
@app.get('/')
def home():
    return send_from_directory(web, 'index.html')
@app.get('/main.js')
def js():
    return send_from_directory(web, 'main.js')
if __name__ == '__main__':
    app.run(host='127.0.0.1',port=5000)
