from bakim_decorator import StandartYatis
from vital_observer import VitalMonitor
from hasta_state import KabulEdildi


# kalıp: state - rol: context (bağlam)
class Hasta:
    def __init__(self, ad, yas, tani, doktor, gun=1):
        self.ad = ad
        self.yas = yas
        self.tani = tani
        self.doktor = doktor
        self.gun = gun

        self.durum = KabulEdildi()
        self.bakim = StandartYatis()
        self.tetkikler = []
        self.monitor = VitalMonitor(ad)

    def tetkik_iste(self, factory, **bilgi):
        self.durum.tetkik_ekle(self, factory, **bilgi)

    def bakim_guncelle(self, yeni_bakim):
        self.durum.bakim_ekle(self, yeni_bakim)

    def musahedeye_al(self):
        self.durum.musahedeye_gec(self)

    def yogun_bakima_al(self):
        self.durum.yogun_bakima_gec(self)

    def taburcu_et(self, doktor_onayi=False):
        self.durum.taburcu_ol(self, doktor_onayi)

    def toplam_ucret(self):
        bakim_toplam = self.bakim.gunluk_ucret() * self.gun
        tetkik_toplam = sum(t.ucret() for t in self.tetkikler)
        return bakim_toplam + tetkik_toplam

    def bilgi(self):
        return (
            f"{self.ad} (Yas: {self.yas}, Tani: {self.tani}) | "
            f"Durum: {self.durum.ad()} | "
            f"Bakim: {self.bakim.aciklama()} ({self.gun} gun) | "
            f"Toplam: {self.toplam_ucret()} TL"
        )
