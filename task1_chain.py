"""
Завдання 1: Ланцюжок відповідальностей (Chain of Responsibility)
Система підтримки користувачів — інтерактивне меню
"""
from abc import ABC, abstractmethod
from typing import Optional


# ══════════════════════════════════════════════════════════════════════════════
#  Абстрактний обробник
# ══════════════════════════════════════════════════════════════════════════════

class SupportHandler(ABC):
    """Базовий обробник ланцюжка підтримки"""

    def __init__(self, name: str):
        self._name = name
        self._next: Optional["SupportHandler"] = None

    def set_next(self, handler: "SupportHandler") -> "SupportHandler":
        self._next = handler
        return handler  # дозволяє ланцюжок: a.set_next(b).set_next(c)

    @abstractmethod
    def handle(self, request: dict) -> bool:
        """Повертає True якщо запит оброблено, False — передати далі"""
        ...

    def _pass_to_next(self, request: dict) -> bool:
        if self._next:
            return self._next.handle(request)
        return False


# ══════════════════════════════════════════════════════════════════════════════
#  Конкретні обробники — рівні підтримки
# ══════════════════════════════════════════════════════════════════════════════

class BillingSupport(SupportHandler):
    """Рівень 1 — питання з оплатою та рахунками"""

    def handle(self, request: dict) -> bool:
        if request.get("category") == "billing":
            print(f"\n  ✅ [{self._name}] Ваше питання стосується оплати.")
            print(f"     Підключаю спеціаліста з білінгу...")
            print(f"     Статус рахунку: активний. Наступна дата списання: 01.06.2025.")
            if request.get("sub_issue") == "refund":
                print(f"     Запит на повернення коштів прийнято. Очікуйте 3-5 робочих днів.")
            elif request.get("sub_issue") == "invoice":
                print(f"     Рахунок-фактуру надіслано на вашу електронну пошту.")
            return True
        return self._pass_to_next(request)


class TechnicalSupport(SupportHandler):
    """Рівень 2 — технічні проблеми"""

    def handle(self, request: dict) -> bool:
        if request.get("category") == "technical":
            print(f"\n  ✅ [{self._name}] Ваше питання — технічного характеру.")
            print(f"     Підключаю технічного спеціаліста...")
            if request.get("sub_issue") == "internet":
                print(f"     Діагностика: сигнал в нормі. Спробуйте перезавантажити роутер.")
            elif request.get("sub_issue") == "software":
                print(f"     Відкрито тікет #TK-{hash(str(request))%9999:04d}. "
                      f"Спеціаліст зв'яжеться протягом 2 годин.")
            else:
                print(f"     Відкрито тікет технічної підтримки. Очікуйте дзвінка.")
            return True
        return self._pass_to_next(request)


class AccountSupport(SupportHandler):
    """Рівень 3 — питання з обліковим записом"""

    def handle(self, request: dict) -> bool:
        if request.get("category") == "account":
            print(f"\n  ✅ [{self._name}] Ваше питання стосується облікового запису.")
            if request.get("sub_issue") == "password":
                print(f"     Посилання для скидання паролю надіслано на email.")
            elif request.get("sub_issue") == "block":
                print(f"     Акаунт розблоковано. Можете входити знову.")
            elif request.get("sub_issue") == "delete":
                print(f"     Запит на видалення акаунту зареєстровано. "
                      f"Акаунт буде видалено через 30 днів.")
            return True
        return self._pass_to_next(request)


class GeneralSupport(SupportHandler):
    """Рівень 4 — загальні питання"""

    def handle(self, request: dict) -> bool:
        if request.get("category") == "general":
            print(f"\n  ✅ [{self._name}] Загальне питання.")
            print(f"     Ознайомтесь з нашим FAQ: https://support.example.com/faq")
            if request.get("sub_issue") == "hours":
                print(f"     Години роботи: Пн-Пт 09:00-18:00, Сб 10:00-15:00.")
            elif request.get("sub_issue") == "contact":
                print(f"     Email: support@example.com | Телефон: 0-800-123-456 (безкоштовно).")
            return True
        return self._pass_to_next(request)


class EscalationSupport(SupportHandler):
    """Рівень 5 — ескалація до старшого спеціаліста"""

    def handle(self, request: dict) -> bool:
        print(f"\n  ⚠️  [{self._name}] Ваше питання передано старшому спеціалісту.")
        print(f"     Очікуйте зворотного дзвінка протягом 24 годин.")
        print(f"     Номер вашого звернення: #{abs(hash(str(request)))%99999:05d}")
        return True


# ══════════════════════════════════════════════════════════════════════════════
#  Інтерактивне меню
# ══════════════════════════════════════════════════════════════════════════════

