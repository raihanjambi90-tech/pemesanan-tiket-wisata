"""[FITUR BARU] RiwayatTransaksi: satu baris riwayat (transaksi + pemesanan + pelanggan).

Hanya objek baca-saja untuk ditampilkan, tidak disimpan ke JSON.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ItemRiwayat:
    nama_tiket: str
    jumlah: int
    subtotal: int


@dataclass(frozen=True)
class RiwayatTransaksi:
    id_transaksi: str
    id_pemesanan: str
    id_pelanggan: str
    nama_pelanggan: str
    waktu_bayar: object          # datetime
    metode: str
    tanggal_kunjungan: object    # date
    status: str
    total_tiket: int
    biaya_admin: int
    total_tagihan: int
    item: tuple                  # tuple of ItemRiwayat
