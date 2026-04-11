from flask import Flask, jsonify, render_template
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)

CORS(app)

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pfe"
        )
        return conn
    except Exception as e:
        print(f"❌ Erreur de connexion MySQL: {e}")
        return None

@app.route("/api/dashboard_stats", methods=["GET"])
def dashboard_stats():
    db = get_db_connection()
    if not db:
        return jsonify({"error": "Database connection failed"}), 500
    
    try:
        cursor = db.cursor(dictionary=True)
        # 1. Hna fin kiy-t7seb total l-haqiqi
        cursor.execute("SELECT COUNT(*) as total FROM etudiants")
        row = cursor.fetchone()
        total = row['total'] if row else 0
        
        # 2. Sift l-data l-frontend
        return jsonify({
            "total_etudiants": total,
            "presents": 0,
            "absents": total,
            "pcs_utilises": 0,
            "acces_refuses": 0
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Dashboard Backend khdam f http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
