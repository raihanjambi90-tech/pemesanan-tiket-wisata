"""[RAIHAN] PelangganRepository -> data/pelanggan.json."""

from models.pelanggan import Pelanggan
from repositories.json_repository import JsonRepository


class PelangganRepository(JsonRepository):
    _PREFIX, _LEBAR = "PLG", 3

    def __init__(self):
        super().__init__("pelanggan.json")

    def _ke_objek(self, d):
        return Pelanggan(d["id_pelanggan"], d["nama"], d["email"], d["no_telepon"])

    def _ke_dict(self, objek):
        return objek.to_dict()
