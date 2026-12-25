from typing import List, Tuple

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
from tetkik_factory import KanTahliliFactory, PoliklinikMuayeneFactory, RadyolojiFactory
from vital_observer import AcilBirimGozlemci, DoktorGozlemci, HemsireGozlemci


def yazdir_rapor(birim: BirimGrup) -> None:
    for satir in birim.rapor_satirlari():
        print(satir)


def hastane_kur() -> Tuple[BirimGrup, List[Hasta]]:
    # composite: hastane -> bölüm -> oda -> yatak
    hastane = BirimGrup("Merkez Hastanesi", "Hastane")

    kardiyoloji = BirimGrup("Kardiyoloji", "Bolum")
    dahiliye = BirimGrup("Dahiliye", "Bolum")

    oda1 = BirimGrup("Oda 101", "Oda")
    oda2 = BirimGrup("Oda 201", "Oda")

    y1 = Yatak("101-A")
    y2 = Yatak("101-B")
    y3 = Yatak("201-A")
    y4 = Yatak("201-B")

    oda1.ekle(y1)
    oda1.ekle(y2)
    oda2.ekle(y3)
    oda2.ekle(y4)

    kardiyoloji.ekle(oda1)
    dahiliye.ekle(oda2)

    hastane.ekle(kardiyoloji)
    hastane.ekle(dahiliye)

    h1 = Hasta("Ahmet Yilmaz", 60, "Aritmi", "Dr. Selim Kaya", gun=3)
    h2 = Hasta("Zeynep Demir", 48, "Hipertansiyon", "Dr. Elif Celik", gun=2)

    y1.hasta_yatir(h1)
    y3.hasta_yatir(h2)

    return hastane, [h1, h2]


