from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# =========================================
# Simulated Database (replace with MySQL later)
# =========================================
students_db = [
    {
        "uid": "04A224B1C2",
        "nom": "CHAIMAE",
        "prenom": "CHABABI",
        "filiere": "Informatique",
        "annee": "3ème",
        "num_dossier": "D12345"
    },
    {
        "uid": "039B22A1D4",
        "nom": "MOHAMED",
        "prenom": "ELKHOU",
        "filiere": "Gestion",
        "annee": "2ème",
        "num_dossier": "D54321"
    }
]

# =========================================
# Endpoint for polling NFC scans (phone or other)
# =========================================
latest_scan = {"new": False, "uid": None, "student": None}

@app.route("/get_latest_scan")
def get_latest_scan():
    global latest_scan
    response = latest_scan
    # Reset after sending to client
    latest_scan = {"new": False, "uid": None, "student": None}
    return jsonify(response)

# =========================================
# Endpoint for manual UID entry (keyboard)
# =========================================
@app.route("/get_student_by_rfid_manual", methods=["POST"])
def get_student_by_rfid_manual():
    data = request.get_json()
    uid = data.get("uid", "").strip()
    
    student = next((s for s in students_db if s["uid"] == uid), None)
    
    if student:
        return jsonify({"success": True, "data": student})
    else:
        return jsonify({"success": False, "uid": uid})

# =========================================
# Simulate scanning a NFC card (for testing)
# Call this function from Python / app to push a new scan
# =========================================
def simulate_scan(uid):
    global latest_scan
    student = next((s for s in students_db if s["uid"] == uid), None)
    latest_scan = {
        "new": True,
        "uid": uid,
        "student": student
    }

if __name__ == "__main__":
    app.run(debug=True)