"""[RAIHAN] PemesananService: proses 1 (buat pemesanan) dan 3 (batalkan pemesanan)."""

from datetime import date, timedelta

from exceptions import DataTidakDitemukanError, ValidasiError
from models.pelanggan import Pelanggan
from models.pemesanan import DetailPemesanan, Pemesanan


class PemesananService:
    def __init__(self, tiket_repo, pelanggan_repo, pemesanan_repo):
        self.__tiket_repo = tiket_repo
        self.__pelanggan_repo = pelanggan_repo
        self.__pemesanan_repo = pemesanan_repo

    def daftarkan_pelanggan(self, nama, email, no_telepon):
        pelanggan = Pelanggan(self.__pelanggan_repo.buat_id_baru(), nama, email, no_telepon)
        self.__pelanggan_repo.tambah(pelanggan)
        return pelanggan

    def __validasi_tanggal(self, teks):
        try:
            tgl = date.fromisoformat(teks)
        except ValueError:
            raise ValidasiError("Format tanggal harus YYYY-MM-DD.")
        hari_ini = date.today()
        if tgl < hari_ini:
            raise ValidasiError("Tanggal kunjungan tidak boleh lampau.")
        if tgl > hari_ini + timedelta(days=30):
            raise ValidasiError("Tanggal kunjungan maksimal 30 hari dari hari ini.")
        return tgl

    def buat_pemesanan(self, id_pelanggan, tanggal_teks, daftar_item):
        """daftar_item: list of (id_tiket, jumlah). Proses bisnis utama 1."""
        self.__pelanggan_repo.cari_by_id(id_pelanggan)       # pastikan pelanggan ada
        tanggal = self.__validasi_tanggal(tanggal_teks)
        if not daftar_item:
            raise ValidasiError("Pemesanan minimal memuat satu item tiket (AB-11).")

        semua_tiket = self.__tiket_repo.baca_semua()
        peta = {t.id: t for t in semua_tiket}

        pemesanan = Pemesanan(self.__pemesanan_repo.buat_id_baru(), id_pelanggan, tanggal)
        for id_tiket, jumlah in daftar_item:
            if id_tiket not in peta:
                raise DataTidakDitemukanError(f"Tiket '{id_tiket}' tidak ditemukan.")
            tiket = peta[id_tiket]
            tiket.validasi_jumlah(jumlah)       # polimorfik (rombongan beda aturan)
            tiket.kurangi_kuota(jumlah)         # kuota ditahan (AB-05)
            pemesanan.tambah_detail(
                DetailPemesanan(id_tiket, jumlah, tiket.hitung_harga_satuan(jumlah))
            )

        # baru disimpan setelah SEMUA item valid -> tidak ada data setengah jadi
        self.__tiket_repo.simpan_semua(semua_tiket)
        self.__pemesanan_repo.tambah(pemesanan)
        return pemesanan

    def batalkan_pemesanan(self, id_pemesanan):
        """Proses bisnis utama 3: batalkan pesanan, kuota dikembalikan."""
        semua = self.__pemesanan_repo.baca_semua()
        pemesanan = next((p for p in semua if p.id == id_pemesanan), None)
        if pemesanan is None:
            raise DataTidakDitemukanError(f"Pemesanan '{id_pemesanan}' tidak ditemukan.")

        pemesanan.batalkan()    # lempar ValidasiError kalau status bukan MENUNGGU_PEMBAYARAN

        semua_tiket = self.__tiket_repo.baca_semua()
        peta = {t.id: t for t in semua_tiket}
        for detail in pemesanan.daftar_detail:
            if detail.id_tiket in peta:
                peta[detail.id_tiket].tambah_kuota(detail.jumlah)

        # simpan SEMUA pemesanan (simpan_semua menimpa file)
        self.__tiket_repo.simpan_semua(semua_tiket)
        self.__pemesanan_repo.simpan_semua(semua)

    def riwayat_pelanggan(self, id_pelanggan):
        """Kembalikan list Pemesanan milik id_pelanggan."""
        self.__pelanggan_repo.cari_by_id(id_pelanggan)      # pastikan pelanggan ada
        return [p for p in self.__pemesanan_repo.baca_semua()
                if p.id_pelanggan == id_pelanggan]

    def pastikan_milik_pelanggan(self, id_pemesanan, id_pelanggan):
        """Tolak kalau pemesanan bukan milik pelanggan ini.

        Pesan error sengaja sama dengan 'tidak ditemukan', supaya pelanggan
        tidak bisa menebak ID pemesanan milik orang lain.
        """
        for p in self.__pemesanan_repo.baca_semua():
            if p.id == id_pemesanan and p.id_pelanggan == id_pelanggan:
                return p
        raise DataTidakDitemukanError(f"Pemesanan '{id_pemesanan}' tidak ditemukan.")

    def daftar_pemesanan(self):
        return self.__pemesanan_repo.baca_semua()

    def simpan_perubahan(self, daftar_pemesanan):
        """Dipakai PembayaranService agar tidak menyentuh file langsung."""
        self.__pemesanan_repo.simpan_semua(daftar_pemesanan)
