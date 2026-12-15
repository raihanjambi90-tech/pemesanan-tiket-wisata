"""[FITUR BARU] AuthService: registrasi customer + login tunggal (admin/customer dibedakan lewat peran akun)."""

import config
from exceptions import AutentikasiError, ValidasiError
from models.akun import Akun, Peran
from models.pelanggan import Pelanggan


class AuthService:
    def __init__(self, akun_repo, pelanggan_repo):
        self.__akun_repo = akun_repo
        self.__pelanggan_repo = pelanggan_repo

    def siapkan_admin_awal(self):
        """Buat akun admin awal kalau belum ada admin sama sekali."""
        if any(a.peran == Peran.ADMIN for a in self.__akun_repo.baca_semua()):
            return
        admin = Akun.buat_baru(self.__akun_repo.buat_id_baru(),
                               config.ADMIN_USERNAME_AWAL, config.ADMIN_PASSWORD_AWAL,
                               Peran.ADMIN)
        self.__akun_repo.tambah(admin)

    def registrasi_customer(self, nama, email, no_telepon, username, password):
        """Buat Pelanggan + Akun customer sekaligus. Semua divalidasi dulu, baru disimpan."""
        username = Akun.normalisasi_username(username)
        Akun.validasi_username(username)
        if self.__akun_repo.cari_by_username(username) is not None:
            raise ValidasiError("Username sudah dipakai, pilih yang lain.")

        pelanggan = Pelanggan(self.__pelanggan_repo.buat_id_baru(), nama, email, no_telepon)
        akun = Akun.buat_baru(self.__akun_repo.buat_id_baru(), username, password,
                              Peran.CUSTOMER, pelanggan.id)

        self.__pelanggan_repo.tambah(pelanggan)
        self.__akun_repo.tambah(akun)
        return akun, pelanggan

    def login(self, username, password):
        """Satu pintu login untuk semua peran. Peran ditentukan oleh akun itu sendiri.

        Username tidak ada atau password salah -> pesan yang sama (tidak membocorkan
        mana yang salah).
        """
        akun = self.__akun_repo.cari_by_username(username)
        if akun is None or not akun.cek_password(password):
            raise AutentikasiError("Username atau password salah.")
        return akun
