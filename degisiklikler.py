from typing import Any, Tuple

from bakim_decorator import Bakim, BakimDecorator
from hasta_context import Hasta
from hasta_state import HastaDurum, TaburcuEdildi, YogunBakimda
from klinik_composite import BirimGrup
from tetkik_factory import Tetkik, TetkikFactory
from vital_observer import AlarmGozlemci


# 1. yeni tetkik türü (mr) - mevcut koda dokunmadan factory method ile eklenir
# kalıp: factory method - rol: concreteproduct (yeni)
class MrTetkik(Tetkik):
    def __init__(self, hasta_adi: str, doktor: str, bolge: str) -> None:
        super().__init__(hasta_adi, doktor)
        self.bolge: str = bolge

    def tur(self) -> str:
        return "MR"

    def ucret(self) -> float:
        return 1500.0

    def kontrol(self) -> bool:
        return bool(self.bolge.strip())

    def ozet(self) -> str:
        return f"MR ({self.bolge}) - {self.ucret():.0f} TL"


# kalıp: factory method - rol: concretecreator (yeni)
class MrFactory(TetkikFactory):
    def olustur(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Tetkik:
        bolge: str = bilgi.get("bolge", "Beyin")
        return MrTetkik(hasta_adi, doktor, bolge)


# 2. yeni uyarı kanalı (mobil bildirim) - observer ile eklenir
# kalıp: observer - rol: concreteobserver (yeni)
class MobilBildirim(AlarmGozlemci):
    def __init__(self, kullanici: str) -> None:
        super().__init__()
        self.kullanici: str = kullanici

    def uyar(self, hasta_adi: str, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> str:
        metin = f"  -> Mobil Bildirim ({self.kullanici}): {hasta_adi} ACIL! ({mesaj})"
        self.bildirimler.append(metin)
        return metin


# 3. yeni ek bakım hizmeti (fizik tedavi) - decorator ile eklenir
# kalıp: decorator - rol: concretedecorator (yeni)
class FizikTedavi(BakimDecorator):
    def aciklama(self) -> str:
        return self.bakim.aciklama() + " + Fizik Tedavi"

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret() + 400.0


# 4. 24 saat stabil kalınca otomatik taburcu - state ile eklenir
# kalıp: state - rol: concretestate (yeni)
class StabilGozlem(HastaDurum):
    def __init__(self, saat: int = 0) -> None:
        self.saat: int = saat

    def ad(self) -> str:
        return f"Stabil Gozlem ({self.saat}/24 saat)"

    def saat_ekle(self, hasta: Hasta, ek: int) -> Tuple[bool, str]:
        self.saat += ek
        if self.saat >= 24:
            hasta.durum = TaburcuEdildi()
            return True, f"Kural: {hasta.ad} 24 saat stabil kaldi -> Otomatik Taburcu Edildi!"
        return False, f"{hasta.ad} stabil sure: {self.saat} saat"

    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit is None:
            return False, "Hata: Tetkik icin on hazirlik sarti saglanmadi!"
        hasta.tetkikler.append(kayit)
        return True, f"[{self.ad()}] Tetkik eklendi: {kayit.ozet()}"

    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        hasta.bakim = yeni_bakim
        return True, f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()}"

    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        return False, f"{hasta.ad} zaten stabil gozlemde."

    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        self.saat = 0
        hasta.durum = YogunBakimda()
        return True, f"{hasta.ad}: Stabil Gozlem -> Yogun Bakimda"

    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        if self.saat >= 24 or doktor_onayi:
            hasta.durum = TaburcuEdildi()
            return True, f"{hasta.ad} -> Taburcu Edildi"
        return False, "Kural: 24 saat dolmadan veya doktor onayi olmadan taburcu edilemez!"


# 5. yeni birim düzeni (izole yoğun bakım ünitesi) - composite ile eklenir
# kalıp: composite - rol: composite (yeni)
class IzoleYogunBakim(BirimGrup):
    def __init__(self, ad: str, ek_ucret: float = 750.0) -> None:
        super().__init__(ad, "Izole Yogun Bakim")
        self.ek_ucret: float = float(ek_ucret)

    def toplam_ucret(self) -> float:
        return super().toplam_ucret() + (self.dolu_sayisi() * self.ek_ucret)
