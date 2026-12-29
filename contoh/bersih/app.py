"""API contoh, versi bersih: celah di contoh/rentan sudah diperbaiki di sini."""
import ipaddress
import socket
import sqlite3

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
    try:
        rows = db.execute("SELECT id, nama FROM barang WHERE nama = ?", (nama,)).fetchall()
    finally:
        db.close()
    return {"hasil": rows}


@app.get("/ping")
def ping():
    # Alamat divalidasi dan tidak ada shell. Hanya loopback, supaya tidak menjadi SSRF.
    try:
        alamat = ipaddress.ip_address(request.args.get("host", ""))
    except ValueError:
        return {"galat": "host harus berupa alamat IP"}, 400
    if not alamat.is_loopback:
        return {"galat": "hanya loopback yang diizinkan"}, 400
    with socket.socket(socket.AF_INET6 if alamat.version == 6 else socket.AF_INET) as s:
        s.settimeout(1)
        terbuka = s.connect_ex((str(alamat), 5000)) == 0
    return {"terbuka": terbuka}


@app.get("/sehat")
def sehat():
    return {"ok": True}
