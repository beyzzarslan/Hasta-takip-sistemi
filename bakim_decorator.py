from abc import ABC, abstractmethod


# kalıp: decorator - rol: component (soyut bileşen)
class Bakim(ABC):
    @abstractmethod
    def aciklama(self):
        pass

    @abstractmethod
    def gunluk_ucret(self):
        pass


# kalıp: decorator - rol: concretecomponent (temel bileşen)
class StandartYatis(Bakim):
    def __init__(self, ucret=1000):
        self.ucret = ucret

    def aciklama(self):
        return "Standart Yatis"

    def gunluk_ucret(self):
        return self.ucret


# kalıp: decorator - rol: decorator (soyut dekoratör)
class BakimDecorator(Bakim):
    def __init__(self, bakim):
        self.bakim = bakim

    def aciklama(self):
        return self.bakim.aciklama()

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret()


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class Refakatci(BakimDecorator):
    def aciklama(self):
        return self.bakim.aciklama() + " + Refakatci"

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret() + 300


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class OzelHemsire(BakimDecorator):
    def aciklama(self):
        return self.bakim.aciklama() + " + Ozel Hemsire"

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret() + 800


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class TelemetriEkg(BakimDecorator):
    def aciklama(self):
        return self.bakim.aciklama() + " + Telemetrik EKG"

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret() + 500


# kalıp: decorator - rol: concretedecorator (somut dekoratör)
class OzelDiyet(BakimDecorator):
    def __init__(self, bakim, diyet="Tuzsuz"):
        super().__init__(bakim)
        self.diyet = diyet

    def aciklama(self):
        return self.bakim.aciklama() + f" + Ozel Diyet ({self.diyet})"

    def gunluk_ucret(self):
        return self.bakim.gunluk_ucret() + 250
