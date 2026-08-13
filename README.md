# ABSENSI SISWA MAPEL MATEMATIKA — HOSTING GRATIS HTTPS

Versi ini disiapkan untuk hosting Flask di Render Free.
Render menyediakan URL `onrender.com` dan TLS/HTTPS untuk web service.

## File penting
- `app.py` — aplikasi Flask
- `requirements.txt` — Flask + Gunicorn
- `render.yaml` — konfigurasi deployment
- `templates/` dan `static/` — tampilan

## Deployment
1. Buat repository GitHub baru.
2. Upload seluruh isi folder ini ke repository.
3. Buka Render dan pilih New > Web Service.
4. Hubungkan repository GitHub tersebut.
5. Pilih Free.
6. Build Command: `pip install -r requirements.txt`
7. Start Command: `gunicorn app:app`
8. Deploy.
9. Render memberikan URL HTTPS `https://nama-layanan.onrender.com`.

## Penting untuk data
Render Free memiliki filesystem ephemeral. Database SQLite lokal dapat hilang ketika service restart, redeploy, atau spin down. Gunakan versi ini untuk pengujian kamera/website terlebih dahulu. Untuk absensi sekolah yang datanya harus permanen, nanti database dipindahkan ke penyimpanan persisten.

## Kamera
Karena website dibuka melalui HTTPS dari Render, browser modern dapat menggunakan `getUserMedia()` setelah pengguna memberikan izin kamera.
