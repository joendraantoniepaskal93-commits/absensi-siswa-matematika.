from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
import sqlite3, csv, io, os, socket, ipaddress
from datetime import datetime, date

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "absensi.db")

app = Flask(__name__)
app.secret_key = "ganti-secret-key-absensi-matematika"

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS siswa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nisn TEXT NOT NULL UNIQUE,
        nama TEXT NOT NULL,
        kelas TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS absensi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        siswa_id INTEGER NOT NULL,
        tanggal TEXT NOT NULL,
        jam TEXT NOT NULL,
        status TEXT NOT NULL,
        mata_pelajaran TEXT NOT NULL DEFAULT 'Matematika',
        UNIQUE(siswa_id, tanggal, mata_pelajaran),
        FOREIGN KEY(siswa_id) REFERENCES siswa(id)
    );
    """)
    conn.commit()
    conn.close()

def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

@app.context_processor
def inject():
    return {"local_ip": local_ip()}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/siswa")
def siswa():
    conn = db()
    rows = conn.execute("SELECT * FROM siswa ORDER BY kelas, nama").fetchall()
    conn.close()
    return render_template("siswa.html", siswa=rows)

@app.route("/siswa/tambah", methods=["POST"])
def tambah_siswa():
    nisn = request.form["nisn"].strip()
    nama = request.form["nama"].strip()
    kelas = request.form["kelas"].strip()
    if nisn and nama and kelas:
        conn = db()
        try:
            conn.execute("INSERT INTO siswa(nisn,nama,kelas) VALUES(?,?,?)",(nisn,nama,kelas))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        conn.close()
    return redirect(url_for("siswa"))

@app.route("/siswa/hapus/<int:id>", methods=["POST"])
def hapus_siswa(id):
    conn = db()
    conn.execute("DELETE FROM absensi WHERE siswa_id=?", (id,))
    conn.execute("DELETE FROM siswa WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("siswa"))

@app.route("/absensi")
def absensi():
    conn = db()
    siswa_rows = conn.execute("SELECT * FROM siswa ORDER BY kelas,nama").fetchall()
    today = date.today().isoformat()
    hadir = {r["siswa_id"]: r["status"] for r in conn.execute(
        "SELECT siswa_id,status FROM absensi WHERE tanggal=? AND mata_pelajaran='Matematika'", (today,)
    ).fetchall()}
    conn.close()
    return render_template("absensi.html", siswa=siswa_rows, hadir=hadir, today=today)

@app.route("/absensi/catat", methods=["POST"])
def catat_absensi():
    siswa_id = request.form.get("siswa_id")
    status = request.form.get("status","Hadir")
    if not siswa_id:
        return redirect(url_for("absensi"))
    now = datetime.now()
    conn = db()
    conn.execute("""
        INSERT INTO absensi(siswa_id,tanggal,jam,status,mata_pelajaran)
        VALUES(?,?,?,?, 'Matematika')
        ON CONFLICT(siswa_id,tanggal,mata_pelajaran)
        DO UPDATE SET jam=excluded.jam,status=excluded.status
    """,(int(siswa_id), now.date().isoformat(), now.strftime("%H:%M:%S"), status))
    conn.commit()
    conn.close()
    return redirect(url_for("absensi"))

@app.route("/rekap")
def rekap():
    conn = db()
    rows = conn.execute("""
        SELECT a.tanggal,a.jam,a.status,s.nisn,s.nama,s.kelas
        FROM absensi a JOIN siswa s ON s.id=a.siswa_id
        WHERE a.mata_pelajaran='Matematika'
        ORDER BY a.tanggal DESC,a.jam DESC,s.kelas,s.nama
    """).fetchall()
    conn.close()
    return render_template("rekap.html", rows=rows)

@app.route("/export")
def export():
    conn = db()
    rows = conn.execute("""
        SELECT a.tanggal,a.jam,a.status,s.nisn,s.nama,s.kelas,a.mata_pelajaran
        FROM absensi a JOIN siswa s ON s.id=a.siswa_id
        ORDER BY a.tanggal,s.kelas,s.nama
    """).fetchall()
    conn.close()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Tanggal","Jam","Status","NISN","Nama Siswa","Kelas","Mata Pelajaran"])
    for r in rows:
        w.writerow([r[k] for k in ["tanggal","jam","status","nisn","nama","kelas","mata_pelajaran"]])
    data = io.BytesIO(out.getvalue().encode("utf-8-sig"))
    return send_file(data, mimetype="text/csv", as_attachment=True,
                     download_name="rekap_absensi_matematika.csv")

@app.route("/api/siswa")
def api_siswa():
    conn = db()
    rows = [dict(r) for r in conn.execute("SELECT * FROM siswa ORDER BY kelas,nama").fetchall()]
    conn.close()
    return jsonify(rows)

init_db()

if __name__ == "__main__":
    # Local development only. Render uses Gunicorn via render.yaml.
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5001")), debug=False)