def demo_calistir() -> Tuple[BirimGrup, List[Hasta], KlinikKomutYoneticisi, KlinikYonetimFacade]:
    hastane, hastalar = hastane_kur()
    ahmet, zeynep = hastalar[0], hastalar[1]
    komut_yoneticisi = KlinikKomutYoneticisi()
    facade = KlinikYonetimFacade(hastane, komut_yoneticisi)

    print("\n--- 1. COMPOSITE: Hastane Hiyerarsisi ---")
    yazdir_rapor(hastane)

    print("\n--- 2. DECORATOR: Ek Bakim Hizmetleri ---")
    bakim1 = OzelDiyet(OzelHemsire(TelemetriEkg(StandartYatis())), "Tuzsuz")
    print(komut_yoneticisi.uygula(BakimEkleKomutu(ahmet, bakim1))[1])

    bakim2 = Refakatci(StandartYatis())
    print(komut_yoneticisi.uygula(BakimEkleKomutu(zeynep, bakim2))[1])

    print("\n--- 3. FACTORY METHOD: Tetkik Kayitlari ---")
    kan_f = KanTahliliFactory()
    rad_f = RadyolojiFactory()
    mua_f = PoliklinikMuayeneFactory()

    print(komut_yoneticisi.uygula(TetkikIsteKomutu(ahmet, kan_f, testler=["Hemogram", "Glukoz"], ac_mi=True))[1])
    print(komut_yoneticisi.uygula(TetkikIsteKomutu(ahmet, rad_f, bolge="Akciger", kontrast=True))[1])
    print(komut_yoneticisi.uygula(TetkikIsteKomutu(zeynep, mua_f, bolum="Dahiliye", sikayet="Bas agrisi"))[1])

    print("\n--- 4. OBSERVER: Vital Bulgu ve Alarm ---")
    ahmet.monitor.ekle(DoktorGozlemci("Dr. Selim Kaya"))
    ahmet.monitor.ekle(HemsireGozlemci("Hemsire Ayse"))
    ahmet.monitor.ekle(AcilBirimGozlemci())

    for satir in ahmet.monitor.olcum_gir(nabiz=80, tansiyon=120, oksijen=97):
        print(satir)
    print()
    for satir in ahmet.monitor.olcum_gir(nabiz=145, tansiyon=175, oksijen=83):
        print(satir)

    print("\n--- 5. STATE: Hasta Durum Gecisleri ve Kurallar ---")
    print(komut_yoneticisi.uygula(DurumDegistirKomutu(ahmet, "yogun_bakim"))[1])
    # yoğun bakımdan direkt taburcu engeli
    print(komut_yoneticisi.uygula(DurumDegistirKomutu(ahmet, "taburcu", doktor_onayi=True))[1])
    print(komut_yoneticisi.uygula(DurumDegistirKomutu(ahmet, "musahede"))[1])

    print(komut_yoneticisi.uygula(DurumDegistirKomutu(zeynep, "musahede"))[1])
    # onaysız taburcu engeli
    print(komut_yoneticisi.uygula(DurumDegistirKomutu(zeynep, "taburcu", doktor_onayi=False))[1])
    print(komut_yoneticisi.uygula(DurumDegistirKomutu(zeynep, "taburcu", doktor_onayi=True))[1])
    # taburcu sonrası tetkik engeli
    print(komut_yoneticisi.uygula(TetkikIsteKomutu(zeynep, kan_f, testler=["CRP"], ac_mi=True))[1])

    print("\n--- 6. COMMAND: Klinik Komut Geri Alma (Undo) ve Islem Loglari ---")
    print(komut_yoneticisi.uygula(TetkikIsteKomutu(ahmet, kan_f, testler=["Yanlis Test"], ac_mi=True))[1])
    print(komut_yoneticisi.son_islemi_geri_al()[1])
    print(f"Toplam kayitli komut log sayisi: {len(komut_yoneticisi.loglar)}")

    print("\n--- 7. ADAPTER: Harici Cihazlarin Vital Monitore Uyarlanmasi ---")
    eski_cihaz = EskiMonitorCihazi(hr=135, bp="168/100", spo2_oran=0.86)
    eski_adapter = EskiMonitorAdapter(eski_cihaz)
    for satir in eski_adapter.monitore_aktar(ahmet.monitor):
        print(satir)

    bt_sensor = HariciBluetoothSensor("NABIZ=84;TANSIYON=118;OKSIJEN=98")
    bt_adapter = BluetoothSensorAdapter(bt_sensor)
    for satir in bt_adapter.monitore_aktar(ahmet.monitor):
        print(satir)

    print("\n--- 8. FACADE: Tek Arayuzle Hasta Kabul, Olcum ve Taburcu ---")
    yeni_hasta, kabul_adimlari = facade.hasta_kabul_et(
        ad="Caner Aydin",
        yas=55,
        tani="Pnomoni",
        doktor="Dr. Murat Arslan",
        hemsire="Hemsire Selin",
        gun=2,
        ek_hizmetler=["refakatci", "ozel_diyet"],
        baslangic_tetkikleri=[
            ("kan", {"testler": ["Hemogram", "CRP"], "ac_mi": True}),
            ("radyoloji", {"bolge": "Akciger", "kontrast": False}),
        ],
    )
    for adim in kabul_adimlari:
        print(" ", adim)

    if yeni_hasta is not None:
        hastalar.append(yeni_hasta)
        for satir in facade.harici_cihazla_olcum_yap(
            yeni_hasta, BluetoothSensorAdapter(HariciBluetoothSensor("NABIZ=88;TANSIYON=124;OKSIJEN=96"))
        ):
            print(" ", satir)
        _, taburcu_adimlari = facade.taburcu_sureci_baslat(yeni_hasta, doktor_onayi=True)
        for adim in taburcu_adimlari:
            print(" ", adim)

    print("\n--- 9. TEMPLATE METHOD: Sablonla Klinik Rapor Uretimi ---")
    for satir in facade.rapor_olustur(ahmet, "yogun_bakim"):
        print(" ", satir)
    print()
    for satir in facade.rapor_olustur(zeynep, "epikriz"):
        print(" ", satir)
    print()
    if yeni_hasta is not None:
        for satir in facade.rapor_olustur(yeni_hasta, "maliyet"):
            print(" ", satir)

    print("\n--- 10. DEGISIKLIGE UYUM (Yeni Siniflarla Genisletme) ---")
    # yeni tetkik (mr)
    print(komut_yoneticisi.uygula(TetkikIsteKomutu(ahmet, MrFactory(), bolge="Kalp"))[1])

    # yeni gözlemci (mobil bildirim)
    ahmet.monitor.ekle(MobilBildirim("Dr. Selim Telefon"))
    print()
    for satir in ahmet.monitor.olcum_gir(nabiz=130, tansiyon=140, oksijen=94):
        print(satir)

    # yeni ek bakım (fizik tedavi)
    print(komut_yoneticisi.uygula(BakimEkleKomutu(ahmet, FizikTedavi(ahmet.bakim)))[1])

    # yeni birim (izole yoğun bakım) ve 24 saat stabil otomatik taburcu
    izole = IzoleYogunBakim("Izole Oda 301")
    y_izole = Yatak("301-A")
    mehmet = Hasta("Mehmet Oz", 40, "Enfeksiyon", "Dr. Burak Sahin", gun=1)
    y_izole.hasta_yatir(mehmet)
    izole.ekle(y_izole)
    kardiyoloji = hastane.altlar[0]
    if isinstance(kardiyoloji, BirimGrup):
        kardiyoloji.ekle(izole)
    hastalar.append(mehmet)

    stabil = StabilGozlem()
    mehmet.durum = stabil
    print(stabil.saat_ekle(mehmet, 12)[1])
    print(stabil.saat_ekle(mehmet, 12)[1])

    print("\n--- SON DURUM RAPORU ---")
    yazdir_rapor(hastane)
    print()
    for h in hastalar:
        print(" -", h.bilgi())

    return hastane, hastalar, komut_yoneticisi, facade


