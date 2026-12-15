"""[AKBAR] Model MetodePembayaran (abstract) + 3 subclass, factory buat_metode, Transaksi."""

from abc import ABC, abstractmethod
from datetime import datetime

from exceptions import ValidasiError


class MetodePembayaran(ABC):
    def __init__(self, nama_metode):
        self.__nama_metode = nama_metode

    def get_nama(self):
        return self.__nama_metode

    @abstractmethod
    def hitung_biaya_admin(self, total):
        pass


class PembayaranTunai(MetodePembayaran):
    def __init__(self):
        super().__init__("tunai")

    def hitung_biaya_admin(self, total):
        return 0


class PembayaranTransfer(MetodePembayaran):
    def __init__(self):
        super().__init__("transfer")

    def hitung_biaya_admin(self, total):
        return 2500


class PembayaranEWallet(MetodePembayaran):
    def __init__(self):
        super().__init__("ewallet")

    def hitung_biaya_admin(self, total):
        return total // 100     # 1%, dibulatkan ke bawah


def buat_metode(nama):
    """Factory kecil: nama metode -> objek MetodePembayaran."""
    peta = {"tunai": PembayaranTunai, "transfer": PembayaranTransfer, "ewallet": PembayaranEWallet}
    if nama not in peta:
        raise ValidasiError("Metode pembayaran harus: tunai / transfer / ewallet.")
    return peta[nama]()


class Transaksi:
    def __init__(self, id_transaksi, id_pemesanan, metode, biaya_admin,
                 total_tagihan, waktu_bayar=None):
        self.__id_transaksi = id_transaksi
        self.__id_pemesanan = id_pemesanan
        self.__metode = metode                      # objek MetodePembayaran
        self.__biaya_admin = biaya_admin
        self.__total_tagihan = total_tagihan
        self.__waktu_bayar = waktu_bayar or datetime.now().replace(microsecond=0)

    @property
    def id(self):
        return self.__id_transaksi

    @property
    def id_pemesanan(self):
        return self.__id_pemesanan

    @property
    def total_tagihan(self):
        return self.__total_tagihan

    @property
    def nama_metode(self):
        return self.__metode.get_nama()

    @property
    def biaya_admin(self):
        return self.__biaya_admin

    @property
    def waktu_bayar(self):
        return self.__waktu_bayar

    def to_dict(self):
        return {
            "id_transaksi": self.__id_transaksi,
            "id_pemesanan": self.__id_pemesanan,
            "metode": self.__metode.get_nama(),
            "biaya_admin": self.__biaya_admin,
            "total_tagihan": self.__total_tagihan,
            "waktu_bayar": self.__waktu_bayar.isoformat(),
        }
