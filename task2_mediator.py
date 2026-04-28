"""
Завдання 2: Посередник (Mediator)
Система управління повітряним рухом: Aircraft ↔ CommandCentre ↔ Runway
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from enum import Enum


# ══════════════════════════════════════════════════════════════════════════════
#  Стани злітно-посадкової смуги та літака
# ══════════════════════════════════════════════════════════════════════════════

class RunwayStatus(Enum):
    FREE = "вільна"
    BUSY = "зайнята"


class AircraftStatus(Enum):
    APPROACHING = "на підльоті"
    LANDING     = "виконує посадку"
    LANDED      = "приземлився"
    TAKING_OFF  = "злітає"
    AIRBORNE    = "у повітрі"
    WAITING     = "очікує дозволу"


# ══════════════════════════════════════════════════════════════════════════════
#  Інтерфейс Посередника
# ══════════════════════════════════════════════════════════════════════════════

class AirTrafficMediator(ABC):
    """Абстрактний посередник — знає про всіх учасників"""

    @abstractmethod
    def request_landing(self, aircraft: "Aircraft") -> bool: ...

    @abstractmethod
    def request_takeoff(self, aircraft: "Aircraft") -> bool: ...

    @abstractmethod
    def notify_runway_free(self, runway: "Runway") -> None: ...


# ══════════════════════════════════════════════════════════════════════════════
#  Компоненти — не знають один про одного
# ══════════════════════════════════════════════════════════════════════════════

class Aircraft:
    """
    Літак — знає лише про посередника (CommandCentre).
    НЕ знає про Runway напряму.
    """

    def __init__(self, flight_id: str, mediator: AirTrafficMediator):
        self.flight_id = flight_id
        self._mediator = mediator           # лише посередник
        self.status = AircraftStatus.AIRBORNE

    def request_landing(self) -> None:
        print(f"  ✈  [{self.flight_id}] Запитую дозвіл на посадку...")
        self.status = AircraftStatus.APPROACHING
        granted = self._mediator.request_landing(self)
        if granted:
            self.status = AircraftStatus.LANDING
            print(f"  ✈  [{self.flight_id}] Дозвіл отримано. Виконую посадку.")
            self.status = AircraftStatus.LANDED
            print(f"  ✈  [{self.flight_id}] Приземлився успішно. ✓")
        else:
            self.status = AircraftStatus.WAITING
            print(f"  ✈  [{self.flight_id}] Дозвіл відхилено. Іду на другий круг.")

    def request_takeoff(self) -> None:
        print(f"  ✈  [{self.flight_id}] Запитую дозвіл на зліт...")
        self.status = AircraftStatus.WAITING
        granted = self._mediator.request_takeoff(self)
        if granted:
            self.status = AircraftStatus.TAKING_OFF
            print(f"  ✈  [{self.flight_id}] Дозвіл отримано. Злітаю.")
            self.status = AircraftStatus.AIRBORNE
            print(f"  ✈  [{self.flight_id}] У повітрі. ✓")
        else:
            print(f"  ✈  [{self.flight_id}] Зліт затримано. Очікую.")

    def __str__(self) -> str:
        return f"Aircraft({self.flight_id}, {self.status.value})"


class Runway:
    """
    Злітно-посадкова смуга — знає лише про посередника.
    НЕ знає про Aircraft напряму.
    """

    def __init__(self, runway_id: str, mediator: AirTrafficMediator):
        self.runway_id = runway_id
        self._mediator = mediator           # лише посередник
        self.status = RunwayStatus.FREE

    def occupy(self) -> None:
        self.status = RunwayStatus.BUSY
        print(f"  🛬 [{self.runway_id}] Смуга зайнята.")

    def release(self) -> None:
        self.status = RunwayStatus.FREE
        print(f"  🛬 [{self.runway_id}] Смуга звільнена.")
        self._mediator.notify_runway_free(self)   # сповіщаємо через посередника

    def is_free(self) -> bool:
        return self.status == RunwayStatus.FREE

    def __str__(self) -> str:
        return f"Runway({self.runway_id}, {self.status.value})"


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретний посередник — CommandCentre
# ══════════════════════════════════════════════════════════════════════════════

class CommandCentre(AirTrafficMediator):
    """
    Командний центр — конкретний посередник.
    Координує взаємодію між Aircraft та Runway.
    Aircraft і Runway НЕ знають одне про одного.
    """

    def __init__(self, name: str = "Центр управління"):
        self._name = name
        self._runways: List[Runway] = []
        self._waiting_queue: List[Aircraft] = []

    def register_runway(self, runway: Runway) -> None:
        self._runways.append(runway)
        print(f"  📡 [{self._name}] Зареєстровано смугу: {runway.runway_id}")

    def _find_free_runway(self) -> Optional[Runway]:
        for r in self._runways:
            if r.is_free():
                return r
        return None

    def request_landing(self, aircraft: Aircraft) -> bool:
        runway = self._find_free_runway()
        if runway:
            print(f"  📡 [{self._name}] Дозволяю посадку {aircraft.flight_id} "
                  f"на смугу {runway.runway_id}.")
            runway.occupy()
            # Симулюємо завершення посадки — звільняємо смугу
            runway.release()
            return True
        else:
            print(f"  📡 [{self._name}] Всі смуги зайняті. "
                  f"{aircraft.flight_id} додано до черги.")
            self._waiting_queue.append(aircraft)
            return False

    def request_takeoff(self, aircraft: Aircraft) -> bool:
        runway = self._find_free_runway()
        if runway:
            print(f"  📡 [{self._name}] Дозволяю зліт {aircraft.flight_id} "
                  f"зі смуги {runway.runway_id}.")
            runway.occupy()
            runway.release()
            return True
        else:
            print(f"  📡 [{self._name}] Смуги зайняті. Зліт {aircraft.flight_id} відкладено.")
            return False

    def notify_runway_free(self, runway: Runway) -> None:
        """Викликається Runway коли вона звільняється — посередник вирішує що далі"""
        if self._waiting_queue:
            next_aircraft = self._waiting_queue.pop(0)
            print(f"  📡 [{self._name}] Смуга {runway.runway_id} вільна. "
                  f"Дозволяю посадку {next_aircraft.flight_id} з черги.")
            runway.occupy()
            next_aircraft.status = AircraftStatus.LANDING
            print(f"  ✈  [{next_aircraft.flight_id}] Отримав дозвіл. Виконую посадку.")
            next_aircraft.status = AircraftStatus.LANDED
            runway.release()

    def status_report(self) -> None:
        print(f"\n  📊 [{self._name}] Статус:")
        for r in self._runways:
            print(f"    {r}")
        print(f"    Черга: {[a.flight_id for a in self._waiting_queue] or 'порожня'}")


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 2: Посередник — Аеропорт")
    print("=" * 60)

    # Ствоюємо посередника
    centre = CommandCentre("Бориспіль-Контроль")

    # Реєструємо смуги (не знають про літаки)
    runway1 = Runway("RWY-18L", centre)
    runway2 = Runway("RWY-36R", centre)
    centre.register_runway(runway1)
    centre.register_runway(runway2)

    # Створюємо літаки (не знають про смуги)
    ps101 = Aircraft("PS-101", centre)
    wz202 = Aircraft("WZ-202", centre)
    ua303 = Aircraft("UA-303", centre)
    lh404 = Aircraft("LH-404", centre)

    print("\n>>> Сценарій 1: Два літаки сідають одночасно")
    ps101.request_landing()
    print()
    wz202.request_landing()

    centre.status_report()

    print("\n>>> Сценарій 2: Всі смуги зайняті — черга")
    # Вручну зайнімо обидві смуги для демонстрації
    runway1.occupy()
    runway2.occupy()
    ua303.request_landing()   # потрапляє в чергу
    print()
    runway1.release()         # центр сам обробляє чергу через notify_runway_free

    print("\n>>> Сценарій 3: Зліт")
    lh404.request_takeoff()

    centre.status_report()
