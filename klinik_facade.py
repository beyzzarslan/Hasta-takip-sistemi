from typing import Any, Dict, List, Optional, Tuple

from bakim_decorator import Bakim, OzelDiyet, OzelHemsire, Refakatci, StandartYatis, TelemetriEkg
from cihaz_adapter import VitalSensor
from hasta_context import Hasta
from klinik_composite import BirimGrup, KlinikBirim, Yatak
from komut_command import (
    BakimEkleKomutu,
    DurumDegistirKomutu,
    KlinikKomutYoneticisi,
    TetkikIsteKomutu,
)
from rapor_template import (
    KlinikRaporSablonu,
    MaliyetOzetRaporu,
    TaburcuEpikrizRaporu,
    YogunBakimTakipRaporu,
)
from tetkik_factory import KanTahliliFactory, PoliklinikMuayeneFactory, RadyolojiFactory, TetkikFactory
from vital_observer import AcilBirimGozlemci, DoktorGozlemci, HemsireGozlemci


# kalıp: facade - rol: facade (tüm klinik alt sistemlerini tek arayüzde toplayan cephe sınıfı)
class KlinikYonetimFacade:
    def __init__(self, hastane: BirimGrup, komut_yoneticisi: Optional[KlinikKomutYoneticisi] = None) -> None:
        self.hastane: BirimGrup = hastane
        self.komut_yoneticisi: KlinikKomutYoneticisi = komut_yoneticisi or KlinikKomutYoneticisi()
        self.hastalar: List[Hasta] = []
        self._fabrikalar: Dict[str, TetkikFactory] = {
            "kan": KanTahliliFactory(),
            "radyoloji": RadyolojiFactory(),
            "muayene": PoliklinikMuayeneFactory(),
        }
        self._rapor_sablonlari: Dict[str, KlinikRaporSablonu] = {
            "epikriz": TaburcuEpikrizRaporu(),
            "yogun_bakim": YogunBakimTakipRaporu(),
            "maliyet": MaliyetOzetRaporu(),
        }

    def _bos_yatak_bul(self, birim: KlinikBirim) -> Optional[Yatak]:
        if isinstance(birim, Yatak):
            return None if birim.dolu_mu() else birim
        if isinstance(birim, BirimGrup):
            for alt in birim.altlar:
                bulunan = self._bos_yatak_bul(alt)
                if bulunan is not None:
                    return bulunan
        return None

    def _bakim_plani_olustur(self, hizmetler: List[str]) -> Bakim:
        plan: Bakim = StandartYatis()
        for hizmet in hizmetler:
            anahtar = hizmet.strip().lower()
            if anahtar == "refakatci":
                plan = Refakatci(plan)
            elif anahtar == "ozel_hemsire":
                plan = OzelHemsire(plan)
            elif anahtar == "telemetri":
                plan = TelemetriEkg(plan)
            elif anahtar == "ozel_diyet":
                plan = OzelDiyet(plan)
        return plan

    def hasta_kabul_et(
        self,
        ad: str,
        yas: int,
        tani: str,
        doktor: str,
        hemsire: str,
        gun: int = 1,
        ek_hizmetler: Optional[List[str]] = None,
        baslangic_tetkikleri: Optional[List[Tuple[str, Dict[str, Any]]]] = None,
    ) -> Tuple[Optional[Hasta], List[str]]:
        """
        tek çağrıda boş yatak bulur, hastayı yatırır, gözlemcileri bağlar,
        bakım planını oluşturur ve başlangıç tetkiklerini komut yöneticisiyle ister.
        """
        adimlar: List[str] = []
        bos_yatak = self._bos_yatak_bul(self.hastane)
        if bos_yatak is None:
            return None, ["Hata: Hastanede bos yatak bulunamadi!"]

        hasta = Hasta(ad=ad, yas=yas, tani=tani, doktor=doktor, gun=gun)
        _, yatak_mesaj = bos_yatak.hasta_yatir(hasta)
        adimlar.append(yatak_mesaj)

        # standart alarm gözlemcilerini bağla (observer alt sistemi)
        hasta.monitor.ekle(DoktorGozlemci(doktor))
        hasta.monitor.ekle(HemsireGozlemci(hemsire))
        hasta.monitor.ekle(AcilBirimGozlemci())
        adimlar.append(f"Alarm ekibi baglandi: {doktor}, {hemsire}, Acil Birim")

        # ek bakım hizmetlerini uygula (decorator + command alt sistemi)
        if ek_hizmetler:
            yeni_plan = self._bakim_plani_olustur(ek_hizmetler)
            _, bakim_mesaj = self.komut_yoneticisi.uygula(BakimEkleKomutu(hasta, yeni_plan))
            adimlar.append(bakim_mesaj)

        # başlangıç tetkiklerini iste (factory method + command alt sistemi)
        if baslangic_tetkikleri:
            for tur, parametreler in baslangic_tetkikleri:
                fabrika = self._fabrikalar.get(tur.strip().lower())
                if fabrika is not None:
                    _, tetkik_mesaj = self.komut_yoneticisi.uygula(
                        TetkikIsteKomutu(hasta, fabrika, **parametreler)
                    )
                    adimlar.append(tetkik_mesaj)

        self.hastalar.append(hasta)
        return hasta, adimlar

    def harici_cihazla_olcum_yap(self, hasta: Hasta, sensor: VitalSensor) -> List[str]:
        """adapter ve observer alt sistemlerini birleştirerek harici cihazdan ölçüm aktarır."""
        return sensor.monitore_aktar(hasta.monitor)

    def taburcu_sureci_baslat(self, hasta: Hasta, doktor_onayi: bool = True) -> Tuple[bool, List[str]]:
        """hastayı gerekirse müşahedeye geçirip doktor onayıyla taburcu eder."""
        adimlar: List[str] = []
        if hasta.durum.ad() == "Yogun Bakimda":
            ok, mesaj = self.komut_yoneticisi.uygula(DurumDegistirKomutu(hasta, "musahede"))
            adimlar.append(mesaj)
            if not ok:
                return False, adimlar

        basarili, taburcu_mesaj = self.komut_yoneticisi.uygula(
            DurumDegistirKomutu(hasta, "taburcu", doktor_onayi=doktor_onayi)
        )
        adimlar.append(taburcu_mesaj)
        return basarili, adimlar

    def son_islemi_geri_al(self) -> Tuple[bool, str]:
        return self.komut_yoneticisi.son_islemi_geri_al()

    def klinik_ozet_al(self) -> List[str]:
        return self.hastane.rapor_satirlari()

    def rapor_olustur(self, hasta: Hasta, rapor_turu: str = "epikriz") -> List[str]:
        """template method şablonlarını kullanarak istenen türde klinik rapor üretir."""
        sablon = self._rapor_sablonlari.get(rapor_turu.strip().lower())
        if sablon is None:
            return [f"Hata: Gecersiz rapor turu ({rapor_turu})."]
        return sablon.rapor_uret(hasta)
