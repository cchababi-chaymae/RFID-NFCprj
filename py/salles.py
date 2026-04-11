from flask import Flask, jsonify, request, send_from_directory
import mysql.connector
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)  # Permet à ton frontend de faire fetch

# Connexion à la base de données
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="pfe"
)

cursor = db.cursor(dictionary=True)

# 📌 API pour récupérer les salles
@app.route("/api/salles")
def get_salles():
    search = request.args.get("search","")
    query = "SELECT * FROM salles WHERE nom LIKE %s"
    cursor.execute(query, (f"%{search}%",))
    salles = cursor.fetchall()
    # Calculer pcs_utilises et en_cours pour le front
    for s in salles:
        s["en_cours"] = s["pcs_utilises"] > 0  # exemple simple
    return jsonify(salles)

# 📌 API pour ajouter une salle
@app.route("/api/salles", methods=["POST"])
def add_salle():
    data = request.json
    nom = data.get("nom")
    total_pcs = data.get("total_pcs",0)
    rfid_status = data.get("rfid_status",True)
    camera_status = data.get("camera_status",True)
    statut = data.get("statut","ACTIVE")
    photo = data.get("photo","default.jpg")

    query = """
        INSERT INTO salles (nom,total_pcs,pcs_utilises,rfid_status,camera_status,statut,photo)
        VALUES (%s,%s,0,%s,%s,%s,%s)
    """
    try:
        cursor.execute(query,(nom,total_pcs,rfid_status,camera_status,statut,photo))
        db.commit()
        return jsonify({"status":"ok","id":cursor.lastrowid})
    except mysql.connector.Error as e:
        return jsonify({"status":"error","error":str(e)}),400

# 📌 API pour récupérer une salle par ID
@app.route("/api/salles/<int:salle_id>")
def get_salle(salle_id):
    cursor.execute("SELECT * FROM salles WHERE id=%s",(salle_id,))
    salle = cursor.fetchone()
    if salle:
        salle["en_cours"] = salle["pcs_utilises"] > 0
        return jsonify(salle)
    return jsonify({"error":"Salle non trouvée"}),404

# 📌 Serveur images
@app.route("/static/images/<path:filename>")
def images(filename):
    return send_from_directory(os.path.join(os.getcwd(),"static/images"), filename)

if __name__ == "__main__":
    app.run(debug=True)