def menu(
    hastane: BirimGrup,
    hastalar: List[Hasta],
    komut_yoneticisi: KlinikKomutYoneticisi,
    facade: KlinikYonetimFacade,
) -> None:
    kan_f = KanTahliliFactory()
    rad_f = RadyolojiFactory()
    mua_f = PoliklinikMuayeneFactory()
    mr_f = MrFactory()

    while True:
        print("\n=== KLINIK YONETIM MENUSU ===")
        print("1 - Hastane Durumunu Goster (Composite)")
        print("2 - Hastalari Listele")
        print("3 - Tetkik Ekle (Factory Method + Command)")
        print("4 - Ek Bakim Ekle (Decorator + Command)")
        print("5 - Vital Olcum Gir (Observer)")
        print("6 - Durum Degistir (State + Command)")
        print("7 - Son Islemi Geri Al (Command - Undo)")
        print("8 - Islem Gecmisini Goster (Command - Log)")
        print("9 - Harici Cihazdan Vital Aktar (Adapter)")
        print("10 - Hizli Hasta Kabul (Facade)")
        print("11 - Klinik Rapor Uret (Template Method)")
        print("0 - Cikis")

        secim = input("Secim: ").strip()
        if secim == "0":
            print("Cikis yapildi.")
            break
        elif secim == "1":
            yazdir_rapor(hastane)
        elif secim == "2":
            for i, h in enumerate(hastalar, 1):
                print(f"{i}. {h.bilgi()}")
        elif secim == "7":
            print(komut_yoneticisi.son_islemi_geri_al()[1])
        elif secim == "8":
            for i, log in enumerate(komut_yoneticisi.loglar, 1):
                print(f"{i}. {log}")
        elif secim == "10":
            ad = input("Hasta adi: ").strip() or "Yeni Hasta"
            tani = input("Tani: ").strip() or "Genel Takip"
            yeni_h, adimlar = facade.hasta_kabul_et(
                ad=ad,
                yas=45,
                tani=tani,
                doktor="Dr. Selim Kaya",
                hemsire="Hemsire Ayse",
                gun=1,
                ek_hizmetler=["refakatci"],
                baslangic_tetkikleri=[("kan", {"testler": ["Hemogram"], "ac_mi": True})],
            )
            for adim in adimlar:
                print(" ", adim)
            if yeni_h is not None:
                hastalar.append(yeni_h)
        elif secim in ("3", "4", "5", "6", "9", "11"):
            for i, h in enumerate(hastalar, 1):
                print(f"{i}. {h.ad} ({h.durum.ad()})")
            try:
                no = int(input("Hasta no: ")) - 1
                hasta = hastalar[no]
            except (ValueError, IndexError):
                print("Gecersiz secim!")
                continue

            if secim == "3":
                t = input("1:Kan  2:Radyoloji  3:Muayene  4:MR -> ").strip()
                if t == "1":
                    print(komut_yoneticisi.uygula(TetkikIsteKomutu(hasta, kan_f, testler=["Hemogram", "CRP"], ac_mi=True))[1])
                elif t == "2":
                    print(komut_yoneticisi.uygula(TetkikIsteKomutu(hasta, rad_f, bolge="Akciger", kontrast=False))[1])
                elif t == "3":
                    print(komut_yoneticisi.uygula(TetkikIsteKomutu(hasta, mua_f, bolum="Kardiyoloji", sikayet="Kontrol"))[1])
                elif t == "4":
                    print(komut_yoneticisi.uygula(TetkikIsteKomutu(hasta, mr_f, bolge="Beyin"))[1])
            elif secim == "4":
                b = input("1:Refakatci  2:Ozel Hemsire  3:Telemetri EKG  4:Ozel Diyet  5:Fizik Tedavi -> ").strip()
                if b == "1":
                    print(komut_yoneticisi.uygula(BakimEkleKomutu(hasta, Refakatci(hasta.bakim)))[1])
                elif b == "2":
                    print(komut_yoneticisi.uygula(BakimEkleKomutu(hasta, OzelHemsire(hasta.bakim)))[1])
                elif b == "3":
                    print(komut_yoneticisi.uygula(BakimEkleKomutu(hasta, TelemetriEkg(hasta.bakim)))[1])
                elif b == "4":
                    print(komut_yoneticisi.uygula(BakimEkleKomutu(hasta, OzelDiyet(hasta.bakim)))[1])
                elif b == "5":
                    print(komut_yoneticisi.uygula(BakimEkleKomutu(hasta, FizikTedavi(hasta.bakim)))[1])
            elif secim == "5":
                try:
                    n = int(input("Nabiz: "))
                    t = int(input("Tansiyon (buyuk): "))
                    o = int(input("Oksijen (%): "))
                    for satir in hasta.monitor.olcum_gir(n, t, o):
                        print(satir)
                except ValueError as hata:
                    print(f"Gecersiz giris: {hata}")
            elif secim == "6":
                d = input("1:Musahede  2:Yogun Bakim  3:Taburcu (Onaysiz)  4:Taburcu (Onayli) -> ").strip()
                if d == "1":
                    print(komut_yoneticisi.uygula(DurumDegistirKomutu(hasta, "musahede"))[1])
                elif d == "2":
                    print(komut_yoneticisi.uygula(DurumDegistirKomutu(hasta, "yogun_bakim"))[1])
                elif d == "3":
                    print(komut_yoneticisi.uygula(DurumDegistirKomutu(hasta, "taburcu", doktor_onayi=False))[1])
                elif d == "4":
                    print(komut_yoneticisi.uygula(DurumDegistirKomutu(hasta, "taburcu", doktor_onayi=True))[1])
            elif secim == "9":
                c = input("1:Eski Monitor Cihazi (Kritik)  2:Bluetooth Sensor (Normal) -> ").strip()
                if c == "1":
                    adapter = EskiMonitorAdapter(EskiMonitorCihazi(hr=142, bp="172/102", spo2_oran=0.84))
                    for satir in adapter.monitore_aktar(hasta.monitor):
                        print(satir)
                elif c == "2":
                    adapter = BluetoothSensorAdapter(HariciBluetoothSensor("NABIZ=76;TANSIYON=120;OKSIJEN=97"))
                    for satir in adapter.monitore_aktar(hasta.monitor):
                        print(satir)
            elif secim == "11":
                r = input("1:Taburcu Epikriz  2:Yogun Bakim Takip  3:Maliyet Ozeti -> ").strip()
                tur_map = {"1": "epikriz", "2": "yogun_bakim", "3": "maliyet"}
                tur = tur_map.get(r, "epikriz")
                for satir in facade.rapor_olustur(hasta, tur):
                    print(satir)
        else:
            print("Gecersiz secim!")


if __name__ == "__main__":
    hastane, hastalar, komut_yoneticisi, facade = demo_calistir()
    cevap = input("\nMenuyu acmak ister misiniz? (e/h): ").strip().lower()
    if cevap == "e":
        menu(hastane, hastalar, komut_yoneticisi, facade)
