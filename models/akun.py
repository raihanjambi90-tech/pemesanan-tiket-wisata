"""[FITUR BARU] Model Akun + Peran: dasar login admin dan customer."""

import hashlib
import hmac
import os
import re
from enum import Enum

from exceptions import ValidasiError


class Peran(Enum):
    ADMIN = "admin"
    CUSTOMER = "customer"


class Akun:
    """Password tidak pernah disimpan polos: hanya salt + hash PBKDF2-SHA256."""

    _ITERASI = 200_000

    def __init__(self, id_akun, username, salt, hash_password, peran, id_pelanggan=None):
        if peran == Peran.CUSTOMER and not id_pelanggan:
            raise ValidasiError("Akun customer harus terhubung ke satu pelanggan.")
        self.__id_akun = id_akun
        self.__username = username
        self.__salt = salt
        self.__hash_password = hash_password
        self.__peran = peran
        self.__id_pelanggan = id_pelanggan

    @property
    def id(self):
        return self.__id_akun

    @property
    def username(self):
        return self.__username

    @property
    def peran(self):
        return self.__peran

    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    # ---------- validasi & hash ----------
    @staticmethod
    def normalisasi_username(username):
        return (username or "").strip().lower()

    @staticmethod
    def validasi_username(username):
        if not re.fullmatch(r"[a-z0-9_]{4,20}", username):
            raise ValidasiError("Username 4-20 karakter: huruf, angka, atau underscore.")

    @staticmethod
    def validasi_password(password):
        if not password or len(password) < 6:
            raise ValidasiError("Password minimal 6 karakter.")

    @staticmethod
    def _hash(password, salt_hex):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), Akun._ITERASI
        ).hex()

    @staticmethod
    def buat_baru(id_akun, username, password, peran, id_pelanggan=None):
        """Buat akun dari password polos (di-hash di sini)."""
        username = Akun.normalisasi_username(username)
        Akun.validasi_username(username)
        Akun.validasi_password(password)
        salt = os.urandom(16).hex()
        return Akun(id_akun, username, salt, Akun._hash(password, salt), peran, id_pelanggan)

    def cek_password(self, password):
        hitung = Akun._hash(password or "", self.__salt)
        return hmac.compare_digest(hitung, self.__hash_password)

    # ---------- JSON ----------
    def to_dict(self):
        return {
            "id_akun": self.__id_akun,
            "username": self.__username,
            "salt": self.__salt,
            "hash_password": self.__hash_password,
            "peran": self.__peran.value,
            "id_pelanggan": self.__id_pelanggan,
        }

    @staticmethod
    def from_dict(d):
        return Akun(d["id_akun"], d["username"], d["salt"], d["hash_password"],
                    Peran(d["peran"]), d.get("id_pelanggan"))
