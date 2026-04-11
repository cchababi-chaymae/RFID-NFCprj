from flask import Flask, jsonify, request
import mysql.connector
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Permet au frontend de faire fetch

# Connexion à la base de données
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="pfe"  # tbedel smiya ila kayna smiya okhra
)
cursor = db.cursor(dictionary=True)

# 📌 API pour récupérer l'emploi du temps filtré par filière et année
@app.route("/api/emploi")
def get_emploi():
    filiere = request.args.get("filiere")
    annee = request.args.get("annee")

    query = "SELECT * FROM emploi WHERE filiere=%s AND annee=%s ORDER BY FIELD(jour,'Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi'), heure_debut"
    cursor.execute(query, (filiere, annee))
    rows = cursor.fetchall()
    data = []

    for row in rows:
        # Convertir heure_debut et heure_fin en string HH:MM
        heure_debut = row["heure_debut"].strftime("%H:%M") if row["heure_debut"] else ""
        heure_fin = row["heure_fin"].strftime("%H:%M") if row["heure_fin"] else ""
        data.append({
            "jour": row["jour"],
            "heure_debut": heure_debut,
            "heure_fin": heure_fin,
            "module": row["module"],
            "prof": row["prof"],
            "salle": row["salle"],
            "type_seance": row["type_seance"]
        })

    return jsonify(data)


# 📌 API pour ajouter une séance (optionnel)
@app.route("/api/emploi", methods=["POST"])
def add_emploi():
    data = request.json
    filiere = data.get("filiere")
    annee = data.get("annee")
    jour = data.get("jour")
    heure_debut = data.get("heure_debut")
    heure_fin = data.get("heure_fin")
    module = data.get("module")
    prof = data.get("prof")
    salle = data.get("salle")
    type_seance = data.get("type_seance")

    query = """
        INSERT INTO emploi (filiere, annee, jour, heure_debut, heure_fin, module, prof, salle, type_seance)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """
    try:
        cursor.execute(query, (filiere, annee, jour, heure_debut, heure_fin, module, prof, salle, type_seance))
        db.commit()
        return jsonify({"status":"ok", "id": cursor.lastrowid})
    except mysql.connector.Error as e:
        return jsonify({"status":"error","error":str(e)}),400


if __name__ == "__main__":
    app.run(debug=True)