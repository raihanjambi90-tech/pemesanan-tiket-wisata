"""[CHRISTIAN] TiketRepository -> data/tiket.json (field 'jenis' menentukan subclass)."""

from exceptions import AplikasiError
from models.tiket import TiketPremium, TiketReguler, TiketRombongan
from repositories.json_repository import JsonRepository


class TiketRepository(JsonRepository):
    _PREFIX, _LEBAR = "TKT", 3

    def __init__(self):
        super().__init__("tiket.json")

    def _ke_objek(self, d):
        # field "jenis" menentukan subclass yang dibuat
        jenis = d["jenis"]
        dasar = (d["id_tiket"], d["id_destinasi"], d["nama_tiket"], d["harga_dasar"], d["kuota"])
        if jenis == "reguler":
            return TiketReguler(*dasar)
        if jenis == "premium":
            return TiketPremium(*dasar, d["biaya_fasilitas"])
        if jenis == "rombongan":
            return TiketRombongan(*dasar, d.get("min_jumlah", 10), d.get("persen_diskon", 15))
        raise AplikasiError(f"Jenis tiket tidak dikenal: {jenis}")

    def _ke_dict(self, objek):
        return objek.to_dict()

    def cari_by_destinasi(self, id_destinasi):
        return [t for t in self.baca_semua() if t.id_destinasi == id_destinasi]
