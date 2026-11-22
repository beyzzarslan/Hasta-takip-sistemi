from abc import ABC, abstractmethod


# kalıp: observer - rol: observer (soyut gözlemci)
class AlarmGozlemci(ABC):
    @abstractmethod
    def uyar(self, hasta_adi, nabiz, tansiyon, oksijen, mesaj):
        pass


# kalıp: observer - rol: subject (soyut özne)
class VitalKonu(ABC):
    @abstractmethod
    def ekle(self, gozlemci):
        pass

    @abstractmethod
    def cikar(self, gozlemci):
        pass

    @abstractmethod
    def bildir(self, nabiz, tansiyon, oksijen, mesaj):
        pass


# kalıp: observer - rol: concretesubject (somut özne)
class VitalMonitor(VitalKonu):
    def __init__(self, hasta_adi):
        self.hasta_adi = hasta_adi
        self.gozlemciler = []

    def ekle(self, gozlemci):
        if gozlemci not in self.gozlemciler:
            self.gozlemciler.append(gozlemci)

    def cikar(self, gozlemci):
        if gozlemci in self.gozlemciler:
            self.gozlemciler.remove(gozlemci)

    def bildir(self, nabiz, tansiyon, oksijen, mesaj):
        for g in self.gozlemciler:
            g.uyar(self.hasta_adi, nabiz, tansiyon, oksijen, mesaj)

    def olcum_gir(self, nabiz, tansiyon, oksijen):
        uyarilar = []
        if nabiz < 50 or nabiz > 120:
            uyarilar.append(f"Nabiz kritik ({nabiz})")
        if tansiyon > 160 or tansiyon < 85:
            uyarilar.append(f"Tansiyon kritik ({tansiyon})")
        if oksijen < 90:
            uyarilar.append(f"Oksijen dusuk (%{oksijen})")

        if len(uyarilar) > 0:
            mesaj = ", ".join(uyarilar)
            print(f"\n[ALARM] {self.hasta_adi}: {mesaj}")
            self.bildir(nabiz, tansiyon, oksijen, mesaj)
        else:
            print(f"[NORMAL] {self.hasta_adi} -> Nabiz: {nabiz}, Tansiyon: {tansiyon}, SpO2: %{oksijen}")


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class DoktorGozlemci(AlarmGozlemci):
    def __init__(self, ad):
        self.ad = ad

    def uyar(self, hasta_adi, nabiz, tansiyon, oksijen, mesaj):
        print(f"  -> Doktor ({self.ad}) uyarildi: {hasta_adi} - {mesaj}")


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class HemsireGozlemci(AlarmGozlemci):
    def __init__(self, ad):
        self.ad = ad

    def uyar(self, hasta_adi, nabiz, tansiyon, oksijen, mesaj):
        print(f"  -> Hemsire ({self.ad}) uyarildi: {hasta_adi} odasina bakilmali! ({mesaj})")


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class AcilBirimGozlemci(AlarmGozlemci):
    def uyar(self, hasta_adi, nabiz, tansiyon, oksijen, mesaj):
        if oksijen < 85 or nabiz > 140:
            print(f"  -> ACIL CAGRI (Mavi Kod): {hasta_adi} icin ekip yonlendirildi!")
        else:
            print(f"  -> Acil Birim kaydi alindi: {hasta_adi} ({mesaj})")
