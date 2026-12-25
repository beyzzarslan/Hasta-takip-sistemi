import unittest

from bakim_decorator import OzelDiyet, OzelHemsire, Refakatci, StandartYatis, TelemetriEkg
from cihaz_adapter import (
    BluetoothSensorAdapter,
    EskiMonitorAdapter,
    EskiMonitorCihazi,
    HariciBluetoothSensor,
)
from degisiklikler import FizikTedavi, IzoleYogunBakim, MobilBildirim, MrFactory, StabilGozlem
from hasta_context import Hasta
from klinik_composite import BirimGrup, Yatak
from klinik_facade import KlinikYonetimFacade
from komut_command import (
    BakimEkleKomutu,
    DurumDegistirKomutu,
    KlinikKomutYoneticisi,
    TetkikIsteKomutu,
)
from rapor_template import MaliyetOzetRaporu, TaburcuEpikrizRaporu, YogunBakimTakipRaporu
from tetkik_factory import KanTahliliFactory, PoliklinikMuayeneFactory, RadyolojiFactory
from vital_observer import AcilBirimGozlemci, DoktorGozlemci, HemsireGozlemci


class TestTasarimKaliplari(unittest.TestCase):
    def setUp(self) -> None:
        self.hasta = Hasta("Ahmet Yilmaz", 60, "Aritmi", "Dr. Selim Kaya", gun=2)

    # 1. factory method testleri
    def test_factory_method_tetkikler(self) -> None:
        kan_f = KanTahliliFactory()
        rad_f = RadyolojiFactory()
        mua_f = PoliklinikMuayeneFactory()

        kan = kan_f.kayit_ac(self.hasta.ad, self.hasta.doktor, testler=["Hemogram", "Glukoz"], ac_mi=True)
        self.assertIsNotNone(kan)
        assert kan is not None
        self.assertEqual(kan.ucret(), 200.0)

        # tok karnına glukoz ön hazırlık kontrolünden geçmemeli
        hatali_kan = kan_f.kayit_ac(self.hasta.ad, self.hasta.doktor, testler=["Glukoz"], ac_mi=False)
        self.assertIsNone(hatali_kan)

        rad = rad_f.kayit_ac(self.hasta.ad, self.hasta.doktor, bolge="Akciger", kontrast=True)
        self.assertIsNotNone(rad)
        assert rad is not None
        self.assertEqual(rad.ucret(), 900.0)

        mua = mua_f.kayit_ac(self.hasta.ad, self.hasta.doktor, bolum="Dahiliye", sikayet="Kontrol")
        self.assertIsNotNone(mua)
        assert mua is not None
        self.assertEqual(mua.ucret(), 500.0)

    # 2. decorator testleri
    def test_decorator_ek_bakim_hizmetleri(self) -> None:
        bakim = StandartYatis(1000.0)
        self.assertEqual(bakim.gunluk_ucret(), 1000.0)

        zengin = OzelDiyet(OzelHemsire(TelemetriEkg(Refakatci(bakim))), "Diyabetik")
        self.assertEqual(zengin.gunluk_ucret(), 1000.0 + 300.0 + 500.0 + 800.0 + 250.0)
        self.assertIn("Refakatci", zengin.aciklama())
        self.assertIn("Telemetrik EKG", zengin.aciklama())
        self.assertIn("Ozel Hemsire", zengin.aciklama())
        self.assertIn("Diyabetik", zengin.aciklama())

    # 3. composite testleri
    def test_composite_hiyerarsi_ve_hesaplamalar(self) -> None:
        hastane = BirimGrup("Merkez", "Hastane")
        bolum = BirimGrup("Kardiyoloji", "Bolum")
        oda = BirimGrup("Oda 101", "Oda")
        y1 = Yatak("101-A")
        y2 = Yatak("101-B")

        y1.hasta_yatir(self.hasta)
        oda.ekle(y1)
        oda.ekle(y2)
        bolum.ekle(oda)
        hastane.ekle(bolum)

        self.assertEqual(hastane.yatak_sayisi(), 2)
        self.assertEqual(hastane.dolu_sayisi(), 1)
        self.assertEqual(hastane.bos_sayisi(), 1)
        self.assertAlmostEqual(hastane.doluluk(), 50.0)
        self.assertEqual(hastane.toplam_ucret(), 2000.0)

        # taburcu olunca yatak polimorfik olarak boş sayılmalı
        self.hasta.taburcu_et(doktor_onayi=True)
        self.assertFalse(y1.dolu_mu())
        self.assertEqual(hastane.dolu_sayisi(), 0)

    # 4. observer testleri
    def test_observer_vital_alarm_ve_bildirimler(self) -> None:
        dr = DoktorGozlemci("Dr. Selim")
        hem = HemsireGozlemci("Hemsire Ayse")
        acil = AcilBirimGozlemci()

        self.hasta.monitor.ekle(dr)
        self.hasta.monitor.ekle(hem)
        self.hasta.monitor.ekle(acil)

        # normal ölçümde gözlemcilere uyarı gitmemeli
        normal_cikti = self.hasta.monitor.olcum_gir(80, 120, 97)
        self.assertTrue(normal_cikti[0].startswith("[NORMAL]"))
        self.assertEqual(len(dr.bildirimler), 0)

        # kritik ölçümde tüm gözlemciler uyarılmalı
        alarm_cikti = self.hasta.monitor.olcum_gir(145, 175, 83)
        self.assertTrue(alarm_cikti[0].startswith("[ALARM]"))
        self.assertEqual(len(dr.bildirimler), 1)
        self.assertEqual(len(hem.bildirimler), 1)
        self.assertIn("Mavi Kod", acil.bildirimler[0])

        # geçersiz ölçüm hata fırlatmalı
        with self.assertRaises(ValueError):
            self.hasta.monitor.olcum_gir(-5, 120, 95)

    # 5. state testleri
    def test_state_gecis_ve_tibbi_kurallar(self) -> None:
        kan_f = KanTahliliFactory()

        # yoğun bakımdan doğrudan taburcu engeli
        basarili, _ = self.hasta.yogun_bakima_al()
        self.assertTrue(basarili)
        self.assertEqual(self.hasta.durum.ad(), "Yogun Bakimda")

        basarili, _ = self.hasta.taburcu_et(doktor_onayi=True)
        self.assertFalse(basarili)
        self.assertEqual(self.hasta.durum.ad(), "Yogun Bakimda")

        # müşahedeye alınıp onaysız taburcu denenmesi
        self.hasta.musahedeye_al()
        basarili, _ = self.hasta.taburcu_et(doktor_onayi=False)
        self.assertFalse(basarili)

        # doktor onayı ile taburcu
        basarili, _ = self.hasta.taburcu_et(doktor_onayi=True)
        self.assertTrue(basarili)
        self.assertFalse(self.hasta.aktif_mi())

        # taburcu hastaya tetkik eklenememeli
        basarili, _ = self.hasta.tetkik_iste(kan_f, testler=["CRP"], ac_mi=True)
        self.assertFalse(basarili)
        self.assertEqual(len(self.hasta.tetkikler), 0)

    # 6. command testleri (uygula, geri al / undo ve log)
    def test_command_uygula_ve_geri_al(self) -> None:
        yonetici = KlinikKomutYoneticisi()
        kan_f = KanTahliliFactory()

        # tetkik komutu + geri alma
        basarili, _ = yonetici.uygula(TetkikIsteKomutu(self.hasta, kan_f, testler=["Hemogram"], ac_mi=True))
        self.assertTrue(basarili)
        self.assertEqual(len(self.hasta.tetkikler), 1)

        geri_ok, _ = yonetici.son_islemi_geri_al()
        self.assertTrue(geri_ok)
        self.assertEqual(len(self.hasta.tetkikler), 0)

        # bakım ekleme komutu + geri alma
        eski_ucret = self.hasta.bakim.gunluk_ucret()
        yonetici.uygula(BakimEkleKomutu(self.hasta, Refakatci(self.hasta.bakim)))
        self.assertEqual(self.hasta.bakim.gunluk_ucret(), eski_ucret + 300.0)
        yonetici.son_islemi_geri_al()
        self.assertEqual(self.hasta.bakim.gunluk_ucret(), eski_ucret)

        # durum değiştirme komutu + geri alma
        yonetici.uygula(DurumDegistirKomutu(self.hasta, "musahede"))
        self.assertEqual(self.hasta.durum.ad(), "Musahedede")
        yonetici.son_islemi_geri_al()
        self.assertEqual(self.hasta.durum.ad(), "Kabul Edildi")
        self.assertGreaterEqual(len(yonetici.loglar), 6)

    # 7. adapter testleri (eski cihaz + bluetooth sensör)
    def test_adapter_harici_cihazlar(self) -> None:
        dr = DoktorGozlemci("Dr. Selim")
        self.hasta.monitor.ekle(dr)

        # eski monitör: "168/100" -> 168, 0.86 -> 86
        eski = EskiMonitorCihazi(hr=135, bp="168/100", spo2_oran=0.86)
        eski_adapter = EskiMonitorAdapter(eski)
        self.assertEqual(eski_adapter.olcum_oku(), (135, 168, 86))

        cikti = eski_adapter.monitore_aktar(self.hasta.monitor)
        self.assertTrue(cikti[0].startswith("[ALARM]"))
        self.assertEqual(len(dr.bildirimler), 1)

        # bluetooth sensör: metin paketi ayrıştırma
        bt = HariciBluetoothSensor("NABIZ=82;TANSIYON=118;OKSIJEN=98")
        bt_adapter = BluetoothSensorAdapter(bt)
        self.assertEqual(bt_adapter.olcum_oku(), (82, 118, 98))

        cikti_bt = bt_adapter.monitore_aktar(self.hasta.monitor)
        self.assertTrue(cikti_bt[0].startswith("[NORMAL]"))

    # 8. facade testleri
    def test_facade_hasta_kabul_olcum_ve_taburcu(self) -> None:
        hastane = BirimGrup("Test Hastanesi", "Hastane")
        oda = BirimGrup("Oda 1", "Oda")
        oda.ekle(Yatak("1-A"))
        hastane.ekle(oda)

        facade = KlinikYonetimFacade(hastane)
        hasta, adimlar = facade.hasta_kabul_et(
            ad="Caner Aydin",
            yas=55,
            tani="Pnomoni",
            doktor="Dr. Murat",
            hemsire="Hemsire Selin",
            gun=2,
            ek_hizmetler=["refakatci", "ozel_diyet"],
            baslangic_tetkikleri=[("kan", {"testler": ["Hemogram", "CRP"], "ac_mi": True})],
        )
        self.assertIsNotNone(hasta)
        assert hasta is not None
        self.assertEqual(len(hasta.tetkikler), 1)
        self.assertEqual(hasta.bakim.gunluk_ucret(), 1000.0 + 300.0 + 250.0)
        self.assertEqual(hastane.dolu_sayisi(), 1)
        self.assertGreaterEqual(len(adimlar), 4)

        # boş yatak kalmadığında yeni hasta kabul edilmemeli
        ikinci, hata_adim = facade.hasta_kabul_et(
            ad="Dolu Test", yas=30, tani="Test", doktor="Dr. X", hemsire="H. Y"
        )
        self.assertIsNone(ikinci)
        self.assertIn("bos yatak", hata_adim[0].lower())

        # harici cihaz ölçümü (adapter + observer)
        cikti = facade.harici_cihazla_olcum_yap(
            hasta, BluetoothSensorAdapter(HariciBluetoothSensor("NABIZ=140;TANSIYON=170;OKSIJEN=86"))
        )
        self.assertTrue(cikti[0].startswith("[ALARM]"))

        # yoğun bakımdan facade ile tek adımda taburcu süreci
        hasta.yogun_bakima_al()
        basarili, taburcu_adimlari = facade.taburcu_sureci_baslat(hasta, doktor_onayi=True)
        self.assertTrue(basarili)
        self.assertFalse(hasta.aktif_mi())
        self.assertEqual(len(taburcu_adimlari), 2)

    # 9. template method testleri
    def test_template_method_raporlar(self) -> None:
        kan_f = KanTahliliFactory()
        self.hasta.tetkik_iste(kan_f, testler=["Hemogram", "CRP"], ac_mi=True)
        dr = DoktorGozlemci("Dr. Selim")
        self.hasta.monitor.ekle(dr)
        self.hasta.monitor.olcum_gir(145, 175, 84)

        # taburcu epikriz raporu (hook dolu)
        epikriz = TaburcuEpikrizRaporu().rapor_uret(self.hasta)
        self.assertIn("TABURCU EPIKRIZ RAPORU", epikriz[0])
        self.assertTrue(any("Kan Tahlili" in s for s in epikriz))
        self.assertTrue(any("poliklinik kontrolu" in s for s in epikriz))

        # yoğun bakım takip raporu (son alarm bilgisi ve hook)
        ybu = YogunBakimTakipRaporu().rapor_uret(self.hasta)
        self.assertIn("YOGUN BAKIM TAKIP RAPORU", ybu[0])
        self.assertTrue(any("Son Vital Alarm Sayisi: 1" in s for s in ybu))
        self.assertTrue(any("saatlik izlenmeye" in s for s in ybu))

        # maliyet özet raporu (hook boş olduğu için daha kısa)
        maliyet = MaliyetOzetRaporu().rapor_uret(self.hasta)
        self.assertIn("MALIYET OZET RAPORU", maliyet[0])
        self.assertEqual(len(maliyet), 5)

        # facade üzerinden rapor üretimi ve geçersiz tür kontrolü
        facade = KlinikYonetimFacade(BirimGrup("Test", "Hastane"))
        facade_rapor = facade.rapor_olustur(self.hasta, "epikriz")
        self.assertEqual(facade_rapor, epikriz)
        hata = facade.rapor_olustur(self.hasta, "bilinmeyen")
        self.assertIn("Gecersiz rapor turu", hata[0])

    # 10. değişikliğe uyum (ocp) uzantıları testleri
    def test_degisiklikler_ocp_uzantilari(self) -> None:
        # mr tetkik
        ok, _ = self.hasta.tetkik_iste(MrFactory(), bolge="Beyin")
        self.assertTrue(ok)
        self.assertEqual(self.hasta.tetkikler[-1].ucret(), 1500.0)

        # mobil bildirim
        mobil = MobilBildirim("Dr. Telefon")
        self.hasta.monitor.ekle(mobil)
        self.hasta.monitor.olcum_gir(130, 120, 95)
        self.assertEqual(len(mobil.bildirimler), 1)

        # fizik tedavi
        yeni_bakim = FizikTedavi(self.hasta.bakim)
        self.assertEqual(yeni_bakim.gunluk_ucret(), 1400.0)

        # izole yoğun bakım ek maliyeti
        izole = IzoleYogunBakim("Izole-1", ek_ucret=750.0)
        yatak = Yatak("I-1")
        yatak.hasta_yatir(self.hasta)
        izole.ekle(yatak)
        self.assertEqual(izole.toplam_ucret(), self.hasta.toplam_ucret() + 750.0)

        # 24 saat stabil kalınca otomatik taburcu
        stabil = StabilGozlem()
        self.hasta.durum = stabil
        stabil.saat_ekle(self.hasta, 12)
        self.assertTrue(self.hasta.aktif_mi())
        stabil.saat_ekle(self.hasta, 12)
        self.assertFalse(self.hasta.aktif_mi())


if __name__ == "__main__":
    unittest.main()
