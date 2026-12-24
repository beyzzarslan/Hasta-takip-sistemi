from abc import ABC, abstractmethod
from typing import List

from hasta_context import Hasta


# kalıp: template method - rol: abstractclass (soyut şablon sınıfı)
class KlinikRaporSablonu(ABC):
    # kalıp: template method - rol: templatemethod (sabit rapor üretim iskeleti)
    def rapor_uret(self, hasta: Hasta) -> List[str]:
        satirlar: List[str] = []
        satirlar.append(self.baslik_olustur(hasta))
        satirlar.extend(self.hasta_bilgisi_yaz(hasta))
        satirlar.extend(self.klinik_detay_yaz(hasta))
        satirlar.append(self.maliyet_ozeti_yaz(hasta))

        alt_bilgi = self.alt_bilgi_ekle(hasta)
        if alt_bilgi:
            satirlar.append(alt_bilgi)
        return satirlar

    def hasta_bilgisi_yaz(self, hasta: Hasta) -> List[str]:
        return [
            f"Hasta: {hasta.ad} (Yas: {hasta.yas})",
            f"Tani: {hasta.tani} | Sorumlu Doktor: {hasta.doktor} | Durum: {hasta.durum.ad()}",
        ]

    @abstractmethod
    def baslik_olustur(self, hasta: Hasta) -> str:
        pass

    @abstractmethod
    def klinik_detay_yaz(self, hasta: Hasta) -> List[str]:
        pass

    @abstractmethod
    def maliyet_ozeti_yaz(self, hasta: Hasta) -> str:
        pass

    # kalıp: template method - rol: hook (isteğe bağlı genişletme kancası)
    def alt_bilgi_ekle(self, hasta: Hasta) -> str:
        return ""


# kalıp: template method - rol: concreteclass (somut rapor - taburcu epikriz)
class TaburcuEpikrizRaporu(KlinikRaporSablonu):
    def baslik_olustur(self, hasta: Hasta) -> str:
        return f"=== TABURCU EPIKRIZ RAPORU ({hasta.ad}) ==="

    def klinik_detay_yaz(self, hasta: Hasta) -> List[str]:
        detaylar: List[str] = [f"Bakim Plani: {hasta.bakim.aciklama()} ({hasta.gun} gun)"]
        if hasta.tetkikler:
            detaylar.append("Yapilan Tetkikler:")
            for tetkik in hasta.tetkikler:
                detaylar.append(f"  - {tetkik.ozet()}")
        else:
            detaylar.append("Yapilan Tetkikler: Yok")
        return detaylar

    def maliyet_ozeti_yaz(self, hasta: Hasta) -> str:
        bakim_tutar = hasta.bakim.gunluk_ucret() * hasta.gun
        tetkik_tutar = sum(t.ucret() for t in hasta.tetkikler)
        return (
            f"Maliyet Dokumu -> Bakim: {bakim_tutar:.0f} TL + Tetkik: {tetkik_tutar:.0f} TL "
            f"= Toplam: {hasta.toplam_ucret():.0f} TL"
        )

    def alt_bilgi_ekle(self, hasta: Hasta) -> str:
        return f"Onay: {hasta.doktor} - 7 gun icinde poliklinik kontrolu onerilir."


# kalıp: template method - rol: concreteclass (somut rapor - yoğun bakım takip)
class YogunBakimTakipRaporu(KlinikRaporSablonu):
    def baslik_olustur(self, hasta: Hasta) -> str:
        return f"=== YOGUN BAKIM TAKIP RAPORU ({hasta.ad}) ==="

    def klinik_detay_yaz(self, hasta: Hasta) -> List[str]:
        detaylar: List[str] = [f"Aktif Bakim: {hasta.bakim.aciklama()}"]
        if hasta.monitor.son_bildirimler:
            detaylar.append(f"Son Vital Alarm Sayisi: {len(hasta.monitor.son_bildirimler)}")
            detaylar.append(f"Son Alarm: {hasta.monitor.son_bildirimler[0].strip()}")
        else:
            detaylar.append("Son Vital Alarm: Yok (Stabil)")
        return detaylar

    def maliyet_ozeti_yaz(self, hasta: Hasta) -> str:
        return f"Gunluk Bakim Maliyeti: {hasta.bakim.gunluk_ucret():.0f} TL/gun"

    def alt_bilgi_ekle(self, hasta: Hasta) -> str:
        return "Not: Vital bulgular saatlik izlenmeye devam edilmelidir."


# kalıp: template method - rol: concreteclass (somut rapor - kısa maliyet özeti)
class MaliyetOzetRaporu(KlinikRaporSablonu):
    def baslik_olustur(self, hasta: Hasta) -> str:
        return f"=== MALIYET OZET RAPORU ({hasta.ad}) ==="

    def klinik_detay_yaz(self, hasta: Hasta) -> List[str]:
        return [
            f"Yatis Suresi: {hasta.gun} gun | Tetkik Sayisi: {len(hasta.tetkikler)}",
        ]

    def maliyet_ozeti_yaz(self, hasta: Hasta) -> str:
        return f"Genel Toplam: {hasta.toplam_ucret():.0f} TL"
