from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

# Connexion Base de Données
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="pfe"
)

# ROUTE FILTRAGE ÉTUDIANTS
@app.route("/etudiants")
def etudiants():
    filiere = request.args.get("filiere")
    annee = request.args.get("annee")

    cursor = db.cursor(dictionary=True)

    sql = """
        SELECT 
            nom,
            prenom,
            cne,
            apogee,
            code_uid,
            photo,
            num_dossier
        FROM etudiants
        WHERE filiere = %s AND annee = %s
    """
    cursor.execute(sql, (filiere, annee))
    data = cursor.fetchall()

    return render_template(
        "etudiants.html",
        etudiants=data,
        filiere=filiere,
        annee=annee
    )


if __name__ == "__main__":
    app.run(debug=True)