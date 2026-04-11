from flask import Flask, jsonify, send_from_directory
from flask_mysqldb import MySQL
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

# ================= DATABASE CONFIG =================
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'pfe'

mysql = MySQL(app)

# ================= PATH HTML =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(BASE_DIR, '../html')

# ================= ROUTES HTML =================
@app.route("/")
def home():
    return send_from_directory(HTML_DIR, "dashboard.html")

@app.route("/<path:filename>")
def pages(filename):
    return send_from_directory(HTML_DIR, filename)

# ================= API DASHBOARD =================
@app.route("/api/dashboard")
def dashboard_data():
    try:
        cur = mysql.connection.cursor()

        # ---------- ETUDIANTS ----------
        cur.execute("SELECT COUNT(*) FROM etudiants")
        total_students = cur.fetchone()[0] or 0

        cur.execute("SELECT filiere, COUNT(*) FROM etudiants GROUP BY filiere")
        filiere = cur.fetchall()

        cur.execute("SELECT annee, COUNT(*) FROM etudiants GROUP BY annee")
        annee = cur.fetchall()

        cur.execute("SELECT groupe, COUNT(*) FROM etudiants GROUP BY groupe")
        groupe = cur.fetchall()

        # ---------- SALLES ----------
        cur.execute("SELECT statut, COUNT(*) FROM salles GROUP BY statut")
        salles_status = cur.fetchall()

        cur.execute("SELECT IFNULL(SUM(total_pcs),0), IFNULL(SUM(pcs_utilises),0) FROM salles")
        pcs = cur.fetchone()

        # ---------- EMPLOI ----------
        cur.execute("SELECT jour, COUNT(*) FROM emploi GROUP BY jour")
        modules_par_jour = cur.fetchall()

        # ---------- TABLE ETUDIANTS ----------
        cur.execute("SELECT nom, filiere, annee FROM etudiants ORDER BY id DESC LIMIT 5")
        students = cur.fetchall()

        cur.close()

        return jsonify({
            "total_students": total_students,
            "filiere": list(filiere),
            "annee": list(annee),
            "groupe": list(groupe),
            "salles_status": list(salles_status),
            "pcs": list(pcs),
            "modules_par_jour": list(modules_par_jour),
            "students": list(students)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)