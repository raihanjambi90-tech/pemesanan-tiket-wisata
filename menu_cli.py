"""[BERSAMA] MenuCLI: hanya input/output, tidak berisi logika bisnis."""

from exceptions import AplikasiError, ValidasiError
from models.akun import Peran
from models.destinasi import DestinasiWisata
from models.pembayaran import buat_metode
from models.tiket import TiketPremium, TiketReguler, TiketRombongan
from repositories.akun_repository import AkunRepository
from repositories.destinasi_repository import DestinasiRepository
from repositories.pelanggan_repository import PelangganRepository
from repositories.pemesanan_repository import PemesananRepository
from repositories.tiket_repository import TiketRepository
from repositories.transaksi_repository import TransaksiRepository
from services.auth_service import AuthService
from services.laporan_service import LaporanService
from services.pembayaran_service import PembayaranService
from services.pemesanan_service import PemesananService
from services.riwayat_transaksi_service import RiwayatTransaksiService
from utils import baca_password, rupiah


class MenuCLI:
    def __init__(self):
        self.__destinasi_repo = DestinasiRepository()
        self.__tiket_repo = TiketRepository()
        self.__pelanggan_repo = PelangganRepository()
        self.__pemesanan_repo = PemesananRepository()
        self.__transaksi_repo = TransaksiRepository()
        self.__akun_repo = AkunRepository()
        self.__akun_aktif = None            # akun yang sedang login (None = belum login)

        self.__pemesanan_service = PemesananService(
            self.__tiket_repo, self.__pelanggan_repo, self.__pemesanan_repo)
        self.__pembayaran_service = PembayaranService(
            self.__pemesanan_repo, self.__transaksi_repo)
        self.__laporan_service = LaporanService(
            self.__tiket_repo, self.__pemesanan_repo, self.__transaksi_repo)
        self.__auth_service = AuthService(self.__akun_repo, self.__pelanggan_repo)
        self.__riwayat_service = RiwayatTransaksiService(
            self.__transaksi_repo, self.__pemesanan_repo,
            self.__pelanggan_repo, self.__tiket_repo)

    # ---------- util ----------
    def __aman(self, fungsi):
        """Semua error ditangkap di sini supaya program tidak berhenti mendadak."""
        try:
            fungsi()
        except AplikasiError as e:
            print(f"[GAGAL] {e.get_pesan()}")
        except NotImplementedError as e:
            print(f"[BELUM JADI] {e}")
        except ValueError:
            print("[GAGAL] Input angka tidak valid.")

    # ---------- menu utama ----------
    def jalankan(self):
        while True:
            print("\n=== PEMESANAN TIKET WISATA ===")
            print("1. Login\n2. Daftar Akun Customer\n0. Keluar")
            pilih = input("Pilih: ").strip()
            if pilih == "1":
                self.__aman(self.__login)
            elif pilih == "2":
                self.__aman(self.__registrasi)
            elif pilih == "0":
                print("Sampai jumpa.")
                break
            else:
                print("Pilihan tidak valid.")

    # ---------- login / registrasi ----------
    def __login(self):
        print("\n--- LOGIN ---")
        username = input("Username : ").strip()
        password = baca_password("Password : ")
        self.__akun_aktif = self.__auth_service.login(username, password)
        print(f"Login berhasil. Selamat datang, {self.__akun_aktif.username}.")
        try:
            # Satu login untuk semua: menu ditentukan oleh peran akun.
            if self.__akun_aktif.peran == Peran.ADMIN:
                self.menu_admin()
            else:
                self.menu_pelanggan()
        finally:
            self.__akun_aktif = None        # logout: sesi selalu dibersihkan
            print("Anda sudah logout.")

    def __registrasi(self):
        print("\n--- DAFTAR AKUN CUSTOMER ---")
        nama = input("Nama      : ")
        email = input("Email     : ")
        telp = input("No. HP    : ")
        username = input("Username  : ")
        password = baca_password("Password  : ")
        ulang = baca_password("Ulangi password : ")
        if password != ulang:
            raise ValidasiError("Password dan ulangi password tidak sama.")
        akun, pelanggan = self.__auth_service.registrasi_customer(
            nama, email, telp, username, password)
        print(f"Akun '{akun.username}' dibuat (ID pelanggan {pelanggan.id}). Silakan login.")

    # ---------- menu admin ----------
    def menu_admin(self):
        while True:
            print("\n--- MENU ADMIN ---")
            print("1. Lihat destinasi\n2. Tambah destinasi\n3. Lihat tiket per destinasi")
            print("4. Tambah jenis tiket\n5. Laporan penjualan")
            print("6. Riwayat transaksi semua customer\n0. Logout")
            pilih = input("Pilih: ").strip()
            if pilih == "1":
                self.__aman(self.__lihat_destinasi)
            elif pilih == "2":
                self.__aman(self.__tambah_destinasi)
            elif pilih == "3":
                self.__aman(self.__lihat_tiket)
            elif pilih == "4":
                self.__aman(self.__tambah_tiket)
            elif pilih == "5":
                self.__aman(self.__tampilkan_laporan)
            elif pilih == "6":
                self.__aman(self.__riwayat_transaksi_admin)
            elif pilih == "0":
                return
            else:
                print("Pilihan tidak valid.")

    def __lihat_destinasi(self):
        daftar = self.__destinasi_repo.baca_semua()
        if not daftar:
            print("Belum ada destinasi.")
        for d in daftar:
            print(f"{d.id} | {d.nama} | {d.lokasi} | {d.jam_operasional}")

    def __tambah_destinasi(self):
        nama = input("Nama destinasi : ").strip()
        lokasi = input("Lokasi         : ").strip()
        jam = input("Jam operasional : ").strip()
        if not nama or not lokasi:
            raise ValidasiError("Nama dan lokasi destinasi wajib diisi.")
        dest = DestinasiWisata(self.__destinasi_repo.buat_id_baru(), nama, lokasi, jam)
        self.__destinasi_repo.tambah(dest)
        print(f"Destinasi {dest.id} tersimpan.")

    def __lihat_tiket(self):
        id_dest = input("ID destinasi: ").strip()
        self.__destinasi_repo.cari_by_id(id_dest)
        for t in self.__tiket_repo.cari_by_destinasi(id_dest):
            print(f"{t.id} | {t.nama_tiket} ({t.JENIS}) | dasar {rupiah(t.harga_dasar)} | sisa kuota {t.kuota}")

    def __tambah_tiket(self):
        id_dest = input("ID destinasi: ").strip()
        self.__destinasi_repo.cari_by_id(id_dest)       # pastikan destinasi ada
        jenis = input("Jenis (reguler/premium/rombongan): ").strip().lower()
        if jenis not in ("reguler", "premium", "rombongan"):
            raise ValidasiError("Jenis tiket harus: reguler / premium / rombongan.")
        nama = input("Nama tiket : ").strip()
        if not nama:
            raise ValidasiError("Nama tiket wajib diisi.")
        harga = int(input("Harga dasar : "))
        kuota = int(input("Kuota       : "))
        if harga <= 0 or kuota <= 0:
            raise ValidasiError("Harga dan kuota harus lebih dari 0.")

        id_baru = self.__tiket_repo.buat_id_baru()
        if jenis == "reguler":
            tiket = TiketReguler(id_baru, id_dest, nama, harga, kuota)
        elif jenis == "premium":
            biaya = int(input("Biaya fasilitas : "))
            if biaya < 0:
                raise ValidasiError("Biaya fasilitas tidak boleh negatif.")
            tiket = TiketPremium(id_baru, id_dest, nama, harga, kuota, biaya)
        else:
            tiket = TiketRombongan(id_baru, id_dest, nama, harga, kuota)
        self.__tiket_repo.tambah(tiket)
        print(f"Tiket {tiket.id} tersimpan.")

    def __tampilkan_laporan(self):
        print("\nPendapatan per destinasi (pesanan LUNAS):")
        hasil = self.__laporan_service.pendapatan_per_destinasi()
        if not hasil:
            print("Belum ada penjualan.")
        for id_dest, r in hasil.items():
            nama = self.__destinasi_repo.cari_by_id(id_dest).nama
            print(f"{id_dest} {nama}: {r['tiket']} tiket, {rupiah(r['pendapatan'])}")

        print("\nPenjualan per jenis tiket (pesanan LUNAS):")
        per_jenis = self.__laporan_service.tiket_terjual_per_jenis()
        if not per_jenis:
            print("Belum ada penjualan.")
        for jenis, r in per_jenis.items():
            print(f"{jenis}: {r['tiket']} tiket, {rupiah(r['pendapatan'])}")

    def __riwayat_transaksi_admin(self):
        daftar = self.__riwayat_service.semua_riwayat()
        print(f"\n=== RIWAYAT TRANSAKSI SEMUA CUSTOMER ({len(daftar)} transaksi) ===")
        self.__cetak_riwayat_transaksi(daftar, tampilkan_pelanggan=True)

    def __cetak_riwayat_transaksi(self, daftar, tampilkan_pelanggan):
        if not daftar:
            print("Belum ada transaksi.")
            return
        for r in daftar:
            print(f"\n{r.id_transaksi} | {r.waktu_bayar} | {r.metode} | {rupiah(r.total_tagihan)}")
            if tampilkan_pelanggan:
                print(f"  Pelanggan : {r.id_pelanggan} - {r.nama_pelanggan}")
            print(f"  Pemesanan : {r.id_pemesanan} | kunjungan {r.tanggal_kunjungan} | {r.status}")
            for it in r.item:
                print(f"    - {it.nama_tiket} x{it.jumlah} = {rupiah(it.subtotal)}")
            print(f"  Tiket {rupiah(r.total_tiket)} + admin {rupiah(r.biaya_admin)}")
        total = sum(r.total_tagihan for r in daftar)
        print(f"\nTotal {len(daftar)} transaksi: {rupiah(total)}")

    # ---------- menu pelanggan ----------
    def menu_pelanggan(self):
        while True:
            print("\n--- MENU CUSTOMER ---")
            print("1. Pesan tiket\n2. Bayar pesanan\n3. Batalkan pesanan")
            print("4. Riwayat pemesanan\n5. Riwayat transaksi saya\n0. Logout")
            pilih = input("Pilih: ").strip()
            if pilih == "1":
                self.__aman(self.__pesan_tiket)
            elif pilih == "2":
                self.__aman(self.__bayar)
            elif pilih == "3":
                self.__aman(self.__batalkan)
            elif pilih == "4":
                self.__aman(self.__riwayat)
            elif pilih == "5":
                self.__aman(self.__riwayat_transaksi_saya)
            elif pilih == "0":
                return
            else:
                print("Pilihan tidak valid.")

    def __pesan_tiket(self):
        id_plg = self.__akun_aktif.id_pelanggan      # dari sesi login, bukan input
        self.__lihat_destinasi()
        id_dest = input("Pilih ID destinasi: ").strip()
        self.__destinasi_repo.cari_by_id(id_dest)
        for t in self.__tiket_repo.cari_by_destinasi(id_dest):
            print(f"{t.id} | {t.nama_tiket} | {rupiah(t.hitung_harga_satuan(1))}/tiket | sisa {t.kuota}")
        tanggal = input("Tanggal kunjungan (YYYY-MM-DD): ").strip()
        items = []
        while True:
            id_tiket = input("ID tiket (kosongkan untuk selesai): ").strip()
            if not id_tiket:
                break
            jumlah = int(input("Jumlah: "))
            items.append((id_tiket, jumlah))
        p = self.__pemesanan_service.buat_pemesanan(id_plg, tanggal, items)
        print(f"Pemesanan {p.id} dibuat. Total {rupiah(p.hitung_total())}. Status: {p.status.value}")

    def __bayar(self):
        id_psn = input("ID pemesanan: ").strip()
        self.__pemesanan_service.pastikan_milik_pelanggan(id_psn, self.__akun_aktif.id_pelanggan)
        metode = buat_metode(input("Metode (tunai/transfer/ewallet): ").strip().lower())
        total, biaya, tagihan = self.__pembayaran_service.hitung_tagihan(id_psn, metode)
        print(f"Total tiket {rupiah(total)} + admin {rupiah(biaya)} = TAGIHAN {rupiah(tagihan)}")
        nominal = int(input("Nominal dibayar: "))
        trx = self.__pembayaran_service.bayar(id_psn, metode, nominal)
        print(f"Pembayaran berhasil. Transaksi {trx.id}.")

    def __batalkan(self):
        id_psn = input("ID pemesanan: ").strip()
        self.__pemesanan_service.pastikan_milik_pelanggan(id_psn, self.__akun_aktif.id_pelanggan)
        self.__pemesanan_service.batalkan_pemesanan(id_psn)
        print("Pemesanan dibatalkan, kuota dikembalikan.")

    def __riwayat(self):
        daftar = self.__pemesanan_service.riwayat_pelanggan(self.__akun_aktif.id_pelanggan)
        if not daftar:
            print("Belum ada pemesanan.")
        for p in daftar:
            print(f"{p.id} | {p.tanggal_kunjungan} | {p.status.value} | {rupiah(p.hitung_total())}")

    def __riwayat_transaksi_saya(self):
        daftar = self.__riwayat_service.riwayat_pelanggan(self.__akun_aktif.id_pelanggan)
        print(f"\n=== RIWAYAT TRANSAKSI SAYA ({len(daftar)} transaksi) ===")
        self.__cetak_riwayat_transaksi(daftar, tampilkan_pelanggan=False)
