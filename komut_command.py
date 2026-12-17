from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

from bakim_decorator import Bakim
from hasta_context import Hasta
from hasta_state import HastaDurum
from tetkik_factory import Tetkik, TetkikFactory


# kalıp: command - rol: command (soyut komut)
class KlinikKomut(ABC):
    @abstractmethod
    def calistir(self) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def geri_al(self) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def aciklama(self) -> str:
        pass


# kalıp: command - rol: concretecommand (somut komut - tetkik istemi)
class TetkikIsteKomutu(KlinikKomut):
    def __init__(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> None:
        self.hasta: Hasta = hasta
        self.factory: TetkikFactory = factory
        self.bilgi: Dict[str, Any] = bilgi
        self.eklenen_tetkik: Optional[Tetkik] = None

    def calistir(self) -> Tuple[bool, str]:
        onceki_sayi = len(self.hasta.tetkikler)
        basarili, mesaj = self.hasta.tetkik_iste(self.factory, **self.bilgi)
        if basarili and len(self.hasta.tetkikler) > onceki_sayi:
            self.eklenen_tetkik = self.hasta.tetkikler[-1]
        return basarili, mesaj

    def geri_al(self) -> Tuple[bool, str]:
        if self.eklenen_tetkik is not None and self.eklenen_tetkik in self.hasta.tetkikler:
            self.hasta.tetkikler.remove(self.eklenen_tetkik)
            ozet = self.eklenen_tetkik.ozet()
            self.eklenen_tetkik = None
            return True, f"[GERI ALINDI] {self.hasta.ad} tetkiki iptal edildi: {ozet}"
        return False, "Geri alinacak tetkik bulunamadi."

    def aciklama(self) -> str:
        return f"Tetkik Iste ({self.hasta.ad})"


# kalıp: command - rol: concretecommand (somut komut - ek bakım ekleme)
class BakimEkleKomutu(KlinikKomut):
    def __init__(self, hasta: Hasta, yeni_bakim: Bakim) -> None:
        self.hasta: Hasta = hasta
        self.yeni_bakim: Bakim = yeni_bakim
        self.onceki_bakim: Optional[Bakim] = None

    def calistir(self) -> Tuple[bool, str]:
        self.onceki_bakim = self.hasta.bakim
        basarili, mesaj = self.hasta.bakim_guncelle(self.yeni_bakim)
        if not basarili:
            self.onceki_bakim = None
        return basarili, mesaj

    def geri_al(self) -> Tuple[bool, str]:
        if self.onceki_bakim is not None:
            self.hasta.bakim = self.onceki_bakim
            self.onceki_bakim = None
            return True, f"[GERI ALINDI] {self.hasta.ad} bakim plani eski haline dondu: {self.hasta.bakim.aciklama()}"
        return False, "Geri alinacak bakim degisikligi bulunamadi."

    def aciklama(self) -> str:
        return f"Bakim Ekle ({self.hasta.ad} -> {self.yeni_bakim.aciklama()})"


# kalıp: command - rol: concretecommand (somut komut - durum değiştirme)
class DurumDegistirKomutu(KlinikKomut):
    def __init__(self, hasta: Hasta, hedef: str, doktor_onayi: bool = False) -> None:
        self.hasta: Hasta = hasta
        self.hedef: str = hedef
        self.doktor_onayi: bool = doktor_onayi
        self.onceki_durum: Optional[HastaDurum] = None

    def calistir(self) -> Tuple[bool, str]:
        self.onceki_durum = self.hasta.durum
        if self.hedef == "musahede":
            basarili, mesaj = self.hasta.musahedeye_al()
        elif self.hedef == "yogun_bakim":
            basarili, mesaj = self.hasta.yogun_bakima_al()
        elif self.hedef == "taburcu":
            basarili, mesaj = self.hasta.taburcu_et(self.doktor_onayi)
        else:
            basarili, mesaj = False, f"Gecersiz hedef durum: {self.hedef}"

        if not basarili:
            self.onceki_durum = None
        return basarili, mesaj

    def geri_al(self) -> Tuple[bool, str]:
        if self.onceki_durum is not None:
            eski_ad = self.onceki_durum.ad()
            self.hasta.durum = self.onceki_durum
            self.onceki_durum = None
            return True, f"[GERI ALINDI] {self.hasta.ad} durumu geri alindi -> {eski_ad}"
        return False, "Geri alinacak durum degisikligi bulunamadi."

    def aciklama(self) -> str:
        return f"Durum Degistir ({self.hasta.ad} -> {self.hedef})"


# kalıp: command - rol: invoker (çağırıcı - işlem geçmişi ve geri alma yöneticisi)
class KlinikKomutYoneticisi:
    def __init__(self) -> None:
        self.gecmis: List[KlinikKomut] = []
        self.loglar: List[str] = []

    def uygula(self, komut: KlinikKomut) -> Tuple[bool, str]:
        basarili, mesaj = komut.calistir()
        if basarili:
            self.gecmis.append(komut)
            self.loglar.append(f"UYGULANDI: {komut.aciklama()}")
        else:
            self.loglar.append(f"REDDEDILDI: {komut.aciklama()} ({mesaj})")
        return basarili, mesaj

    def son_islemi_geri_al(self) -> Tuple[bool, str]:
        if not self.gecmis:
            return False, "Geri alinacak islem yok."
        komut = self.gecmis.pop()
        basarili, mesaj = komut.geri_al()
        if basarili:
            self.loglar.append(f"GERI ALINDI: {komut.aciklama()}")
        return basarili, mesaj
