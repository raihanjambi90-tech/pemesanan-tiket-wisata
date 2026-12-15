"""[CHRISTIAN] Model DestinasiWisata."""


class DestinasiWisata:
    def __init__(self, id_destinasi, nama, lokasi, jam_operasional):
        self.__id_destinasi = id_destinasi
        self.__nama = nama
        self.__lokasi = lokasi
        self.__jam_operasional = jam_operasional

    @property
    def id(self):
        return self.__id_destinasi

    @property
    def nama(self):
        return self.__nama

    @property
    def lokasi(self):
        return self.__lokasi

    @property
    def jam_operasional(self):
        return self.__jam_operasional

    def to_dict(self):
        return {
            "id_destinasi": self.__id_destinasi,
            "nama": self.__nama,
            "lokasi": self.__lokasi,
            "jam_operasional": self.__jam_operasional,
        }

    @staticmethod
    def from_dict(data):
        return DestinasiWisata(
            data["id_destinasi"], data["nama"], data["lokasi"], data["jam_operasional"]
        )