def build_chain() -> SupportHandler:
    """Будує ланцюжок обробників"""
    billing   = BillingSupport("Відділ білінгу")
    technical = TechnicalSupport("Технічна підтримка")
    account   = AccountSupport("Підтримка акаунтів")
    general   = GeneralSupport("Загальна підтримка")
    escalation = EscalationSupport("Старший спеціаліст")

    billing.set_next(technical).set_next(account).set_next(general).set_next(escalation)
    return billing


def ask(prompt: str, options: dict) -> str:
    """Виводить меню і чекає на вибір користувача"""
    print(f"\n  {prompt}")
    for key, label in options.items():
        print(f"    [{key}] {label}")
    while True:
        choice = input("  Ваш вибір: ").strip().lower()
        if choice in options:
            return choice
        print("  ❗ Невірний вибір. Спробуйте ще раз.")


def interactive_menu(chain: SupportHandler) -> None:
    """Інтерактивне меню підтримки"""
    print("\n" + "═" * 60)
    print("  Ласкаво просимо до служби підтримки TelecomUA!")
    print("═" * 60)

    while True:
        # Рівень 1 — категорія
        category = ask(
            "З якого питання Вам потрібна допомога?",
            {
                "1": "Оплата та рахунки",
                "2": "Технічні проблеми",
                "3": "Обліковий запис",
                "4": "Загальна інформація",
                "0": "Завершити",
            }
        )

        if category == "0":
            print("\n  До побачення! Дякуємо за звернення.\n")
            break

        cat_map = {"1": "billing", "2": "technical", "3": "account", "4": "general"}
        request = {"category": cat_map[category]}

        # Рівень 2 — уточнення
        if category == "1":
            sub = ask(
                "Уточніть питання про оплату:",
                {"1": "Повернення коштів", "2": "Отримати рахунок-фактуру",
                 "3": "Інше питання з оплати"}
            )
            request["sub_issue"] = {"1": "refund", "2": "invoice"}.get(sub, "other")

        elif category == "2":
            sub = ask(
                "Уточніть технічну проблему:",
                {"1": "Проблеми з інтернетом", "2": "Проблема з програмним забезпеченням",
                 "3": "Інша технічна проблема"}
            )
            request["sub_issue"] = {"1": "internet", "2": "software"}.get(sub, "other")

        elif category == "3":
            sub = ask(
                "Уточніть питання про акаунт:",
                {"1": "Скидання паролю", "2": "Розблокування акаунту",
                 "3": "Видалення акаунту", "4": "Інше"}
            )
            request["sub_issue"] = {"1": "password", "2": "block", "3": "delete"}.get(sub, "other")

        elif category == "4":
            sub = ask(
                "Що саме Вас цікавить?",
                {"1": "Години роботи", "2": "Контактна інформація", "3": "Інше"}
            )
            request["sub_issue"] = {"1": "hours", "2": "contact"}.get(sub, "other")

        # Передаємо запит до ланцюжка
        handled = chain.handle(request)

        if not handled:
            print("\n  ⚠️  Не вдалося знайти відповідний відділ. Меню повторюється.")
            continue

        # Запит чи потрібна ще допомога
        again = ask(
            "Чи є ще питання?",
            {"1": "Так, маю ще питання", "0": "Ні, дякую"}
        )
        if again == "0":
            print("\n  Дякуємо за звернення! Гарного дня!\n")
            break


# ══════════════════════════════════════════════════════════════════════════════
#  Демо-режим (без введення з клавіатури)
# ══════════════════════════════════════════════════════════════════════════════

def demo_mode() -> None:
    """Демонстрація без інтерактивного введення"""
    chain = build_chain()

    test_cases = [
        {"category": "billing",   "sub_issue": "refund",   "desc": "Запит на повернення коштів"},
        {"category": "billing",   "sub_issue": "invoice",  "desc": "Запит рахунку-фактури"},
        {"category": "technical", "sub_issue": "internet", "desc": "Проблема з інтернетом"},
        {"category": "technical", "sub_issue": "software", "desc": "Проблема з ПЗ"},
        {"category": "account",   "sub_issue": "password", "desc": "Скидання паролю"},
        {"category": "account",   "sub_issue": "block",    "desc": "Розблокування акаунту"},
        {"category": "account",   "sub_issue": "delete",   "desc": "Видалення акаунту"},
        {"category": "general",   "sub_issue": "hours",    "desc": "Запит годин роботи"},
        {"category": "general",   "sub_issue": "contact",  "desc": "Запит контактів"},
    ]

    print("=" * 60)
    print("   ЗАВДАННЯ 1: Ланцюжок відповідальностей")
    print("=" * 60)
    print("\n  [DEMO] Автоматична демонстрація ланцюжка:\n")

    for case in test_cases:
        desc = case.pop("desc")
        print(f"  ── Запит: «{desc}»")
        chain.handle(case)
        print()


if __name__ == "__main__":
    import sys
    if "--interactive" in sys.argv:
        interactive_menu(build_chain())
    else:
        demo_mode()
