"""[FITUR BARU] RiwayatTransaksiService: riwayat transaksi untuk admin dan customer."""

from models.riwayat_transaksi import ItemRiwayat, RiwayatTransaksi


class RiwayatTransaksiService:
    def __init__(self, transaksi_repo, pemesanan_repo, pelanggan_repo, tiket_repo):
        self.__transaksi_repo = transaksi_repo
        self.__pemesanan_repo = pemesanan_repo
        self.__pelanggan_repo = pelanggan_repo
        self.__tiket_repo = tiket_repo

    def __susun(self):
        """Gabungkan transaksi dengan pemesanan, pelanggan, dan nama tiket (terbaru dulu)."""
        peta_psn = {p.id: p for p in self.__pemesanan_repo.baca_semua()}
        peta_plg = {p.id: p for p in self.__pelanggan_repo.baca_semua()}
        peta_tkt = {t.id: t for t in self.__tiket_repo.baca_semua()}

        hasil = []
        for trx in self.__transaksi_repo.baca_semua():
            psn = peta_psn.get(trx.id_pemesanan)
            if psn is None:             # data yatim: transaksi tanpa pemesanan, dilewati
                continue
            plg = peta_plg.get(psn.id_pelanggan)
            item = tuple(
                ItemRiwayat(peta_tkt[d.id_tiket].nama_tiket if d.id_tiket in peta_tkt else d.id_tiket,
                            d.jumlah, d.subtotal)
                for d in psn.daftar_detail
            )
            hasil.append(RiwayatTransaksi(
                id_transaksi=trx.id,
                id_pemesanan=psn.id,
                id_pelanggan=psn.id_pelanggan,
                nama_pelanggan=plg.nama if plg else "(tidak diketahui)",
                waktu_bayar=trx.waktu_bayar,
                metode=trx.nama_metode,
                tanggal_kunjungan=psn.tanggal_kunjungan,
                status=psn.status.value,
                total_tiket=psn.hitung_total(),
                biaya_admin=trx.biaya_admin,
                total_tagihan=trx.total_tagihan,
                item=item,
            ))
        hasil.sort(key=lambda r: r.waktu_bayar, reverse=True)
        return hasil

    def semua_riwayat(self):
        """Untuk ADMIN: transaksi semua customer."""
        return self.__susun()

    def riwayat_pelanggan(self, id_pelanggan):
        """Untuk CUSTOMER: hanya transaksi milik id_pelanggan.

        id_pelanggan harus diambil dari akun yang sedang login, bukan dari input.
        """
        return [r for r in self.__susun() if r.id_pelanggan == id_pelanggan]
