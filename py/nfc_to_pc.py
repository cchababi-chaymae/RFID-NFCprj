
import requests
from flask import Flask, request

app = Flask(__name__)

@app.route('/send_to_pc', methods=['POST'])
def bridge():
    uid = request.json.get('uid')
    
    requests.post("http://192.168.1.107:5000/scan", json={"uid": uid})
    return "OK"

app.run(host='0.0.0.0', port=8080)