"""SENGAJA RENTAN. Hanya untuk membuktikan pemindai bekerja. Jangan dijalankan di jaringan terbuka."""
import sqlite3
import subprocess

from flask import Flask, request

from config import DB_PATH

app = Flask(__name__)


def buka_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS barang (id INTEGER PRIMARY KEY, nama TEXT)")
    return db


@app.get("/cari")
def cari():
    nama = request.args.get("nama", "")
    db = buka_db()
    # CELAH 1: SQL injection (CWE-89)
    rows = db.execute("SELECT id, nama FROM barang WHERE nama = '" + nama + "'").fetchall()
    db.close()
    return {"hasil": rows}


@app.get("/ping")
def ping():
    host = request.args.get("host", "")
    # CELAH 2: command injection (CWE-78)
    return subprocess.check_output("getent hosts " + host, shell=True)


@app.get("/sehat")
def sehat():
    return {"ok": True}
