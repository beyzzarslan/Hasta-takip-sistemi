from abc import ABC, abstractmethod


# kalıp: state - rol: state (soyut durum)
class HastaDurum(ABC):
    @abstractmethod
    def ad(self):
        pass

    @abstractmethod
    def tetkik_ekle(self, hasta, factory, **bilgi):
        pass

    @abstractmethod
    def bakim_ekle(self, hasta, yeni_bakim):
        pass

    @abstractmethod
    def musahedeye_gec(self, hasta):
        pass

    @abstractmethod
    def yogun_bakima_gec(self, hasta):
        pass

    @abstractmethod
    def taburcu_ol(self, hasta, doktor_onayi=False):
        pass


# kalıp: state - rol: concretestate (somut durum)
class KabulEdildi(HastaDurum):
    def ad(self):
        return "Kabul Edildi"

    def tetkik_ekle(self, hasta, factory, **bilgi):
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit:
            hasta.tetkikler.append(kayit)
            print(f"[{self.ad()}] Tetkik eklendi: {kayit.ozet()}")

    def bakim_ekle(self, hasta, yeni_bakim):
        hasta.bakim = yeni_bakim
        print(f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret()} TL/gun)")

    def musahedeye_gec(self, hasta):
        print(f"{hasta.ad}: Kabul Edildi -> Musahedede")
        hasta.durum = Musahedede()

    def yogun_bakima_gec(self, hasta):
        print(f"{hasta.ad}: Kabul Edildi -> Yogun Bakimda")
        hasta.durum = YogunBakimda()

    def taburcu_ol(self, hasta, doktor_onayi=False):
        if not doktor_onayi:
            print(f"Kural: {hasta.ad} doktor onayi olmadan taburcu edilemez!")
            return
        print(f"{hasta.ad}: Kabul Edildi -> Taburcu Edildi")
        hasta.durum = TaburcuEdildi()


# kalıp: state - rol: concretestate (somut durum)
class Musahedede(HastaDurum):
    def ad(self):
        return "Musahedede"

    def tetkik_ekle(self, hasta, factory, **bilgi):
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit:
            hasta.tetkikler.append(kayit)
            print(f"[{self.ad()}] Tetkik eklendi: {kayit.ozet()}")

    def bakim_ekle(self, hasta, yeni_bakim):
        hasta.bakim = yeni_bakim
        print(f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret()} TL/gun)")

    def musahedeye_gec(self, hasta):
        print(f"{hasta.ad} zaten musahedede.")

    def yogun_bakima_gec(self, hasta):
        print(f"{hasta.ad}: Musahedede -> Yogun Bakimda")
        hasta.durum = YogunBakimda()

    def taburcu_ol(self, hasta, doktor_onayi=False):
        if not doktor_onayi:
            print(f"Kural: Musahededeki hasta ({hasta.ad}) taburcu edilmeden once hekim onayi gerekir!")
            return
        print(f"{hasta.ad}: Hekim onayi alindi -> Taburcu Edildi")
        hasta.durum = TaburcuEdildi()


# kalıp: state - rol: concretestate (somut durum)
class YogunBakimda(HastaDurum):
    def ad(self):
        return "Yogun Bakimda"

    def tetkik_ekle(self, hasta, factory, **bilgi):
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit:
            hasta.tetkikler.append(kayit)
            print(f"[{self.ad()} - Acil] Tetkik eklendi: {kayit.ozet()}")

    def bakim_ekle(self, hasta, yeni_bakim):
        hasta.bakim = yeni_bakim
        print(f"[{self.ad()}] Bakim guncellendi: {hasta.bakim.aciklama()} ({hasta.bakim.gunluk_ucret()} TL/gun)")

    def musahedeye_gec(self, hasta):
        print(f"{hasta.ad}: Yogun Bakimda -> Musahedede (Normal servise alindi)")
        hasta.durum = Musahedede()

    def yogun_bakima_gec(self, hasta):
        print(f"{hasta.ad} zaten yogun bakimda.")

    def taburcu_ol(self, hasta, doktor_onayi=False):
        print(f"Kural: Yogun bakimdaki hasta ({hasta.ad}) dogrudan taburcu edilemez, once musahedeye alinmali!")


# kalıp: state - rol: concretestate (somut durum)
class TaburcuEdildi(HastaDurum):
    def ad(self):
        return "Taburcu Edildi"

    def tetkik_ekle(self, hasta, factory, **bilgi):
        print(f"Kural: Taburcu edilmis hastaya ({hasta.ad}) yeni tetkik girilemez!")

    def bakim_ekle(self, hasta, yeni_bakim):
        print(f"Kural: Taburcu edilmis hastaya ({hasta.ad}) yeni bakim hizmeti eklenemez!")

    def musahedeye_gec(self, hasta):
        print(f"Kural: {hasta.ad} taburcu olmus, durum degistirilemez.")

    def yogun_bakima_gec(self, hasta):
        print(f"Kural: {hasta.ad} taburcu olmus, durum degistirilemez.")

    def taburcu_ol(self, hasta, doktor_onayi=False):
        print(f"{hasta.ad} zaten taburcu edilmis.")
