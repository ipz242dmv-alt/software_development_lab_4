"""
Завдання 3: Спостерігач (Observer)
LightHTML з EventListener — підписка на події елементів
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Callable, Any, Optional
from enum import Enum


# ══════════════════════════════════════════════════════════════════════════════
#  Перерахування (з ЛР №3)
# ══════════════════════════════════════════════════════════════════════════════

class DisplayType(Enum):
    BLOCK  = "block"
    INLINE = "inline"

class ClosingType(Enum):
    SINGLE = "single"
    PAIRED = "paired"


# ══════════════════════════════════════════════════════════════════════════════
#  Інтерфейс спостерігача (EventListener)
# ══════════════════════════════════════════════════════════════════════════════

class EventListener(ABC):
    """Абстрактний слухач подій"""

    @abstractmethod
    def handle_event(self, event_type: str, source: "LightNode", data: Any = None) -> None: ...


class FunctionListener(EventListener):
    """Конкретний слухач — обгортка над звичайною функцією"""

    def __init__(self, func: Callable):
        self._func = func

    def handle_event(self, event_type: str, source: "LightNode", data: Any = None) -> None:
        self._func(event_type, source, data)


# ══════════════════════════════════════════════════════════════════════════════
#  Базовий клас LightNode з підтримкою подій
# ══════════════════════════════════════════════════════════════════════════════

class LightNode(ABC):
    """Базовий вузол LightHTML з підтримкою EventListener"""

    def __init__(self):
        # Словник: event_type → список слухачів
        self._listeners: Dict[str, List[EventListener]] = {}

    # ── EventEmitter API ──────────────────────────────────────────────────

    def add_event_listener(self, event_type: str,
                           listener: "EventListener | Callable") -> None:
        """Підписатися на подію. Приймає EventListener або функцію."""
        if callable(listener) and not isinstance(listener, EventListener):
            listener = FunctionListener(listener)
        self._listeners.setdefault(event_type, []).append(listener)
        print(f"  [EventSystem] Слухач додано: '{event_type}' → "
              f"{getattr(self, '_tag', self.__class__.__name__)}")

    def remove_event_listener(self, event_type: str,
                              listener: EventListener) -> None:
        if event_type in self._listeners:
            self._listeners[event_type] = [
                l for l in self._listeners[event_type] if l is not listener
            ]

    def dispatch_event(self, event_type: str, data: Any = None) -> None:
        """Запустити подію — сповістити всіх підписаних слухачів"""
        listeners = self._listeners.get(event_type, [])
        tag = getattr(self, '_tag', self.__class__.__name__)
        if listeners:
            print(f"  [EventSystem] Подія '{event_type}' на <{tag}> "
                  f"— {len(listeners)} слухач(ів)")
            for listener in listeners:
                listener.handle_event(event_type, self, data)
        else:
            print(f"  [EventSystem] Подія '{event_type}' на <{tag}> — слухачів немає")

    @abstractmethod
    def outer_html(self, indent: int = 0) -> str: ...


# ══════════════════════════════════════════════════════════════════════════════
#  LightTextNode та LightElementNode (з ЛР №3, розширені)
# ══════════════════════════════════════════════════════════════════════════════

class LightTextNode(LightNode):
    def __init__(self, text: str):
        super().__init__()
        self._text = text

    def outer_html(self, indent: int = 0) -> str:
        return "  " * indent + self._text


class LightElementNode(LightNode):
    def __init__(self, tag: str,
                 display: DisplayType = DisplayType.BLOCK,
                 closing: ClosingType = ClosingType.PAIRED,
                 css_classes: Optional[List[str]] = None):
        super().__init__()
        self._tag = tag
        self._display = display
        self._closing = closing
        self._classes: List[str] = css_classes or []
        self._children: List[LightNode] = []

    def add(self, node: LightNode) -> "LightElementNode":
        self._children.append(node)
        return self

    @property
    def children_count(self) -> int:
        return len(self._children)

    def outer_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        classes = f' class="{" ".join(self._classes)}"' if self._classes else ""
        if self._closing == ClosingType.SINGLE:
            return f"{pad}<{self._tag}{classes}/>"
        open_tag  = f"<{self._tag}{classes}>"
        close_tag = f"</{self._tag}>"
        if not self._children:
            return f"{pad}{open_tag}{close_tag}"
        if (self._display == DisplayType.INLINE
                and len(self._children) == 1
                and isinstance(self._children[0], LightTextNode)):
            return f"{pad}{open_tag}{self._children[0]._text}{close_tag}"
        inner = "\n".join(c.outer_html(indent + 1) for c in self._children)
        return f"{pad}{open_tag}\n{inner}\n{pad}{close_tag}"

    def info(self) -> str:
        return (f"Tag: <{self._tag}> | Display: {self._display.value} | "
                f"Closing: {self._closing.value} | Classes: {self._classes} | "
                f"Children: {self.children_count} | "
                f"Listeners: { {k: len(v) for k, v in self._listeners.items()} }")


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 3: Спостерігач — LightHTML EventListener")
    print("=" * 60)

    # ── Створення елементів ───────────────────────────────────────────────
    btn = LightElementNode("button", DisplayType.INLINE, ClosingType.PAIRED,
                           css_classes=["btn", "btn-primary"])
    btn.add(LightTextNode("Натисни мене"))

    div = LightElementNode("div", DisplayType.BLOCK, ClosingType.PAIRED,
                           css_classes=["container"])
    p_el = LightElementNode("p", DisplayType.BLOCK, ClosingType.PAIRED)
    p_el.add(LightTextNode("Текст параграфа"))
    div.add(p_el).add(btn)

    print("\n>>> Генерований HTML:")
    print(div.outer_html())

    # ── Підписка через клас-слухач ────────────────────────────────────────
    print("\n>>> Підписка на події:")

    class ClickLogger(EventListener):
        def handle_event(self, event_type, source, data=None):
            tag = getattr(source, '_tag', '?')
            print(f"    🖱  ClickLogger: подія='{event_type}', "
                  f"елемент=<{tag}>, дані={data}")

    class HoverTracker(EventListener):
        def __init__(self):
            self.hover_count = 0
        def handle_event(self, event_type, source, data=None):
            self.hover_count += 1
            tag = getattr(source, '_tag', '?')
            print(f"    👁  HoverTracker: подія='{event_type}' на <{tag}>, "
                  f"всього наведень: {self.hover_count}")

    click_logger = ClickLogger()
    hover_tracker = HoverTracker()

    # Підписка через клас
    btn.add_event_listener("click", click_logger)
    btn.add_event_listener("mouseover", hover_tracker)
    btn.add_event_listener("mouseout", hover_tracker)

    # Підписка через lambda-функцію
    btn.add_event_listener("focus", lambda et, src, d:
        print(f"    ⌨  Focus: кнопку сфокусовано (дані: {d})"))

    # Підписка div на кілька подій
    div.add_event_listener("click", lambda et, src, d:
        print(f"    🖱  Div отримав подію '{et}' (bubbling)"))

    # ── Генерація подій ───────────────────────────────────────────────────
    print("\n>>> Генерація подій на кнопці:")
    btn.dispatch_event("click",     data={"x": 150, "y": 42})
    print()
    btn.dispatch_event("mouseover", data={"relatedTarget": "body"})
    print()
    btn.dispatch_event("mouseout",  data={"relatedTarget": "div"})
    print()
    btn.dispatch_event("focus",     data={"tabIndex": 0})
    print()
    btn.dispatch_event("keydown",   data={"key": "Enter"})   # немає слухача

    print("\n>>> Генерація події на div:")
    div.dispatch_event("click", data={"target": "container"})

    # ── Кілька слухачів одного типу ───────────────────────────────────────
    print("\n>>> Кілька слухачів на одну подію 'click':")
    btn.add_event_listener("click", lambda et, src, d:
        print(f"    🔔 Другий обробник click: теж спрацював!"))
    btn.dispatch_event("click", data={"x": 200, "y": 50})

    # ── Інформація про елемент ────────────────────────────────────────────
    print("\n>>> Інформація про елементи:")
    print(f"  {btn.info()}")
    print(f"  {div.info()}")

    # ── Статистика HoverTracker ───────────────────────────────────────────
    print(f"\n>>> HoverTracker зафіксував {hover_tracker.hover_count} наведень на кнопку")
