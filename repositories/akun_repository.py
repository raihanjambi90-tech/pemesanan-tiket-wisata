"""[FITUR BARU] AkunRepository -> data/akun.json."""

from models.akun import Akun
from repositories.json_repository import JsonRepository


class AkunRepository(JsonRepository):
    _PREFIX, _LEBAR = "AKN", 3

    def __init__(self):
        super().__init__("akun.json")

    def _ke_objek(self, d):
        return Akun.from_dict(d)

    def _ke_dict(self, objek):
        return objek.to_dict()

    def cari_by_username(self, username):
        """Kembalikan Akun, atau None kalau tidak ada (username tidak peka huruf besar/kecil)."""
        username = Akun.normalisasi_username(username)
        return next((a for a in self.baca_semua() if a.username == username), None)
