"""[CHRISTIAN] Model Tiket (abstract) + 3 subclass: Reguler, Premium, Rombongan."""

from abc import ABC, abstractmethod

from exceptions import KuotaTidakCukupError, ValidasiError


class Tiket(ABC):
    """Class abstract: kerangka umum tiket. Subclass wajib punya hitung_harga()."""

    JENIS = ""

    def __init__(self, id_tiket, id_destinasi, nama_tiket, harga_dasar, kuota):
        self.__id_tiket = id_tiket
        self.__id_destinasi = id_destinasi
        self.__nama_tiket = nama_tiket
        self._harga_dasar = harga_dasar      # protected: dipakai subclass
        self.__kuota = kuota                 # private: hanya lewat method

    # --- getter (encapsulation) ---
    @property
    def id(self):
        return self.__id_tiket

    @property
    def id_destinasi(self):
        return self.__id_destinasi

    @property
    def nama_tiket(self):
        return self.__nama_tiket

    @property
    def harga_dasar(self):
        return self._harga_dasar

    @property
    def kuota(self):
        return self.__kuota

    # --- polymorphism: tiap jenis punya rumus sendiri ---
    @abstractmethod
    def hitung_harga(self, jumlah):
        pass

    def hitung_harga_satuan(self, jumlah):
        return self.hitung_harga(jumlah) // jumlah

    # --- aturan jumlah (AB-03), di-override oleh TiketRombongan ---
    def validasi_jumlah(self, jumlah):
        if not (1 <= jumlah <= 10):
            raise ValidasiError(f"Jumlah tiket {self.nama_tiket} harus 1-10.")

    # --- perubahan kuota hanya lewat method yang tervalidasi ---
    def kurangi_kuota(self, jumlah):
        if jumlah > self.__kuota:
            raise KuotaTidakCukupError(
                f"Kuota {self.nama_tiket} tidak cukup (sisa {self.__kuota}, diminta {jumlah})."
            )
        self.__kuota -= jumlah

    def tambah_kuota(self, jumlah):
        if jumlah <= 0:
            raise ValidasiError("Penambahan kuota harus lebih dari 0.")
        self.__kuota += jumlah

    def to_dict(self):
        return {
            "id_tiket": self.__id_tiket,
            "id_destinasi": self.__id_destinasi,
            "jenis": self.JENIS,
            "nama_tiket": self.__nama_tiket,
            "harga_dasar": self._harga_dasar,
            "kuota": self.__kuota,
        }


class TiketReguler(Tiket):
    JENIS = "reguler"

    def hitung_harga(self, jumlah):
        return self._harga_dasar * jumlah


class TiketPremium(Tiket):
    JENIS = "premium"

    def __init__(self, id_tiket, id_destinasi, nama_tiket, harga_dasar, kuota, biaya_fasilitas):
        super().__init__(id_tiket, id_destinasi, nama_tiket, harga_dasar, kuota)
        self.__biaya_fasilitas = biaya_fasilitas

    def hitung_harga(self, jumlah):
        return (self._harga_dasar + self.__biaya_fasilitas) * jumlah

    def to_dict(self):
        data = super().to_dict()
        data["biaya_fasilitas"] = self.__biaya_fasilitas
        return data


class TiketRombongan(Tiket):
    JENIS = "rombongan"

    def __init__(self, id_tiket, id_destinasi, nama_tiket, harga_dasar, kuota,
                 min_jumlah=10, persen_diskon=15):
        super().__init__(id_tiket, id_destinasi, nama_tiket, harga_dasar, kuota)
        self.__min_jumlah = min_jumlah
        self.__persen_diskon = persen_diskon

    def validasi_jumlah(self, jumlah):  # override (polymorphism)
        if not (self.__min_jumlah <= jumlah <= 50):
            raise ValidasiError(f"Jumlah tiket rombongan harus {self.__min_jumlah}-50.")

    def hitung_harga(self, jumlah):
        kotor = self._harga_dasar * jumlah
        return kotor - (kotor * self.__persen_diskon // 100)

    def to_dict(self):
        data = super().to_dict()
        data["min_jumlah"] = self.__min_jumlah
        data["persen_diskon"] = self.__persen_diskon
        return data
