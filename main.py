import os
import time
import psycopg2
from fastapi import FastAPI, HTTPException

app = FastAPI()

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "appdb")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secretpassword")

def get_db_connection():
    # DBコンテナの起動直後は接続待ちが発生する場合があるためリトライ
    retries = 5
    while retries > 0:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return conn
        except psycopg2.OperationalError:
            retries -= 1
            time.sleep(1)
    raise HTTPException(status_code=500, detail="Database connection failed")

@app.on_event("startup")
def startup_db():
    # 起動時にサンプルテーブルと初期データを作成
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS learning_logs (
            id SERIAL PRIMARY KEY,
            word VARCHAR(50) NOT NULL,
            status VARCHAR(20) NOT NULL
        );
    """)
    cur.execute("SELECT COUNT(*) FROM learning_logs;")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO learning_logs (word, status) VALUES ('architecture', 'mastered'), ('container', 'learning');")
    conn.commit()
    cur.close()
    conn.close()

@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "FastAPI + Docker"}

@app.get("/api/words")
def get_words():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT word, status FROM learning_logs;")
    rows = cur.fetchall()
    cur.execute("SELECT NOW();")
    db_time = cur.fetchone()[0]
    cur.close()
    conn.close()

    return {
        "database_time": str(db_time),
        "words": [{"word": row[0], "status": row[1]} for row in rows]
    }
