"""Tes fitur login + riwayat transaksi. Jalankan dari folder proyek:

    python -m unittest discover -s tests -t .

Data tes ditulis ke folder sementara, data/ asli tidak tersentuh.
"""

import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from exceptions import AutentikasiError, DataTidakDitemukanError, ValidasiError
from models.akun import Peran
from models.destinasi import DestinasiWisata
from models.pembayaran import buat_metode
from models.tiket import TiketReguler
from repositories.akun_repository import AkunRepository
from repositories.destinasi_repository import DestinasiRepository
from repositories.pelanggan_repository import PelangganRepository
from repositories.pemesanan_repository import PemesananRepository
from repositories.tiket_repository import TiketRepository
from repositories.transaksi_repository import TransaksiRepository
from services.auth_service import AuthService
from services.pembayaran_service import PembayaranService
from services.pemesanan_service import PemesananService
from services.riwayat_transaksi_service import RiwayatTransaksiService


class DasarTes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = patch("repositories.json_repository.FOLDER_DATA", self.tmp.name)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

        DestinasiRepository().tambah(DestinasiWisata("DST-001", "Kebun", "Jambi", "08-17"))
        TiketRepository().tambah(TiketReguler("TKT-001", "DST-001", "Reguler", 50000, 100))

        self.akun_repo, self.plg_repo = AkunRepository(), PelangganRepository()
        self.psn_repo, self.trx_repo = PemesananRepository(), TransaksiRepository()
        self.tiket_repo = TiketRepository()
        self.auth = AuthService(self.akun_repo, self.plg_repo)
        self.pemesanan = PemesananService(self.tiket_repo, self.plg_repo, self.psn_repo)
        self.bayar = PembayaranService(self.psn_repo, self.trx_repo)
        self.riwayat = RiwayatTransaksiService(
            self.trx_repo, self.psn_repo, self.plg_repo, self.tiket_repo)

    def daftar(self, username, nama, hp):
        akun, _ = self.auth.registrasi_customer(
            nama, f"{username}@mail.com", hp, username, "rahasia123")
        return akun

    def beli(self, akun, jumlah):
        tgl = (date.today() + timedelta(days=1)).isoformat()
        p = self.pemesanan.buat_pemesanan(akun.id_pelanggan, tgl, [("TKT-001", jumlah)])
        self.bayar.bayar(p.id, buat_metode("tunai"), p.hitung_total())
        return p


class TesLogin(DasarTes):
    def test_admin_awal_dibuat_sekali(self):
        self.auth.siapkan_admin_awal()
        self.auth.siapkan_admin_awal()
        self.assertEqual(len(self.akun_repo.baca_semua()), 1)
        self.assertEqual(self.auth.login("admin", "admin123").peran, Peran.ADMIN)

    def test_password_tidak_disimpan_polos(self):
        self.daftar("budi01", "Budi", "081234567890")
        with open(os.path.join(self.tmp.name, "akun.json"), encoding="utf-8") as f:
            self.assertNotIn("rahasia123", f.read())

    def test_satu_login_peran_ditentukan_akun(self):
        self.auth.siapkan_admin_awal()
        self.daftar("budi01", "Budi", "081234567890")
        admin = self.auth.login("admin", "admin123")
        customer = self.auth.login("budi01", "rahasia123")
        self.assertEqual(admin.peran, Peran.ADMIN)
        self.assertEqual(customer.peran, Peran.CUSTOMER)
        self.assertIsNotNone(customer.id_pelanggan)
        self.assertIsNone(admin.id_pelanggan)

    def test_login_gagal(self):
        self.daftar("budi01", "Budi", "081234567890")
        for u, p in [("budi01", "salah"), ("tidakada", "rahasia123")]:
            with self.assertRaises(AutentikasiError):
                self.auth.login(u, p)

    def test_username_tidak_peka_huruf_besar(self):
        self.daftar("budi01", "Budi", "081234567890")
        self.assertEqual(self.auth.login("BUDI01", "rahasia123").username, "budi01")

    def test_registrasi_validasi_dan_atomik(self):
        self.daftar("budi01", "Budi", "081234567890")
        with self.assertRaises(ValidasiError):         # username dobel
            self.daftar("BUDI01", "Orang Lain", "081234567891")
        with self.assertRaises(ValidasiError):         # telepon salah -> tidak boleh ada akun yatim
            self.auth.registrasi_customer("Sari", "s@mail.com", "123", "sari01", "rahasia123")
        with self.assertRaises(ValidasiError):         # password pendek
            self.auth.registrasi_customer("Sari", "s@mail.com", "081234567892", "sari01", "123")
        self.assertEqual(len(self.akun_repo.baca_semua()), 1)
        self.assertEqual(len(self.plg_repo.baca_semua()), 1)


class TesRiwayat(DasarTes):
    def setUp(self):
        super().setUp()
        self.budi = self.daftar("budi01", "Budi", "081234567890")
        self.sari = self.daftar("sari01", "Sari", "081234567891")
        self.beli(self.budi, 2)
        self.beli(self.sari, 3)
        self.beli(self.budi, 1)

    def test_admin_melihat_semua(self):
        semua = self.riwayat.semua_riwayat()
        self.assertEqual(len(semua), 3)
        self.assertEqual({r.nama_pelanggan for r in semua}, {"Budi", "Sari"})

    def test_customer_hanya_melihat_miliknya(self):
        milik_budi = self.riwayat.riwayat_pelanggan(self.budi.id_pelanggan)
        milik_sari = self.riwayat.riwayat_pelanggan(self.sari.id_pelanggan)
        self.assertEqual(len(milik_budi), 2)
        self.assertEqual(len(milik_sari), 1)
        self.assertTrue(all(r.id_pelanggan == self.budi.id_pelanggan for r in milik_budi))
        self.assertTrue(all(r.id_pelanggan == self.sari.id_pelanggan for r in milik_sari))

    def test_urutan_terbaru_dulu_dan_isi_item(self):
        semua = self.riwayat.semua_riwayat()
        waktu = [r.waktu_bayar for r in semua]
        self.assertEqual(waktu, sorted(waktu, reverse=True))
        r = next(x for x in semua if x.id_pelanggan == self.sari.id_pelanggan)
        self.assertEqual(r.item[0].nama_tiket, "Reguler")
        self.assertEqual(r.item[0].jumlah, 3)
        self.assertEqual(r.total_tagihan, 150000)

    def test_customer_baru_riwayat_kosong(self):
        baru = self.daftar("andi01", "Andi", "081234567893")
        self.assertEqual(self.riwayat.riwayat_pelanggan(baru.id_pelanggan), [])


class TesKepemilikanPemesanan(DasarTes):
    def test_tidak_bisa_akses_pemesanan_orang_lain(self):
        budi = self.daftar("budi01", "Budi", "081234567890")
        sari = self.daftar("sari01", "Sari", "081234567891")
        tgl = (date.today() + timedelta(days=1)).isoformat()
        p = self.pemesanan.buat_pemesanan(budi.id_pelanggan, tgl, [("TKT-001", 1)])
        self.assertEqual(self.pemesanan.pastikan_milik_pelanggan(p.id, budi.id_pelanggan).id, p.id)
        with self.assertRaises(DataTidakDitemukanError):
            self.pemesanan.pastikan_milik_pelanggan(p.id, sari.id_pelanggan)
        with self.assertRaises(DataTidakDitemukanError):
            self.pemesanan.pastikan_milik_pelanggan("PSN-9999", sari.id_pelanggan)


if __name__ == "__main__":
    unittest.main()
