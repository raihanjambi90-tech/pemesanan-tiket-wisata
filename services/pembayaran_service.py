"""[AKBAR] PembayaranService: proses 2 (bayar pemesanan)."""

from exceptions import ValidasiError
from models.pemesanan import StatusPemesanan
from models.pembayaran import Transaksi


class PembayaranService:
    def __init__(self, pemesanan_repo, transaksi_repo):
        self.__pemesanan_repo = pemesanan_repo
        self.__transaksi_repo = transaksi_repo

    def hitung_tagihan(self, id_pemesanan, metode):
        """Mengembalikan (total_tiket, biaya_admin, total_tagihan)."""
        pemesanan = self.__pemesanan_repo.cari_by_id(id_pemesanan)
        if pemesanan.status != StatusPemesanan.MENUNGGU_PEMBAYARAN:
            raise ValidasiError("Pemesanan ini tidak bisa dibayar (status bukan MENUNGGU_PEMBAYARAN).")
        total = pemesanan.hitung_total()
        biaya = metode.hitung_biaya_admin(total)     # polimorfik
        return total, biaya, total + biaya

    def bayar(self, id_pemesanan, metode, jumlah_bayar):
        """Proses bisnis utama 2: bayar pesanan, status jadi LUNAS."""
        total, biaya, tagihan = self.hitung_tagihan(id_pemesanan, metode)
        if jumlah_bayar != tagihan:                                   # AB-09
            raise ValidasiError(
                f"Nominal harus pas sesuai tagihan (tagihan {tagihan}, dibayar {jumlah_bayar})."
            )

        semua = self.__pemesanan_repo.baca_semua()
        for p in semua:
            if p.id == id_pemesanan:
                p.tandai_lunas()
                break

        transaksi = Transaksi(self.__transaksi_repo.buat_id_baru(), id_pemesanan,
                              metode, biaya, tagihan)
        self.__transaksi_repo.tambah(transaksi)
        self.__pemesanan_repo.simpan_semua(semua)
        return transaksi
