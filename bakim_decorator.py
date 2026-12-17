from abc import ABC, abstractmethod


# kalıp: decorator - rol: component (soyut bileşen)
class Bakim(ABC):
    @abstractmethod
    def aciklama(self) -> str:
        pass

    @abstractmethod
    def gunluk_ucret(self) -> float:
        pass


# kalıp: decorator - rol: concretecomponent (temel bileşen)
class StandartYatis(Bakim):
    def __init__(self, ucret: float = 1000.0) -> None:
        self.ucret: float = float(ucret)

    def aciklama(self) -> str:
        return "Standart Yatis"

    def gunluk_ucret(self) -> float:
        return self.ucret


# kalıp: decorator - rol: decorator (soyut dekoratör)
class BakimDecorator(Bakim):
    def __init__(self, bakim: Bakim) -> None:
        self.bakim: Bakim = bakim

    def aciklama(self) -> str:
        return self.bakim.aciklama()

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret()


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class Refakatci(BakimDecorator):
    def aciklama(self) -> str:
        return self.bakim.aciklama() + " + Refakatci"

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret() + 300.0


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class OzelHemsire(BakimDecorator):
    def aciklama(self) -> str:
        return self.bakim.aciklama() + " + Ozel Hemsire"

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret() + 800.0


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class TelemetriEkg(BakimDecorator):
    def aciklama(self) -> str:
        return self.bakim.aciklama() + " + Telemetrik EKG"

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret() + 500.0


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class OzelDiyet(BakimDecorator):
    def __init__(self, bakim: Bakim, diyet: str = "Tuzsuz") -> None:
        super().__init__(bakim)
        self.diyet: str = diyet

    def aciklama(self) -> str:
        return self.bakim.aciklama() + f" + Ozel Diyet ({self.diyet})"

    def gunluk_ucret(self) -> float:
        return self.bakim.gunluk_ucret() + 250.0
