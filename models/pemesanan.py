"""[RAIHAN] Model StatusPemesanan, DetailPemesanan, Pemesanan."""

from datetime import date, datetime
from enum import Enum

from exceptions import ValidasiError


class StatusPemesanan(Enum):
    MENUNGGU_PEMBAYARAN = "MENUNGGU_PEMBAYARAN"
    LUNAS = "LUNAS"
    DIBATALKAN = "DIBATALKAN"


class DetailPemesanan:
    """Satu baris pesanan. Harga satuan dicatat saat pesan (AB-11)."""

    def __init__(self, id_tiket, jumlah, harga_satuan):
        self.__id_tiket = id_tiket
        self.__jumlah = jumlah
        self.__harga_satuan = harga_satuan
        self.__subtotal = 0
        self.hitung_subtotal()

    @property
    def id_tiket(self):
        return self.__id_tiket

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def harga_satuan(self):
        return self.__harga_satuan

    @property
    def subtotal(self):
        return self.__subtotal

    def hitung_subtotal(self):
        self.__subtotal = self.__jumlah * self.__harga_satuan
        return self.__subtotal

    def to_dict(self):
        return {
            "id_tiket": self.__id_tiket,
            "jumlah": self.__jumlah,
            "harga_satuan": self.__harga_satuan,
            "subtotal": self.__subtotal,
        }


class Pemesanan:
    def __init__(self, id_pemesanan, id_pelanggan, tanggal_kunjungan,
                 status=StatusPemesanan.MENUNGGU_PEMBAYARAN, daftar_detail=None,
                 waktu_dibuat=None):
        self.__id_pemesanan = id_pemesanan
        self.__id_pelanggan = id_pelanggan
        self.__tanggal_kunjungan = tanggal_kunjungan          # objek date
        self.__status = status
        self.__daftar_detail = daftar_detail or []
        self.__waktu_dibuat = waktu_dibuat or datetime.now().replace(microsecond=0)

    @property
    def id(self):
        return self.__id_pemesanan

    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    @property
    def tanggal_kunjungan(self):
        return self.__tanggal_kunjungan

    @property
    def status(self):
        return self.__status

    @property
    def daftar_detail(self):
        return list(self.__daftar_detail)   # salinan, supaya tidak diubah dari luar

    def tambah_detail(self, detail):
        self.__daftar_detail.append(detail)

    def hitung_total(self):
        return sum(d.subtotal for d in self.__daftar_detail)

    # perubahan status hanya lewat method (AB-06, AB-07)
    def tandai_lunas(self):
        if self.__status != StatusPemesanan.MENUNGGU_PEMBAYARAN:
            raise ValidasiError("Hanya pemesanan MENUNGGU_PEMBAYARAN yang bisa dibayar.")
        self.__status = StatusPemesanan.LUNAS

    def batalkan(self):
        if self.__status != StatusPemesanan.MENUNGGU_PEMBAYARAN:
            raise ValidasiError("Hanya pemesanan MENUNGGU_PEMBAYARAN yang bisa dibatalkan.")
        self.__status = StatusPemesanan.DIBATALKAN

    def to_dict(self):
        return {
            "id_pemesanan": self.__id_pemesanan,
            "id_pelanggan": self.__id_pelanggan,
            "tanggal_kunjungan": self.__tanggal_kunjungan.isoformat(),
            "status": self.__status.value,
            "waktu_dibuat": self.__waktu_dibuat.isoformat(),
            "detail": [d.to_dict() for d in self.__daftar_detail],
            "total": self.hitung_total(),
        }

    @staticmethod
    def from_dict(d):
        detail = [DetailPemesanan(x["id_tiket"], x["jumlah"], x["harga_satuan"])
                  for x in d["detail"]]
        return Pemesanan(
            d["id_pemesanan"], d["id_pelanggan"],
            date.fromisoformat(d["tanggal_kunjungan"]),
            StatusPemesanan(d["status"]), detail,
            datetime.fromisoformat(d["waktu_dibuat"]),
        )
