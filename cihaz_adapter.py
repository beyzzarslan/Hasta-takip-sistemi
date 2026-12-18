from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Union

from vital_observer import VitalMonitor


# kalıp: adapter - rol: target (hedef arayüz)
class VitalSensor(ABC):
    @abstractmethod
    def olcum_oku(self) -> Tuple[int, int, int]:
        pass

    def monitore_aktar(self, monitor: VitalMonitor) -> List[str]:
        nabiz, tansiyon, oksijen = self.olcum_oku()
        return monitor.olcum_gir(nabiz, tansiyon, oksijen)


# kalıp: adapter - rol: adaptee (uyarlanan harici eski cihaz)
class EskiMonitorCihazi:
    def __init__(self, hr: int, bp: str, spo2_oran: float) -> None:
        self.hr: int = hr
        self.bp: str = bp
        self.spo2_oran: float = spo2_oran

    def ham_veri_al(self) -> Dict[str, Union[int, float, str]]:
        return {
            "hr": self.hr,
            "bp": self.bp,
            "spo2_oran": self.spo2_oran,
        }


# kalıp: adapter - rol: adapter (eski monitör uyarlayıcısı)
class EskiMonitorAdapter(VitalSensor):
    def __init__(self, cihaz: EskiMonitorCihazi) -> None:
        self.cihaz: EskiMonitorCihazi = cihaz

    def olcum_oku(self) -> Tuple[int, int, int]:
        veri = self.cihaz.ham_veri_al()
        nabiz = int(veri["hr"])
        bp_metin = str(veri["bp"])
        sistolik_tansiyon = int(bp_metin.split("/")[0])
        oksijen = int(round(float(veri["spo2_oran"]) * 100))
        return nabiz, sistolik_tansiyon, oksijen


# kalıp: adapter - rol: adaptee (uyarlanan harici kablosuz sensör)
class HariciBluetoothSensor:
    def __init__(self, paket: str) -> None:
        self.paket: str = paket

    def oku_paket(self) -> str:
        return self.paket


# kalıp: adapter - rol: adapter (bluetooth sensör uyarlayıcısı)
class BluetoothSensorAdapter(VitalSensor):
    def __init__(self, sensor: HariciBluetoothSensor) -> None:
        self.sensor: HariciBluetoothSensor = sensor

    def olcum_oku(self) -> Tuple[int, int, int]:
        paket = self.sensor.oku_paket()
        degerler: Dict[str, int] = {}
        for parca in paket.split(";"):
            anahtar, deger = parca.strip().split("=")
            degerler[anahtar.strip().upper()] = int(deger.strip())
        return degerler["NABIZ"], degerler["TANSIYON"], degerler["OKSIJEN"]
