from flask import Flask
import psycopg2
import os
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "db"),
        database=os.getenv("POSTGRES_DB", "testdb"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres")
    )
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Create table if it doesn't exist
    cur.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id SERIAL PRIMARY KEY,
            visited_at TIMESTAMP NOT NULL
        );
    """)
    
    # Insert a new visit
    cur.execute("INSERT INTO visits (visited_at) VALUES (%s)", (datetime.utcnow(),))
    conn.commit()
    
    # Fetch all visits
    cur.execute("SELECT visited_at FROM visits ORDER BY visited_at DESC;")
    visits = cur.fetchall()
    
    cur.close()
    conn.close()
    
    visits_list = "".join([f"<li>{v[0]}</li>" for v in visits])
    return f"""
        <h1>Flask + Postgres</h1>
        <p>All visits:</p>
        <ul>{visits_list}</ul>
    """

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
