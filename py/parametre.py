from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# function connexion (أفضل من global)
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pfe"
    )

@app.route('/parametre', methods=['GET', 'POST'])
def parametre():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        try:
            # récupération
            nom_app = request.form.get('nom_app', '')
            version = request.form.get('version', '')
            langue = request.form.get('langue', '')

            theme_sombre = 1 if request.form.get('theme_sombre') else 0
            auto_etudiants = 1 if request.form.get('auto_etudiants') else 0
            niveau_acces = request.form.get('niveau_acces', '')

            # sécurisation int
            max_utilisateurs = int(request.form.get('max_utilisateurs') or 0)
            capacite_salles = int(request.form.get('capacite_salles') or 0)

            rfid_actif = 1 if request.form.get('rfid_actif') else 0
            horaires_salles = request.form.get('horaires_salles', '')

            notif_email = 1 if request.form.get('notif_email') else 0
            notif_sms = 1 if request.form.get('notif_sms') else 0
            alertes_presences = 1 if request.form.get('alertes_presences') else 0

            timeout_session = int(request.form.get('timeout_session') or 0)
            politique_mdp = request.form.get('politique_mdp', '')

            # update
            cursor.execute("""
                UPDATE app_settings SET
                    nom_app=%s, version=%s, langue=%s, theme_sombre=%s,
                    auto_etudiants=%s, niveau_acces=%s, max_utilisateurs=%s,
                    capacite_salles=%s, rfid_actif=%s, horaires_salles=%s,
                    notif_email=%s, notif_sms=%s, alertes_presences=%s,
                    timeout_session=%s, politique_mdp=%s
                WHERE id=1
            """, (nom_app, version, langue, theme_sombre, auto_etudiants,
                  niveau_acces, max_utilisateurs, capacite_salles, rfid_actif,
                  horaires_salles, notif_email, notif_sms, alertes_presences,
                  timeout_session, politique_mdp))

            db.commit()

        except Exception as e:
            print("Erreur:", e)

        finally:
            cursor.close()
            db.close()

        return redirect(url_for('parametre'))

    # GET
    cursor.execute("SELECT * FROM app_settings WHERE id=1")
    params = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template('parametre.html', params=params)

if __name__ == '__main__':
    app.run(debug=True)