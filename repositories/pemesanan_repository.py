"""[RAIHAN] PemesananRepository -> data/pemesanan.json."""

from models.pemesanan import Pemesanan
from repositories.json_repository import JsonRepository


class PemesananRepository(JsonRepository):
    _PREFIX, _LEBAR = "PSN", 4

    def __init__(self):
        super().__init__("pemesanan.json")

    def _ke_objek(self, d):
        return Pemesanan.from_dict(d)

    def _ke_dict(self, objek):
        return objek.to_dict()
