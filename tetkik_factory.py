from abc import ABC, abstractmethod
from typing import Any, List, Optional


# kalıp: factory method - rol: product (soyut ürün)
class Tetkik(ABC):
    def __init__(self, hasta_adi: str, doktor: str) -> None:
        self.hasta_adi: str = hasta_adi
        self.doktor: str = doktor

    @abstractmethod
    def tur(self) -> str:
        pass

    @abstractmethod
    def ucret(self) -> float:
        pass

    @abstractmethod
    def kontrol(self) -> bool:
        pass

    @abstractmethod
    def ozet(self) -> str:
        pass


# kalıp: factory method - rol: concreteproduct (somut ürün)
class KanTahlili(Tetkik):
    def __init__(self, hasta_adi: str, doktor: str, testler: List[str], ac_mi: bool) -> None:
        super().__init__(hasta_adi, doktor)
        self.testler: List[str] = testler
        self.ac_mi: bool = ac_mi

    def tur(self) -> str:
        return "Kan Tahlili"

    def ucret(self) -> float:
        return float(len(self.testler) * 100)

    def kontrol(self) -> bool:
        if "Glukoz" in self.testler and not self.ac_mi:
            return False
        return True

    def ozet(self) -> str:
        durum = "Ac" if self.ac_mi else "Tok"
        return f"Kan Tahlili ({', '.join(self.testler)}, {durum}) - {self.ucret():.0f} TL"


# kalıp: factory method - rol: concreteproduct (somut ürün)
class Radyoloji(Tetkik):
    def __init__(self, hasta_adi: str, doktor: str, bolge: str, kontrast: bool) -> None:
        super().__init__(hasta_adi, doktor)
        self.bolge: str = bolge
        self.kontrast: bool = kontrast

    def tur(self) -> str:
        return "Radyoloji"

    def ucret(self) -> float:
        return 900.0 if self.kontrast else 600.0

    def kontrol(self) -> bool:
        return bool(self.bolge.strip())

    def ozet(self) -> str:
        tip = "Kontrastli" if self.kontrast else "Normal"
        return f"Radyoloji ({self.bolge}, {tip}) - {self.ucret():.0f} TL"


# kalıp: factory method - rol: concreteproduct (somut ürün)
class PoliklinikMuayene(Tetkik):
    def __init__(self, hasta_adi: str, doktor: str, bolum: str, sikayet: str) -> None:
        super().__init__(hasta_adi, doktor)
        self.bolum: str = bolum
        self.sikayet: str = sikayet

    def tur(self) -> str:
        return "Poliklinik Muayene"

    def ucret(self) -> float:
        return 500.0

    def kontrol(self) -> bool:
        return bool(self.sikayet.strip())

    def ozet(self) -> str:
        return f"Poliklinik Muayene ({self.bolum} - {self.sikayet}) - {self.ucret():.0f} TL"


# kalıp: factory method - rol: creator (soyut oluşturucu)
class TetkikFactory(ABC):
    @abstractmethod
    def olustur(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Tetkik:
        pass

    def kayit_ac(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Optional[Tetkik]:
        tetkik = self.olustur(hasta_adi, doktor, **bilgi)
        if not tetkik.kontrol():
            return None
        return tetkik


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class KanTahliliFactory(TetkikFactory):
    def olustur(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Tetkik:
        testler: List[str] = bilgi.get("testler", ["Hemogram"])
        ac_mi: bool = bilgi.get("ac_mi", True)
        return KanTahlili(hasta_adi, doktor, testler, ac_mi)


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class RadyolojiFactory(TetkikFactory):
    def olustur(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Tetkik:
        bolge: str = bilgi.get("bolge", "Akciger")
        kontrast: bool = bilgi.get("kontrast", False)
        return Radyoloji(hasta_adi, doktor, bolge, kontrast)


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class PoliklinikMuayeneFactory(TetkikFactory):
    def olustur(self, hasta_adi: str, doktor: str, **bilgi: Any) -> Tetkik:
        bolum: str = bilgi.get("bolum", "Dahiliye")
        sikayet: str = bilgi.get("sikayet", "Genel kontrol")
        return PoliklinikMuayene(hasta_adi, doktor, bolum, sikayet)
