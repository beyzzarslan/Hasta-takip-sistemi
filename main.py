from tetkik_factory import KanTahliliFactory, RadyolojiFactory, PoliklinikMuayeneFactory
from bakim_decorator import StandartYatis, Refakatci, OzelHemsire, TelemetriEkg, OzelDiyet
from vital_observer import DoktorGozlemci, HemsireGozlemci, AcilBirimGozlemci
from hasta_context import Hasta
from klinik_composite import BirimGrup, Yatak
from degisiklikler import (
    MrFactory,
    MobilBildirim,
    FizikTedavi,
    StabilGozlem,
    IzoleYogunBakim,
)


def hastane_kur():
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


def demo_calistir():
    hastane, hastalar = hastane_kur()
    ahmet, zeynep = hastalar[0], hastalar[1]

    print("\n--- 1. COMPOSITE: Hastane Hiyerarsisi ---")
    hastane.yazdir()

    print("\n--- 2. DECORATOR: Ek Bakim Hizmetleri ---")
    bakim1 = OzelDiyet(OzelHemsire(TelemetriEkg(StandartYatis())), "Tuzsuz")
    ahmet.bakim_guncelle(bakim1)

    bakim2 = Refakatci(StandartYatis())
    zeynep.bakim_guncelle(bakim2)

    print("\n--- 3. FACTORY METHOD: Tetkik Kayitlari ---")
    kan_f = KanTahliliFactory()
    rad_f = RadyolojiFactory()
    mua_f = PoliklinikMuayeneFactory()

    ahmet.tetkik_iste(kan_f, testler=["Hemogram", "Glukoz"], ac_mi=True)
    ahmet.tetkik_iste(rad_f, bolge="Akciger", kontrast=True)
    zeynep.tetkik_iste(mua_f, bolum="Dahiliye", sikayet="Bas agrisi")

    print("\n--- 4. OBSERVER: Vital Bulgu ve Alarm ---")
    ahmet.monitor.ekle(DoktorGozlemci("Dr. Selim Kaya"))
    ahmet.monitor.ekle(HemsireGozlemci("Hemsire Ayse"))
    ahmet.monitor.ekle(AcilBirimGozlemci())

    ahmet.monitor.olcum_gir(nabiz=80, tansiyon=120, oksijen=97)
    ahmet.monitor.olcum_gir(nabiz=145, tansiyon=175, oksijen=83)

    print("\n--- 5. STATE: Hasta Durum Gecisleri ve Kurallar ---")
    ahmet.yogun_bakima_al()
    ahmet.taburcu_et(doktor_onayi=True)  # yoğun bakımdan direkt taburcu engeli
    ahmet.musahedeye_al()

    zeynep.musahedeye_al()
    zeynep.taburcu_et(doktor_onayi=False)  # onaysız taburcu engeli
    zeynep.taburcu_et(doktor_onayi=True)
    zeynep.tetkik_iste(kan_f, testler=["CRP"], ac_mi=True)  # taburcu sonrası tetkik engeli

    print("\n--- 6. DEGISIKLIGE UYUM (Yeni Siniflarla Genisletme) ---")
    # yeni tetkik (mr)
    ahmet.tetkik_iste(MrFactory(), bolge="Kalp")

    # yeni gözlemci (mobil bildirim)
    ahmet.monitor.ekle(MobilBildirim("Dr. Selim Telefon"))
    ahmet.monitor.olcum_gir(nabiz=130, tansiyon=140, oksijen=94)

    # yeni ek bakım (fizik tedavi)
    ahmet.bakim_guncelle(FizikTedavi(ahmet.bakim))

    # yeni birim (izole yoğun bakım) ve 24 saat stabil otomatik taburcu
    izole = IzoleYogunBakim("Izole Oda 301")
    y_izole = Yatak("301-A")
    mehmet = Hasta("Mehmet Oz", 40, "Enfeksiyon", "Dr. Burak Sahin", gun=1)
    y_izole.hasta_yatir(mehmet)
    izole.ekle(y_izole)
    hastane.altlar[0].ekle(izole)
    hastalar.append(mehmet)

    stabil = StabilGozlem()
    mehmet.durum = stabil
    stabil.saat_ekle(mehmet, 12)
    stabil.saat_ekle(mehmet, 12)

    print("\n--- SON DURUM RAPORU ---")
    hastane.yazdir()
    print()
    for h in hastalar:
        print(" -", h.bilgi())

    return hastane, hastalar


