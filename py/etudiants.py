from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
# CORS mzyana bach l-HTML iqder i-hder m3a l-Python bla machakil
CORS(app)

# Configuration dossier photo
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- [Jdid: Motaghayir bach neqlo ela l-Scan] ---
current_scan = {"uid": None, "active": False}

# Connexion DB
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pfe"
    )

# --- [Jdid: Route li kiy-steqbel l-UID men l-téléphone] ---
@app.route('/scan_api', methods=['GET', 'POST'])
def scan_api():
    global current_scan
    # kiy-akhod l-uid men l-URL (GET) awla JSON (POST)
    uid = request.args.get('uid') or (request.json.get('uid') if request.is_json else None)
    
    if uid:
        current_scan = {"uid": uid, "active": True}
        print(f"--- [NFC SCAN DETECTED: {uid}] ---")
        return f"OK: {uid}", 200
    return "No UID detected", 400

# --- [Jdid: Route li kiy-jawb l-page HTML wach kayn scan jdid] ---
@app.route('/get_latest_scan')
def get_latest_scan():
    global current_scan
    if current_scan["active"]:
        temp_uid = current_scan["uid"]
        current_scan["active"] = False # rje3ha False bach mat-3awdch nafss l-carte
        
        try:
            db = get_db_connection()
            cursor = db.cursor(dictionary=True)
            # kiy-qleb f column 'code_uid' b dak l-ID li ja men l-téléphone
            cursor.execute("SELECT * FROM etudiants WHERE code_uid = %s", (temp_uid,))
            student = cursor.fetchone()
            
            if student and student["photo"]:
                # beddel l-IP hna ila tbeddel lik f l-PC
                student["photo"] = f"http://192.168.1.107:5000/uploads/{student['photo']}"
            
            cursor.close()
            db.close()
            return jsonify({"new": True, "uid": temp_uid, "student": student})
        except Exception as e:
            return jsonify({"new": True, "uid": temp_uid, "student": None, "error": str(e)})
            
    return jsonify({"new": False})

# --- [Code dyalk l-qedim: Gestion Etudiants] ---
@app.route("/api/students", methods=["GET"])
def get_students():
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM etudiants")
        students = cursor.fetchall()
        
        for s in students:
            if s["photo"]:
                s["photo"] = f"http://192.168.1.107:5000/uploads/{s['photo']}"
        
        cursor.close()
        db.close()
        return jsonify(students)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/add_student", methods=["POST"])
def add_student():
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        
        nom = request.form.get("nom")
        prenom = request.form.get("prenom")
        cne = request.form.get("cne")
        code_uid = request.form.get("code_uid")
        filiere = request.form.get("filiere")
        groupe = request.form.get("groupe")
        num_dossier = request.form.get("num_dossier")
        annee = request.form.get("annee")
        apogee = request.form.get("apogee")

        if not all([nom, prenom, cne, code_uid]):
            return jsonify({"error": "Veuillez remplir les champs obligatoires (Nom, Prénom, CNE, UID)"}), 400

        photo_name = None
        if "photo" in request.files:
            photo = request.files["photo"]
            if photo.filename != "":
                photo_name = secure_filename(photo.filename)
                photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_name))

        sql = """
            INSERT INTO etudiants 
            (nom, prenom, cne, code_uid, filiere, groupe, num_dossier, annee, apogee, photo) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (nom, prenom, cne, code_uid, filiere, groupe, num_dossier, annee, apogee, photo_name))
        db.commit()
        return jsonify({"message": "Étudiant ajouté avec succès"}), 201

    except mysql.connector.Error as err:
        if err.errno == 1062:
            return jsonify({"error": f"Doublon détecté"}), 400
        return jsonify({"error": f"Erreur DB: {str(err)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Erreur Interne: {str(e)}"}), 500
    finally:
        if cursor: cursor.close()
        if db: db.close()

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --- [L-mohim: Run b host 0.0.0.0 bach l-téléphone i-dkhol] ---
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)