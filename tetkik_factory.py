from abc import ABC, abstractmethod


# kalıp: factory method - rol: product (soyut ürün)
class Tetkik(ABC):
    def __init__(self, hasta_adi, doktor):
        self.hasta_adi = hasta_adi
        self.doktor = doktor

    @abstractmethod
    def tur(self):
        pass

    @abstractmethod
    def ucret(self):
        pass

    @abstractmethod
    def kontrol(self):
        pass

    @abstractmethod
    def ozet(self):
        pass


# kalıp: factory method - rol: concreteproduct (somut ürün)
class KanTahlili(Tetkik):
    def __init__(self, hasta_adi, doktor, testler, ac_mi):
        super().__init__(hasta_adi, doktor)
        self.testler = testler
        self.ac_mi = ac_mi

    def tur(self):
        return "Kan Tahlili"

    def ucret(self):
        return len(self.testler) * 100

    def kontrol(self):
        if "Glukoz" in self.testler and not self.ac_mi:
            return False
        return True

    def ozet(self):
        durum = "Ac" if self.ac_mi else "Tok"
        return f"Kan Tahlili ({', '.join(self.testler)}, {durum}) - {self.ucret()} TL"


# kalıp: factory method - rol: concreteproduct (somut ürün)
class Radyoloji(Tetkik):
    def __init__(self, hasta_adi, doktor, bolge, kontrast):
        super().__init__(hasta_adi, doktor)
        self.bolge = bolge
        self.kontrast = kontrast

    def tur(self):
        return "Radyoloji"

    def ucret(self):
        return 900 if self.kontrast else 600

    def kontrol(self):
        return self.bolge != ""

    def ozet(self):
        tip = "Kontrastli" if self.kontrast else "Normal"
        return f"Radyoloji ({self.bolge}, {tip}) - {self.ucret()} TL"


# kalıp: factory method - rol: concreteproduct (somut ürün)
class PoliklinikMuayene(Tetkik):
    def __init__(self, hasta_adi, doktor, bolum, sikayet):
        super().__init__(hasta_adi, doktor)
        self.bolum = bolum
        self.sikayet = sikayet

    def tur(self):
        return "Poliklinik Muayene"

    def ucret(self):
        return 500

    def kontrol(self):
        return self.sikayet != ""

    def ozet(self):
        return f"Poliklinik Muayene ({self.bolum} - {self.sikayet}) - {self.ucret()} TL"


# kalıp: factory method - rol: creator (soyut oluşturucu)
class TetkikFactory(ABC):
    @abstractmethod
    def olustur(self, hasta_adi, doktor, **bilgi):
        pass

    def kayit_ac(self, hasta_adi, doktor, **bilgi):
        tetkik = self.olustur(hasta_adi, doktor, **bilgi)
        if not tetkik.kontrol():
            print(f"Hata: {tetkik.tur()} icin on hazirlik sarti saglanmadi!")
            return None
        return tetkik


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class KanTahliliFactory(TetkikFactory):
    def olustur(self, hasta_adi, doktor, **bilgi):
        testler = bilgi.get("testler", ["Hemogram"])
        ac_mi = bilgi.get("ac_mi", True)
        return KanTahlili(hasta_adi, doktor, testler, ac_mi)


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class RadyolojiFactory(TetkikFactory):
    def olustur(self, hasta_adi, doktor, **bilgi):
        bolge = bilgi.get("bolge", "Akciger")
        kontrast = bilgi.get("kontrast", False)
        return Radyoloji(hasta_adi, doktor, bolge, kontrast)


# kalıp: factory method - rol: concretecreator (somut oluşturucu)
class PoliklinikMuayeneFactory(TetkikFactory):
    def olustur(self, hasta_adi, doktor, **bilgi):
        bolum = bilgi.get("bolum", "Dahiliye")
        sikayet = bilgi.get("sikayet", "Genel kontrol")
        return PoliklinikMuayene(hasta_adi, doktor, bolum, sikayet)
