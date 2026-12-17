from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from hasta_context import Hasta


# kalıp: composite - rol: component (soyut bileşen)
class KlinikBirim(ABC):
    def __init__(self, ad: str, tip: str) -> None:
        self.ad: str = ad
        self.tip: str = tip

    @abstractmethod
    def yatak_sayisi(self) -> int:
        pass

    @abstractmethod
    def dolu_sayisi(self) -> int:
        pass

    def bos_sayisi(self) -> int:
        return self.yatak_sayisi() - self.dolu_sayisi()

    def doluluk(self) -> float:
        toplam = self.yatak_sayisi()
        if toplam == 0:
            return 0.0
        return (self.dolu_sayisi() / toplam) * 100.0

    @abstractmethod
    def toplam_ucret(self) -> float:
        pass

    @abstractmethod
    def rapor_satirlari(self, seviye: int = 0) -> List[str]:
        pass


# kalıp: composite - rol: leaf (yaprak bileşen)
class Yatak(KlinikBirim):
    def __init__(self, kod: str) -> None:
        super().__init__(kod, "Yatak")
        self.hasta: Optional[Hasta] = None

    def hasta_yatir(self, hasta: Hasta) -> Tuple[bool, str]:
        if self.dolu_mu():
            return False, f"Hata: {self.ad} yatagi dolu!"
        self.hasta = hasta
        return True, f"{hasta.ad}, {self.ad} yatagina yatirildi."

    def dolu_mu(self) -> bool:
        return self.hasta is not None and self.hasta.aktif_mi()

    def yatak_sayisi(self) -> int:
        return 1

    def dolu_sayisi(self) -> int:
        return 1 if self.dolu_mu() else 0

    def toplam_ucret(self) -> float:
        if self.hasta is None:
            return 0.0
        return self.hasta.toplam_ucret()

    def rapor_satirlari(self, seviye: int = 0) -> List[str]:
        bosluk = "  " * seviye
        if self.dolu_mu() and self.hasta is not None:
            return [f"{bosluk}- [Yatak {self.ad}] DOLU: {self.hasta.ad} ({self.hasta.durum.ad()}) - {self.toplam_ucret():.0f} TL"]
        if self.hasta is not None:
            return [f"{bosluk}- [Yatak {self.ad}] BOS (Taburcu: {self.hasta.ad}, Fatura: {self.toplam_ucret():.0f} TL)"]
        return [f"{bosluk}- [Yatak {self.ad}] BOS"]


# kalıp: composite - rol: composite (bileşik bileşen: hastane, bölüm, oda)
class BirimGrup(KlinikBirim):
    def __init__(self, ad: str, tip: str) -> None:
        super().__init__(ad, tip)
        self.altlar: List[KlinikBirim] = []

    def ekle(self, birim: KlinikBirim) -> None:
        self.altlar.append(birim)

    def cikar(self, birim: KlinikBirim) -> None:
        if birim in self.altlar:
            self.altlar.remove(birim)

    def yatak_sayisi(self) -> int:
        return sum(b.yatak_sayisi() for b in self.altlar)

    def dolu_sayisi(self) -> int:
        return sum(b.dolu_sayisi() for b in self.altlar)

    def toplam_ucret(self) -> float:
        return sum(b.toplam_ucret() for b in self.altlar)

    def rapor_satirlari(self, seviye: int = 0) -> List[str]:
        bosluk = "  " * seviye
        satirlar = [
            f"{bosluk}* [{self.tip}: {self.ad}] "
            f"Dolu: {self.dolu_sayisi()}/{self.yatak_sayisi()} "
            f"(%{self.doluluk():.1f}) | Toplam: {self.toplam_ucret():.0f} TL"
        ]
        for b in self.altlar:
            satirlar.extend(b.rapor_satirlari(seviye + 1))
        return satirlar
