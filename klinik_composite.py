from abc import ABC, abstractmethod


# kalıp: composite - rol: component (soyut bileşen)
class KlinikBirim(ABC):
    def __init__(self, ad, tip):
        self.ad = ad
        self.tip = tip

    @abstractmethod
    def yatak_sayisi(self):
        pass

    @abstractmethod
    def dolu_sayisi(self):
        pass

    def bos_sayisi(self):
        return self.yatak_sayisi() - self.dolu_sayisi()

    def doluluk(self):
        toplam = self.yatak_sayisi()
        if toplam == 0:
            return 0.0
        return (self.dolu_sayisi() / toplam) * 100

    @abstractmethod
    def toplam_ucret(self):
        pass

    @abstractmethod
    def yazdir(self, seviye=0):
        pass


# kalıp: composite - rol: leaf (yaprak bileşen)
class Yatak(KlinikBirim):
    def __init__(self, kod):
        super().__init__(kod, "Yatak")
        self.hasta = None

    def hasta_yatir(self, hasta):
        if self.dolu_mu():
            print(f"Hata: {self.ad} yatagi dolu!")
            return
        self.hasta = hasta

    def dolu_mu(self):
        return self.hasta is not None and self.hasta.durum.ad() != "Taburcu Edildi"

    def yatak_sayisi(self):
        return 1

    def dolu_sayisi(self):
        return 1 if self.dolu_mu() else 0

    def toplam_ucret(self):
        if self.hasta is None:
            return 0
        return self.hasta.toplam_ucret()

    def yazdir(self, seviye=0):
        bosluk = "  " * seviye
        if self.dolu_mu():
            print(f"{bosluk}- [Yatak {self.ad}] DOLU: {self.hasta.ad} ({self.hasta.durum.ad()}) - {self.toplam_ucret()} TL")
        elif self.hasta is not None:
            print(f"{bosluk}- [Yatak {self.ad}] BOS (Taburcu: {self.hasta.ad}, Fatura: {self.toplam_ucret()} TL)")
        else:
            print(f"{bosluk}- [Yatak {self.ad}] BOS")


# kalıp: composite - rol: composite (bileşik bileşen: hastane, bölüm, oda)
class BirimGrup(KlinikBirim):
    def __init__(self, ad, tip):
        super().__init__(ad, tip)
        self.altlar = []

    def ekle(self, birim):
        self.altlar.append(birim)

    def cikar(self, birim):
        if birim in self.altlar:
            self.altlar.remove(birim)

    def yatak_sayisi(self):
        return sum(b.yatak_sayisi() for b in self.altlar)

    def dolu_sayisi(self):
        return sum(b.dolu_sayisi() for b in self.altlar)

    def toplam_ucret(self):
        return sum(b.toplam_ucret() for b in self.altlar)

    def yazdir(self, seviye=0):
        bosluk = "  " * seviye
        print(
            f"{bosluk}* [{self.tip}: {self.ad}] "
            f"Dolu: {self.dolu_sayisi()}/{self.yatak_sayisi()} "
            f"(%{self.doluluk():.1f}) | Toplam: {self.toplam_ucret()} TL"
        )
        for b in self.altlar:
            b.yazdir(seviye + 1)
