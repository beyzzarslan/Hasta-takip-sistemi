from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Tuple

if TYPE_CHECKING:
    from bakim_decorator import Bakim
    from hasta_context import Hasta
    from tetkik_factory import TetkikFactory


# kalıp: state - rol: state (soyut durum)
class HastaDurum(ABC):
    @abstractmethod
    def ad(self) -> str:
        pass

    def aktif_mi(self) -> bool:
        return True

    @abstractmethod
    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        pass

    @abstractmethod
    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        pass


# kalıp: state - rol: concretestate (somut durum)
class KabulEdildi(HastaDurum):
    def ad(self) -> str:
        return "Kabul Edildi"

    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit is None:
            return False, "Hata: Tetkik icin on hazirlik sarti saglanmadi!"
        hasta.tetkikler.append(kayit)
        return True, f"[{self.ad()}] Tetkik eklendi: {kayit.ozet()}"

    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        hasta.bakim = yeni_bakim
        return True, f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret():.0f} TL/gun)"

    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        hasta.durum = Musahedede()
        return True, f"{hasta.ad}: Kabul Edildi -> Musahedede"

    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        hasta.durum = YogunBakimda()
        return True, f"{hasta.ad}: Kabul Edildi -> Yogun Bakimda"

    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        if not doktor_onayi:
            return False, f"Kural: {hasta.ad} doktor onayi olmadan taburcu edilemez!"
        hasta.durum = TaburcuEdildi()
        return True, f"{hasta.ad}: Kabul Edildi -> Taburcu Edildi"


# kalıp: state - rol: concretestate (somut durum)
class Musahedede(HastaDurum):
    def ad(self) -> str:
        return "Musahedede"

    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit is None:
            return False, "Hata: Tetkik icin on hazirlik sarti saglanmadi!"
        hasta.tetkikler.append(kayit)
        return True, f"[{self.ad()}] Tetkik eklendi: {kayit.ozet()}"

    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        hasta.bakim = yeni_bakim
        return True, f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret():.0f} TL/gun)"

    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        return False, f"{hasta.ad} zaten musahedede."

    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        hasta.durum = YogunBakimda()
        return True, f"{hasta.ad}: Musahedede -> Yogun Bakimda"

    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        if not doktor_onayi:
            return False, f"Kural: Musahededeki hasta ({hasta.ad}) taburcu edilmeden once hekim onayi gerekir!"
        hasta.durum = TaburcuEdildi()
        return True, f"{hasta.ad}: Hekim onayi alindi -> Taburcu Edildi"


# kalıp: state - rol: concretestate (somut durum)
class YogunBakimda(HastaDurum):
    def ad(self) -> str:
        return "Yogun Bakimda"

    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit is None:
            return False, "Hata: Tetkik icin on hazirlik sarti saglanmadi!"
        hasta.tetkikler.append(kayit)
        return True, f"[{self.ad()} - Acil] Tetkik eklendi: {kayit.ozet()}"

    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        hasta.bakim = yeni_bakim
        return True, f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret():.0f} TL/gun)"

    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        hasta.durum = Musahedede()
        return True, f"{hasta.ad}: Yogun Bakimda -> Musahedede (Normal servise alindi)"

    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        return False, f"{hasta.ad} zaten yogun bakimda."

    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        return False, f"Kural: Yogun bakimdaki hasta ({hasta.ad}) dogrudan taburcu edilemez, once musahedeye alinmali!"


# kalıp: state - rol: concretestate (somut durum)
class TaburcuEdildi(HastaDurum):
    def ad(self) -> str:
        return "Taburcu Edildi"

    def aktif_mi(self) -> bool:
        return False

    def tetkik_ekle(self, hasta: Hasta, factory: TetkikFactory, **bilgi: Any) -> Tuple[bool, str]:
        return False, f"Kural: Taburcu edilmis hastaya ({hasta.ad}) yeni tetkik girilemez!"

    def bakim_ekle(self, hasta: Hasta, yeni_bakim: Bakim) -> Tuple[bool, str]:
        return False, f"Kural: Taburcu edilmis hastaya ({hasta.ad}) yeni bakim hizmeti eklenemez!"

    def musahedeye_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        return False, f"Kural: {hasta.ad} taburcu olmus, durum degistirilemez."

    def yogun_bakima_gec(self, hasta: Hasta) -> Tuple[bool, str]:
        return False, f"Kural: {hasta.ad} taburcu olmus, durum degistirilemez."

    def taburcu_ol(self, hasta: Hasta, doktor_onayi: bool = False) -> Tuple[bool, str]:
        return False, f"{hasta.ad} zaten taburcu edilmis."
