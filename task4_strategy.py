"""
Завдання 4: Стратегія (Strategy)
LightHTML Image — стратегія завантаження зображення (файл або мережа)
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from enum import Enum
import os
import re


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
#  Базові класи LightHTML (з ЛР №3)
# ══════════════════════════════════════════════════════════════════════════════

class LightNode(ABC):
    @abstractmethod
    def outer_html(self, indent: int = 0) -> str: ...


class LightTextNode(LightNode):
    def __init__(self, text: str):
        self._text = text
    def outer_html(self, indent: int = 0) -> str:
        return "  " * indent + self._text


class LightElementNode(LightNode):
    def __init__(self, tag: str,
                 display: DisplayType = DisplayType.BLOCK,
                 closing: ClosingType = ClosingType.PAIRED,
                 css_classes: Optional[List[str]] = None):
        self._tag = tag
        self._display = display
        self._closing = closing
        self._classes: List[str] = css_classes or []
        self._children: List[LightNode] = []

    def add(self, node: LightNode) -> "LightElementNode":
        self._children.append(node)
        return self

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


# ══════════════════════════════════════════════════════════════════════════════
#  Стратегія завантаження зображення
# ══════════════════════════════════════════════════════════════════════════════

class ImageLoadStrategy(ABC):
    """Абстрактна стратегія завантаження зображення"""

    @abstractmethod
    def load(self, src: str) -> "ImageData": ...

    @abstractmethod
    def strategy_name(self) -> str: ...


class ImageData:
    """Результат завантаження зображення"""

    def __init__(self, src: str, strategy: str,
                 width: int = 0, height: int = 0,
                 size_kb: float = 0.0, success: bool = True,
                 message: str = ""):
        self.src = src
        self.strategy = strategy
        self.width = width
        self.height = height
        self.size_kb = size_kb
        self.success = success
        self.message = message

    def __str__(self) -> str:
        status = "✓" if self.success else "✗"
        return (f"{status} [{self.strategy}] src='{self.src}' | "
                f"{self.width}×{self.height}px | {self.size_kb:.1f}KB"
                + (f" | {self.message}" if self.message else ""))


class FileSystemStrategy(ImageLoadStrategy):
    """
    Стратегія завантаження з файлової системи.
    Застосовується коли src — локальний шлях (відносний або абсолютний).
    """

    def strategy_name(self) -> str:
        return "FileSystem"

    def load(self, src: str) -> ImageData:
        print(f"    [FileSystemStrategy] Завантажую з файлової системи: '{src}'")
        # Симуляція читання файлу
        if os.path.exists(src):
            size = os.path.getsize(src) / 1024
            print(f"    [FileSystemStrategy] Файл знайдено. Розмір: {size:.1f} KB")
            return ImageData(src, self.strategy_name(),
                             width=800, height=600,
                             size_kb=size, success=True)
        else:
            # Симулюємо успішне завантаження для demo
            print(f"    [FileSystemStrategy] Файл не знайдено локально — симуляція.")
            ext = os.path.splitext(src)[1].lower()
            simulated_size = {"png": 125.4, ".jpg": 89.2, ".gif": 45.0}.get(ext, 112.0)
            return ImageData(src, self.strategy_name(),
                             width=1024, height=768,
                             size_kb=simulated_size, success=True,
                             message="(симуляція)")


class NetworkStrategy(ImageLoadStrategy):
    """
    Стратегія завантаження з мережі.
    Застосовується коли src починається з http:// або https://
    """

    def __init__(self, timeout_sec: int = 5):
        self._timeout = timeout_sec

    def strategy_name(self) -> str:
        return "Network"

    def load(self, src: str) -> ImageData:
        print(f"    [NetworkStrategy] Завантажую з мережі: '{src}' "
              f"(timeout={self._timeout}s)")

        # Симуляція HTTP-запиту
        domain = re.search(r"https?://([^/]+)", src)
        domain_name = domain.group(1) if domain else "unknown"

        print(f"    [NetworkStrategy] Підключення до {domain_name}...")
        print(f"    [NetworkStrategy] HTTP GET {src}")

        # Симуляція відповіді
        if "placeholder" in src or "example" in src or "via.placeholder" in src:
            parts = src.rstrip("/").split("/")
            dims = next((p for p in parts if "x" in p.lower()), "640x480")
            try:
                w, h = (int(x) for x in dims.lower().split("x"))
            except ValueError:
                w, h = 640, 480
            size = w * h * 3 / 1024 / 10  # приблизно
            print(f"    [NetworkStrategy] 200 OK — отримано {size:.1f} KB")
            return ImageData(src, self.strategy_name(),
                             width=w, height=h, size_kb=size, success=True,
                             message=f"від {domain_name}")
        else:
            size = 256.7
            print(f"    [NetworkStrategy] 200 OK — отримано {size:.1f} KB")
            return ImageData(src, self.strategy_name(),
                             width=1920, height=1080, size_kb=size, success=True,
                             message=f"від {domain_name}")


class DataUriStrategy(ImageLoadStrategy):
    """
    Стратегія для data URI (base64-закодоване зображення).
    Застосовується коли src починається з 'data:'
    """

    def strategy_name(self) -> str:
        return "DataURI"

    def load(self, src: str) -> ImageData:
        print(f"    [DataUriStrategy] Декодую data URI...")
        # Беремо перші 40 символів для інформації
        preview = src[:40] + "..." if len(src) > 40 else src
        size_kb = len(src) * 0.75 / 1024  # base64 розмір → реальний
        print(f"    [DataUriStrategy] Дані: {preview}")
        return ImageData(src[:30] + "...", self.strategy_name(),
                         width=64, height=64, size_kb=size_kb, success=True,
                         message="вбудоване зображення")


# ══════════════════════════════════════════════════════════════════════════════
#  Фабрика стратегій — визначає стратегію за src
# ══════════════════════════════════════════════════════════════════════════════

class ImageStrategyFactory:
    """Автоматично обирає стратегію на основі формату src"""

    _network_strategy = NetworkStrategy(timeout_sec=10)
    _fs_strategy      = FileSystemStrategy()
    _data_strategy    = DataUriStrategy()

    @classmethod
    def resolve(cls, src: str) -> ImageLoadStrategy:
        if src.startswith(("http://", "https://")):
            return cls._network_strategy
        elif src.startswith("data:"):
            return cls._data_strategy
        else:
            return cls._fs_strategy


# ══════════════════════════════════════════════════════════════════════════════
#  Image елемент LightHTML
# ══════════════════════════════════════════════════════════════════════════════

class LightImageNode(LightNode):
    """
    HTML-елемент <img> з підтримкою стратегії завантаження.
    Стратегія обирається автоматично або передається явно.
    """

    def __init__(self, src: str, alt: str = "",
                 css_classes: Optional[List[str]] = None,
                 strategy: Optional[ImageLoadStrategy] = None):
        self._src = src
        self._alt = alt
        self._classes: List[str] = css_classes or []
        # Якщо стратегія не передана — визначаємо автоматично
        self._strategy = strategy or ImageStrategyFactory.resolve(src)
        self._image_data: Optional[ImageData] = None

    def set_strategy(self, strategy: ImageLoadStrategy) -> None:
        """Дозволяє змінити стратегію під час виконання"""
        self._strategy = strategy
        self._image_data = None   # скидаємо кеш

    def load(self) -> ImageData:
        """Завантажує зображення через поточну стратегію"""
        print(f"  [LightImageNode] Стратегія: {self._strategy.strategy_name()}")
        self._image_data = self._strategy.load(self._src)
        return self._image_data

    def outer_html(self, indent: int = 0) -> str:
        pad = "  " * indent
        classes = f' class="{" ".join(self._classes)}"' if self._classes else ""
        alt = f' alt="{self._alt}"' if self._alt else ""
        width  = f' width="{self._image_data.width}"'  if self._image_data else ""
        height = f' height="{self._image_data.height}"' if self._image_data else ""
        return f'{pad}<img src="{self._src}"{alt}{classes}{width}{height}/>'


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 4: Стратегія — LightHTML Image")
    print("=" * 60)

    sources = [
        ("images/photo.jpg",
         "Локальний файл"),
        ("https://via.placeholder.com/800x600",
         "Мережа — placeholder"),
        ("https://example.com/banner.png",
         "Мережа — загальний URL"),
        ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUA",
         "Data URI"),
        ("/home/claude/lab4/task4_strategy.py",
         "Абсолютний шлях (існуючий файл)"),
    ]

    images = []
    print("\n>>> Завантаження зображень з різних джерел:\n")
    for src, desc in sources:
        print(f"  ── {desc}: '{src[:50]}'")
        img = LightImageNode(src, alt=desc, css_classes=["img-responsive"])
        result = img.load()
        print(f"    Результат: {result}")
        images.append(img)
        print()

    print(">>> Згенерований HTML після завантаження:")
    for img in images:
        print(img.outer_html(indent=1))

    print("\n>>> Зміна стратегії під час виконання:")
    img_dynamic = LightImageNode("images/logo.png", alt="Logo")
    print(f"  Поточна стратегія: {img_dynamic._strategy.strategy_name()}")
    img_dynamic.load()
    print(f"\n  Змінюємо стратегію на NetworkStrategy...")
    img_dynamic.set_strategy(NetworkStrategy(timeout_sec=3))
    img_dynamic._src = "https://cdn.example.com/logo.png"
    print(f"  Нова стратегія: {img_dynamic._strategy.strategy_name()}")
    img_dynamic.load()

    print("\n>>> Зображення у складі HTML-документа:")
    article = LightElementNode("article", DisplayType.BLOCK, ClosingType.PAIRED)
    h1 = LightElementNode("h1", DisplayType.BLOCK, ClosingType.PAIRED)
    h1.add(LightTextNode("Стаття з картинкою"))
    banner = LightImageNode("https://via.placeholder.com/1200x400",
                            alt="Банер статті", css_classes=["hero-image"])
    banner.load()
    p = LightElementNode("p", DisplayType.BLOCK, ClosingType.PAIRED)
    p.add(LightTextNode("Текст статті..."))
    article.add(h1).add(banner).add(p)
    print(article.outer_html())
