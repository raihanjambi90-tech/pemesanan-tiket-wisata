"""Fungsi bantu kecil yang dipakai di banyak tempat."""


def rupiah(angka):
    return "Rp{:,}".format(angka).replace(",", ".")


def baca_password(prompt):
    """Baca password; disembunyikan atau tidak, sesuai config.PASSWORD_TERSEMBUNYI."""
    from config import PASSWORD_TERSEMBUNYI
    if PASSWORD_TERSEMBUNYI:
        import getpass
        return getpass.getpass(prompt)
    return input(prompt)
