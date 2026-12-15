"""[CHRISTIAN] LaporanService: proses 4 (laporan penjualan, hanya pesanan LUNAS)."""

from models.pemesanan import StatusPemesanan


class LaporanService:
    def __init__(self, tiket_repo, pemesanan_repo, transaksi_repo):
        self.__tiket_repo = tiket_repo
        self.__pemesanan_repo = pemesanan_repo
        self.__transaksi_repo = transaksi_repo

    def pendapatan_per_destinasi(self):
        """{id_destinasi: {'tiket': jumlah_terjual, 'pendapatan': rupiah}} (hanya LUNAS)."""
        peta_tiket = {t.id: t for t in self.__tiket_repo.baca_semua()}
        hasil = {}
        for p in self.__pemesanan_repo.baca_semua():
            if p.status != StatusPemesanan.LUNAS:
                continue
            for d in p.daftar_detail:
                id_dest = peta_tiket[d.id_tiket].id_destinasi
                rekap = hasil.setdefault(id_dest, {"tiket": 0, "pendapatan": 0})
                rekap["tiket"] += d.jumlah
                rekap["pendapatan"] += d.subtotal
        return hasil

    def tiket_terjual_per_jenis(self):
        """{jenis: {'tiket': jumlah_terjual, 'pendapatan': rupiah}} (hanya LUNAS)."""
        peta_tiket = {t.id: t for t in self.__tiket_repo.baca_semua()}
        hasil = {}
        for p in self.__pemesanan_repo.baca_semua():
            if p.status != StatusPemesanan.LUNAS:
                continue
            for d in p.daftar_detail:
                jenis = peta_tiket[d.id_tiket].JENIS
                rekap = hasil.setdefault(jenis, {"tiket": 0, "pendapatan": 0})
                rekap["tiket"] += d.jumlah
                rekap["pendapatan"] += d.subtotal
        return hasil
