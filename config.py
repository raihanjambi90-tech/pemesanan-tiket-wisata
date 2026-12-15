"""Pengaturan global aplikasi."""

import os


# Folder data selalu di sebelah file ini, jadi aman dijalankan dari folder mana pun.
FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Akun admin awal (dibuat otomatis saat program pertama kali dijalankan).
# GANTI password ini kalau program dipakai sungguhan.
ADMIN_USERNAME_AWAL = "admin"
ADMIN_PASSWORD_AWAL = "admin123"

# True = password tidak terlihat saat diketik (pakai getpass).
# Biarkan False kalau dijalankan di Git Bash/mintty, karena getpass bisa macet di sana.
PASSWORD_TERSEMBUNYI = False
