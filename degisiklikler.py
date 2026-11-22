from tetkik_factory import Tetkik, TetkikFactory
from vital_observer import AlarmGozlemci
from bakim_decorator import BakimDecorator
from hasta_state import HastaDurum, TaburcuEdildi, YogunBakimda
from klinik_composite import BirimGrup


# 1. yeni tetkik türü (mr) - mevcut koda dokunmadan factory method ile eklenir
# kalıp: factory method - rol: concreteproduct (yeni)
class MrTetkik(Tetkik):
    def __init__(self, hasta_adi, doktor, bolge):
        super().__init__(hasta_adi, doktor)
        self.bolge = bolge

    def tur(self):
        return "MR"

    def ucret(self):
        return 1500

    def kontrol(self):
        return self.bolge != ""

    def ozet(self):
        return f"MR ({self.bolge}) - {self.ucret()} TL"


# kalıp: factory method - rol: concretecreator (yeni)
class MrFactory(TetkikFactory):
    def olustur(self, hasta_adi, doktor, **bilgi):
        bolge = bilgi.get("bolge", "Beyin")
        return MrTetkik(hasta_adi, doktor, bolge)


# 2. yeni uyarı kanalı (mobil bildirim) - observer ile eklenir
# kalıp: observer - rol: concreteobserver (yeni)
class MobilBildirim(AlarmGozlemci):
    def __init__(self, kullanici):
        self.kullanici = kullanici

    def uyar(self, hasta_adi, nabiz, tansiyon, oksijen, mesaj):
        print(f"  -> Mobil Bildirim ({self.kullanici}): {hasta_adi} ACIL! ({mesaj})")


# 3. yeni ek bakım hizmeti (fizik tedavi) - decorator ile eklenir
# kalıp: decorator - rol: concretedecorator (yeni)
class FizikTedavi(BakimDecorator):
    def aciklama(self):
        return self.bakim.aciklama() + " + Fizik Tedavi"

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret() + 400


# 4. 24 saat stabil kalınca otomatik taburcu - state ile eklenir
# kalıp: state - rol: concretestate (yeni)
class StabilGozlem(HastaDurum):
    def __init__(self, saat=0):
        self.saat = saat

    def ad(self):
        return f"Stabil Gozlem ({self.saat}/24 saat)"

    def saat_ekle(self, hasta, ek):
        self.saat += ek
        print(f"{hasta.ad} stabil sure: {self.saat} saat")
        if self.saat >= 24:
            print(f"Kural: {hasta.ad} 24 saat stabil kaldi -> Otomatik Taburcu Edildi!")
            hasta.durum = TaburcuEdildi()

    def tetkik_ekle(self, hasta, factory, **bilgi):
        kayit = factory.kayit_ac(hasta.ad, hasta.doktor, **bilgi)
        if kayit:
            hasta.tetkikler.append(kayit)

    def bakim_ekle(self, hasta, yeni_bakim):
        hasta.bakim = yeni_bakim

    def musahedeye_gec(self, hasta):
        print(f"{hasta.ad} zaten stabil gozlemde.")

    def yogun_bakima_gec(self, hasta):
        self.saat = 0
        hasta.durum = YogunBakimda()

    def taburcu_ol(self, hasta, doktor_onayi=False):
        if self.saat >= 24 or doktor_onayi:
            hasta.durum = TaburcuEdildi()
        else:
            print("Kural: 24 saat dolmadan veya doktor onayi olmadan taburcu edilemez!")


# 5. yeni birim düzeni (izole yoğun bakım ünitesi) - composite ile eklenir
# kalıp: composite - rol: composite (yeni)
class IzoleYogunBakim(BirimGrup):
    def __init__(self, ad, ek_ucret=750):
        super().__init__(ad, "Izole Yogun Bakim")
        self.ek_ucret = ek_ucret

    def toplam_ucret(self):
        return super().toplam_ucret() + (self.dolu_sayisi() * self.ek_ucret)
