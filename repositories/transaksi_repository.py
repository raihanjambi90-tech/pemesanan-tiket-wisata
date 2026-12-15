"""[AKBAR] TransaksiRepository -> data/transaksi.json."""

from datetime import datetime

from models.pembayaran import Transaksi, buat_metode
from repositories.json_repository import JsonRepository


class TransaksiRepository(JsonRepository):
    _PREFIX, _LEBAR = "TRX", 4

    def __init__(self):
        super().__init__("transaksi.json")

    def _ke_objek(self, d):
        return Transaksi(
            d["id_transaksi"], d["id_pemesanan"], buat_metode(d["metode"]),
            d["biaya_admin"], d["total_tagihan"],
            datetime.fromisoformat(d["waktu_bayar"]),
        )

    def _ke_dict(self, objek):
        return objek.to_dict()
