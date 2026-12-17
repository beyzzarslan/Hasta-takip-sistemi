from abc import ABC, abstractmethod
from typing import List


# kalıp: observer - rol: observer (soyut gözlemci)
class AlarmGozlemci(ABC):
    def __init__(self) -> None:
        self.bildirimler: List[str] = []

    @abstractmethod
    def uyar(self, hasta_adi: str, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> str:
        pass


# kalıp: observer - rol: subject (soyut özne)
class VitalKonu(ABC):
    @abstractmethod
    def ekle(self, gozlemci: AlarmGozlemci) -> None:
        pass

    @abstractmethod
    def cikar(self, gozlemci: AlarmGozlemci) -> None:
        pass

    @abstractmethod
    def bildir(self, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> List[str]:
        pass


# kalıp: observer - rol: concretesubject (somut özne)
class VitalMonitor(VitalKonu):
    def __init__(self, hasta_adi: str) -> None:
        self.hasta_adi: str = hasta_adi
        self.gozlemciler: List[AlarmGozlemci] = []
        self.son_bildirimler: List[str] = []

    def ekle(self, gozlemci: AlarmGozlemci) -> None:
        if gozlemci not in self.gozlemciler:
            self.gozlemciler.append(gozlemci)

    def cikar(self, gozlemci: AlarmGozlemci) -> None:
        if gozlemci in self.gozlemciler:
            self.gozlemciler.remove(gozlemci)

    def bildir(self, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> List[str]:
        sonuclar: List[str] = []
        for gozlemci in self.gozlemciler:
            sonuclar.append(gozlemci.uyar(self.hasta_adi, nabiz, tansiyon, oksijen, mesaj))
        self.son_bildirimler = sonuclar
        return sonuclar

    def olcum_gir(self, nabiz: int, tansiyon: int, oksijen: int) -> List[str]:
        if nabiz <= 0 or tansiyon <= 0 or not (0 <= oksijen <= 100):
            raise ValueError("Gecersiz vital olcum degeri girildi.")

        uyarilar: List[str] = []
        if nabiz < 50 or nabiz > 120:
            uyarilar.append(f"Nabiz kritik ({nabiz})")
        if tansiyon > 160 or tansiyon < 85:
            uyarilar.append(f"Tansiyon kritik ({tansiyon})")
        if oksijen < 90:
            uyarilar.append(f"Oksijen dusuk (%{oksijen})")

        if uyarilar:
            mesaj = ", ".join(uyarilar)
            cikti = [f"[ALARM] {self.hasta_adi}: {mesaj}"]
            cikti.extend(self.bildir(nabiz, tansiyon, oksijen, mesaj))
            return cikti

        self.son_bildirimler = []
        return [f"[NORMAL] {self.hasta_adi} -> Nabiz: {nabiz}, Tansiyon: {tansiyon}, SpO2: %{oksijen}"]


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class DoktorGozlemci(AlarmGozlemci):
    def __init__(self, ad: str) -> None:
        super().__init__()
        self.ad: str = ad

    def uyar(self, hasta_adi: str, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> str:
        metin = f"  -> Doktor ({self.ad}) uyarildi: {hasta_adi} - {mesaj}"
        self.bildirimler.append(metin)
        return metin


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class HemsireGozlemci(AlarmGozlemci):
    def __init__(self, ad: str) -> None:
        super().__init__()
        self.ad: str = ad

    def uyar(self, hasta_adi: str, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> str:
        metin = f"  -> Hemsire ({self.ad}) uyarildi: {hasta_adi} odasina bakilmali! ({mesaj})"
        self.bildirimler.append(metin)
        return metin


# kalıp: observer - rol: concreteobserver (somut gözlemci)
class AcilBirimGozlemci(AlarmGozlemci):
    def uyar(self, hasta_adi: str, nabiz: int, tansiyon: int, oksijen: int, mesaj: str) -> str:
        if oksijen < 85 or nabiz > 140:
            metin = f"  -> ACIL CAGRI (Mavi Kod): {hasta_adi} icin ekip yonlendirildi!"
        else:
            metin = f"  -> Acil Birim kaydi alindi: {hasta_adi} ({mesaj})"
        self.bildirimler.append(metin)
        return metin
