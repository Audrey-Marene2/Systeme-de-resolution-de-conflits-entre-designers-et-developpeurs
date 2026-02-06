# tester la connexion à la base de données PostgreSQL

import psycopg2

try:
    conn = psycopg2.connect(
        dbname="gestion_conflits",
        user="postgres",
        password="polytech@01",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()
    cur.execute("SELECT version();")
    print("Connexion réussie à :", cur.fetchone())
    cur.close()
    conn.close()
except Exception as e:
    print("Erreur :", e)
