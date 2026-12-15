"""[BERSAMA] Titik masuk program. Jalankan dengan:  python main.py"""

from menu_cli import MenuCLI
from models.destinasi import DestinasiWisata
from models.tiket import TiketPremium, TiketReguler, TiketRombongan
from repositories.akun_repository import AkunRepository
from repositories.destinasi_repository import DestinasiRepository
from repositories.pelanggan_repository import PelangganRepository
from repositories.tiket_repository import TiketRepository
from services.auth_service import AuthService


def siapkan_data_contoh():
    """Isi data awal kalau file masih kosong (supaya mudah didemokan)."""
    dest_repo, tiket_repo = DestinasiRepository(), TiketRepository()
    if dest_repo.baca_semua():
        return
    dest_repo.tambah(DestinasiWisata("DST-001", "Kebun Raya Contoh", "Jambi", "08.00-17.00"))
    tiket_repo.tambah(TiketReguler("TKT-001", "DST-001", "Tiket Reguler", 50000, 200))
    tiket_repo.tambah(TiketPremium("TKT-002", "DST-001", "Tiket Premium", 50000, 80, 25000))
    tiket_repo.tambah(TiketRombongan("TKT-003", "DST-001", "Paket Rombongan", 50000, 100, 10, 15))


def main():
    siapkan_data_contoh()
    AuthService(AkunRepository(), PelangganRepository()).siapkan_admin_awal()
    MenuCLI().jalankan()


if __name__ == "__main__":
    main()
