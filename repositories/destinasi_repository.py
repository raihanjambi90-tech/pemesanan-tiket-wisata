"""[CHRISTIAN] DestinasiRepository -> data/destinasi.json."""

from models.destinasi import DestinasiWisata
from repositories.json_repository import JsonRepository


class DestinasiRepository(JsonRepository):
    _PREFIX, _LEBAR = "DST", 3

    def __init__(self):
        super().__init__("destinasi.json")

    def _ke_objek(self, data):
        return DestinasiWisata.from_dict(data)

    def _ke_dict(self, objek):
        return objek.to_dict()
