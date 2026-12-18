FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Jakarta

RUN apt-get update && apt-get install -y --no-install-recommends \
    inotify-tools \
    jq \
    procps \
    sqlite3 \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Direktori server simulasi
RUN mkdir -p \
    /var/www/html/assets \
    /etc/app \
    /home/sysadmin \
    /var/log/forensik \
    /var/lib/baseline \
    /opt/forensik

# Konten baseline web & konfigurasi server simulasi
RUN cat <<'EOF' > /var/www/html/index.html
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <title>Portal Internal Perusahaan</title>
</head>
<body>
  <h1>Portal Layanan Internal</h1>
  <p>Status sistem: Normal (Produksi)</p>
</body>
</html>
EOF

RUN cat <<'EOF' > /var/www/html/about.html
<!DOCTYPE html>
<html lang="id">
<head><meta charset="UTF-8"><title>Tentang Sistem</title></head>
<body>
  <h2>Informasi Server Aplikasi</h2>
  <p>Versi rilis internal 2.4.1</p>
</body>
</html>
EOF

RUN cat <<'EOF' > /var/www/html/assets/app.js
// Skrip antarmuka portal internal
document.addEventListener("DOMContentLoaded", () => {
  console.log("Portal internal siap.");
});
EOF

RUN cat <<'EOF' > /etc/app/server.conf
# Konfigurasi Layanan Portal Internal
app_name=portal-internal
listen_port=8080
log_level=INFO
maintenance_mode=false
allow_remote_debug=false
EOF

RUN cat <<'EOF' > /etc/app/accounts.conf
# Daftar akun operasional sistem
sysadmin:active:role=operator
websvc:active:role=service
audit:active:role=readonly
EOF

RUN cat <<'EOF' > /home/sysadmin/notes.txt
Catatan Operasional Harian:
- Jadwal backup konfigurasi: setiap Minggu 02:00 WIB.
- Perubahan izin direktori /var/www/html harus melalui tiket perubahan.
EOF

RUN cat <<'EOF' > /home/sysadmin/.bashrc
# Konfigurasi shell standar sysadmin
export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
alias ll='ls -la'
EOF

# Catat baseline hash SHA-256 dan metadata awal sebelum simulasi berjalan
RUN find /var/www/html /etc/app /home/sysadmin -type f | sort | xargs sha256sum > /var/lib/baseline/hashes.sha256 \
    && find /var/www/html /etc/app /home/sysadmin -type f | sort | xargs stat -c '%n|%a|%s|%Y' > /var/lib/baseline/metadata.txt

COPY server_app.py /opt/forensik/server_app.py
COPY entrypoint.sh /opt/forensik/entrypoint.sh
RUN chmod +x /opt/forensik/entrypoint.sh /opt/forensik/server_app.py

EXPOSE 8080

ENTRYPOINT ["/opt/forensik/entrypoint.sh"]
