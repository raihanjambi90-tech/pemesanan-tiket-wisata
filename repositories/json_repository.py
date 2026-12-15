"""[CHRISTIAN] JsonRepository (abstract): logika baca/tulis JSON ditulis sekali."""

import json
import os
from abc import ABC, abstractmethod

from config import FOLDER_DATA
from exceptions import AplikasiError, DataTidakDitemukanError


class JsonRepository(ABC):
    """Logika baca/tulis JSON ditulis sekali di sini, dipakai 5 repository."""

    _PREFIX = "ID"
    _LEBAR = 3

    def __init__(self, nama_file):
        os.makedirs(FOLDER_DATA, exist_ok=True)
        self._path_file = os.path.join(FOLDER_DATA, nama_file)
        if not os.path.exists(self._path_file):   # file belum ada -> buat list kosong
            self._tulis([])

    def _tulis(self, daftar_dict):
        with open(self._path_file, "w", encoding="utf-8") as f:
            json.dump(daftar_dict, f, indent=2, ensure_ascii=False)

    def baca_semua(self):
        try:
            with open(self._path_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            raise AplikasiError(f"File {self._path_file} rusak / bukan JSON valid.")
        return [self._ke_objek(d) for d in data]

    def simpan_semua(self, daftar_objek):
        self._tulis([self._ke_dict(o) for o in daftar_objek])

    def tambah(self, objek):
        semua = self.baca_semua()
        semua.append(objek)
        self.simpan_semua(semua)

    def cari_by_id(self, id_cari):
        for o in self.baca_semua():
            if o.id == id_cari:
                return o
        raise DataTidakDitemukanError(f"Data dengan ID '{id_cari}' tidak ditemukan.")

    def buat_id_baru(self):
        angka = [int(o.id.split("-")[1]) for o in self.baca_semua()]
        return f"{self._PREFIX}-{max(angka, default=0) + 1:0{self._LEBAR}d}"

    @abstractmethod
    def _ke_objek(self, data):
        pass

    @abstractmethod
    def _ke_dict(self, objek):
        pass
