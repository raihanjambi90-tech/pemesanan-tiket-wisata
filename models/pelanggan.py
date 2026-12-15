"""[RAIHAN] Model Pelanggan (setter dengan validasi, AB-10)."""

import re

from exceptions import ValidasiError


class Pelanggan:
    def __init__(self, id_pelanggan, nama, email, no_telepon):
        self.__id_pelanggan = id_pelanggan
        self.__nama = ""
        self.__email = ""
        self.__no_telepon = ""
        self.set_nama(nama)
        self.set_email(email)
        self.set_no_telepon(no_telepon)

    @property
    def id(self):
        return self.__id_pelanggan

    @property
    def nama(self):
        return self.__nama

    @property
    def email(self):
        return self.__email

    @property
    def no_telepon(self):
        return self.__no_telepon

    # setter dengan validasi (AB-10)
    def set_nama(self, nama):
        if not nama or not nama.strip():
            raise ValidasiError("Nama wajib diisi.")
        self.__nama = nama.strip()

    def set_email(self, email):
        if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email or ""):
            raise ValidasiError("Format email tidak valid.")
        self.__email = email

    def set_no_telepon(self, no):
        if not re.fullmatch(r"\d{10,13}", no or ""):
            raise ValidasiError("Nomor telepon harus 10-13 digit angka.")
        self.__no_telepon = no

    def to_dict(self):
        return {
            "id_pelanggan": self.__id_pelanggan,
            "nama": self.__nama,
            "email": self.__email,
            "no_telepon": self.__no_telepon,
        }
