from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pfe"
    )

@app.route('/')
def home():
    return render_template('emploi_filter.html')

@app.route('/emploi')
def show_emploi():
    filiere_req = request.args.get('filiere')
    annee_req = request.args.get('annee')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = "SELECT * FROM emploi WHERE filiere = %s AND annee = %s ORDER BY jour, heure_debut"
    cursor.execute(query, (filiere_req, annee_req))
    results = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('emploi.html', emplois=results, filiere=filiere_req, annee=annee_req)

if __name__ == '__main__':
    app.run(debug=True)
