"""[RAIHAN] Exception khusus aplikasi (AplikasiError + 4 turunan)."""


class AplikasiError(Exception):
    def __init__(self, pesan):
        super().__init__(pesan)
        self.__pesan = pesan

    def get_pesan(self):
        return self.__pesan


class ValidasiError(AplikasiError):
    pass


class KuotaTidakCukupError(AplikasiError):
    pass


class DataTidakDitemukanError(AplikasiError):
    pass


class AutentikasiError(AplikasiError):
    """Login gagal / akses ditolak."""
    pass
