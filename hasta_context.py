from typing import Any, List, Tuple

from bakim_decorator import Bakim, StandartYatis
from hasta_state import HastaDurum, KabulEdildi
from tetkik_factory import Tetkik, TetkikFactory
from vital_observer import VitalMonitor


# kalıp: state - rol: context (bağlam)
class Hasta:
    def __init__(self, ad: str, yas: int, tani: str, doktor: str, gun: int = 1) -> None:
        if yas < 0:
            raise ValueError("Hasta yasi negatif olamaz.")
        if gun < 1:
            raise ValueError("Yatis gun sayisi en az 1 olmalidir.")
        self.ad: str = ad
        self.yas: int = yas
        self.tani: str = tani
        self.doktor: str = doktor
        self.gun: int = gun

        self.durum: HastaDurum = KabulEdildi()
        self.bakim: Bakim = StandartYatis()
        self.tetkikler: List[Tetkik] = []
        self.monitor: VitalMonitor = VitalMonitor(ad)

    def aktif_mi(self) -> bool:
        return self.durum.aktif_mi()

    def tetkik_iste(self, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        return self.durum.tetkik_ekle(self, factory, **bilgi)

    def bakim_guncelle(self, yeni_bakim: Bakim) -> Tuple[bool, str]:
        return self.durum.bakim_ekle(self, yeni_bakim)

    def musahedeye_al(self) -> Tuple[bool, str]:
        return self.durum.musahedeye_gec(self)

    def yogun_bakima_al(self) -> Tuple[bool, str]:
        return self.durum.yogun_bakima_gec(self)

    def taburcu_et(self, doktor_onayi: bool = False) -> Tuple[bool, str]:
        return self.durum.taburcu_ol(self, doktor_onayi)

    def toplam_ucret(self) -> float:
        bakim_toplam = self.bakim.gunluk_ucret() * self.gun
        tetkik_toplam = sum(t.ucret() for t in self.tetkikler)
        return bakim_toplam + tetkik_toplam

    def bilgi(self) -> str:
        return (
            f"{self.ad} (Yas: {self.yas}, Tani: {self.tani}) | "
            f"Durum: {self.durum.ad()} | "
            f"Bakim: {self.bakim.aciklama()} ({self.gun} gun) | "
            f"Toplam: {self.toplam_ucret():.0f} TL"
        )