def menu(hastane, hastalar):
    kan_f = KanTahliliFactory()
    rad_f = RadyolojiFactory()
    mua_f = PoliklinikMuayeneFactory()
    mr_f = MrFactory()

    while True:
        print("\n=== KLINIK YONETIM MENUSU ===")
        print("1 - Hastane Durumunu Goster (Composite)")
        print("2 - Hastalari Listele")
        print("3 - Tetkik Ekle (Factory Method)")
        print("4 - Ek Bakim Ekle (Decorator)")
        print("5 - Vital Olcum Gir (Observer)")
        print("6 - Durum Degistir (State)")
        print("0 - Cikis")

        secim = input("Secim: ").strip()
        if secim == "0":
            print("Cikis yapildi.")
            break
        elif secim == "1":
            hastane.yazdir()
        elif secim == "2":
            for i, h in enumerate(hastalar, 1):
                print(f"{i}. {h.bilgi()}")
        elif secim in ("3", "4", "5", "6"):
            for i, h in enumerate(hastalar, 1):
                print(f"{i}. {h.ad} ({h.durum.ad()})")
            try:
                no = int(input("Hasta no: ")) - 1
                hasta = hastalar[no]
            except (ValueError, IndexError):
                print("Gecersiz secim!")
                continue

            if secim == "3":
                t = input("1:Kan  2:Radyoloji  3:Muayene  4:MR -> ")
                if t == "1":
                    hasta.tetkik_iste(kan_f, testler=["Hemogram", "CRP"], ac_mi=True)
                elif t == "2":
                    hasta.tetkik_iste(rad_f, bolge="Akciger", kontrast=False)
                elif t == "3":
                    hasta.tetkik_iste(mua_f, bolum="Kardiyoloji", sikayet="Kontrol")
                elif t == "4":
                    hasta.tetkik_iste(mr_f, bolge="Beyin")
            elif secim == "4":
                b = input("1:Refakatci  2:Ozel Hemsire  3:Telemetri EKG  4:Ozel Diyet  5:Fizik Tedavi -> ")
                if b == "1":
                    hasta.bakim_guncelle(Refakatci(hasta.bakim))
                elif b == "2":
                    hasta.bakim_guncelle(OzelHemsire(hasta.bakim))
                elif b == "3":
                    hasta.bakim_guncelle(TelemetriEkg(hasta.bakim))
                elif b == "4":
                    hasta.bakim_guncelle(OzelDiyet(hasta.bakim))
                elif b == "5":
                    hasta.bakim_guncelle(FizikTedavi(hasta.bakim))
            elif secim == "5":
                try:
                    n = int(input("Nabiz: "))
                    t = int(input("Tansiyon (buyuk): "))
                    o = int(input("Oksijen (%): "))
                    hasta.monitor.olcum_gir(n, t, o)
                except ValueError:
                    print("Sayi giriniz!")
            elif secim == "6":
                d = input("1:Musahede  2:Yogun Bakim  3:Taburcu (Onaysiz)  4:Taburcu (Onayli) -> ")
                if d == "1":
                    hasta.musahedeye_al()
                elif d == "2":
                    hasta.yogun_bakima_al()
                elif d == "3":
                    hasta.taburcu_et(False)
                elif d == "4":
                    hasta.taburcu_et(True)
        else:
            print("Gecersiz secim!")


if __name__ == "__main__":
    hastane, hastalar = demo_calistir()
    cevap = input("\nMenuyu acmak ister misiniz? (e/h): ").strip().lower()
    if cevap == "e":
        menu(hastane, hastalar)
