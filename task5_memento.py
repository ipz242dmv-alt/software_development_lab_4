"""
Завдання 5: Мементо (Memento)
Текстовий редактор з функцією збереження та скасування змін (Undo/Redo)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import copy


# ══════════════════════════════════════════════════════════════════════════════
#  Мементо — знімок стану документа
# ══════════════════════════════════════════════════════════════════════════════

class TextDocumentMemento:
    """
    Мементо — зберігає знімок стану TextDocument.
    Внутрішній клас — не розкриває деталей TextDocument назовні.
    Зберігач (TextEditor) бачить лише непрозорий об'єкт.
    """

    def __init__(self, content: str, cursor_pos: int,
                 selection: tuple, label: str):
        # Всі поля приватні — зберігач не має до них доступу
        self.__content    = content
        self.__cursor_pos = cursor_pos
        self.__selection  = selection
        self.__label      = label
        self.__timestamp  = datetime.now().strftime("%H:%M:%S")

    # Тільки TextDocument може відновити стан (через метод restore)
    def _get_state(self) -> dict:
        return {
            "content":    self.__content,
            "cursor_pos": self.__cursor_pos,
            "selection":  self.__selection,
        }

    @property
    def label(self) -> str:
        return self.__label

    @property
    def timestamp(self) -> str:
        return self.__timestamp

    def __str__(self) -> str:
        preview = self.__content[:30].replace("\n", "↵")
        return (f"[{self.__timestamp}] '{self.__label}' | "
                f"cursor={self.__cursor_pos} | "
                f"'{preview}{'...' if len(self.__content) > 30 else ''}'")


# ══════════════════════════════════════════════════════════════════════════════
#  Originator — TextDocument
# ══════════════════════════════════════════════════════════════════════════════

class TextDocument:
    """
    Текстовий документ — Originator.
    Вміє створювати та відновлювати знімки стану.
    Не розкриває свою реалізацію зберігачу (TextEditor).
    """

    def __init__(self, initial_content: str = ""):
        self._content:    str   = initial_content
        self._cursor_pos: int   = len(initial_content)
        self._selection:  tuple = (0, 0)   # (start, end)

    # ── Редагування ───────────────────────────────────────────────────────

    def write(self, text: str) -> None:
        """Вставляє текст на позицію курсору"""
        pos = self._cursor_pos
        self._content = self._content[:pos] + text + self._content[pos:]
        self._cursor_pos += len(text)

    def delete(self, count: int = 1) -> None:
        """Видаляє count символів перед курсором"""
        pos = self._cursor_pos
        start = max(0, pos - count)
        self._content = self._content[:start] + self._content[pos:]
        self._cursor_pos = start

    def move_cursor(self, pos: int) -> None:
        self._cursor_pos = max(0, min(pos, len(self._content)))

    def select(self, start: int, end: int) -> None:
        self._selection = (start, end)

    def replace_all(self, old: str, new: str) -> int:
        """Замінює всі входження. Повертає кількість замін."""
        count = self._content.count(old)
        self._content = self._content.replace(old, new)
        return count

    # ── Читання ───────────────────────────────────────────────────────────

    @property
    def content(self) -> str:
        return self._content

    @property
    def cursor_pos(self) -> int:
        return self._cursor_pos

    @property
    def char_count(self) -> int:
        return len(self._content)

    @property
    def line_count(self) -> int:
        return self._content.count("\n") + 1

    def display(self) -> str:
        lines = self._content.split("\n")
        result = []
        pos = 0
        for line in lines:
            end = pos + len(line)
            if pos <= self._cursor_pos <= end:
                cursor_in_line = self._cursor_pos - pos
                marked = line[:cursor_in_line] + "│" + line[cursor_in_line:]
                result.append(f"  {marked}")
            else:
                result.append(f"  {line}")
            pos = end + 1
        return "\n".join(result)

    # ── Мементо ───────────────────────────────────────────────────────────

    def save(self, label: str = "") -> TextDocumentMemento:
        """Створює знімок поточного стану"""
        return TextDocumentMemento(
            content    = self._content,
            cursor_pos = self._cursor_pos,
            selection  = self._selection,
            label      = label or f"snapshot@{self._cursor_pos}",
        )

    def restore(self, memento: TextDocumentMemento) -> None:
        """Відновлює стан з мементо"""
        state = memento._get_state()
        self._content    = state["content"]
        self._cursor_pos = state["cursor_pos"]
        self._selection  = state["selection"]


# ══════════════════════════════════════════════════════════════════════════════
#  Caretaker — TextEditor
# ══════════════════════════════════════════════════════════════════════════════

class TextEditor:
    """
    Текстовий редактор — Caretaker (Зберігач).
    Управляє стеком мементо, не знає про внутрішній стан TextDocument.
    Підтримує Undo та Redo.
    """

    def __init__(self, filename: str = "untitled.txt"):
        self._filename  = filename
        self._document  = TextDocument()
        self._undo_stack: List[TextDocumentMemento] = []
        self._redo_stack: List[TextDocumentMemento] = []
        self._modified  = False
        print(f"  [TextEditor] Відкрито файл: {filename}")

    # ── Збереження знімку ─────────────────────────────────────────────────

    def _snapshot(self, label: str) -> None:
        """Зберігає поточний стан у стек undo (внутрішній виклик)"""
        memento = self._document.save(label)
        self._undo_stack.append(memento)
        self._redo_stack.clear()   # нова дія — скидаємо redo
        self._modified = True

    # ── Редагування (кожна дія зберігає знімок) ───────────────────────────

    def type_text(self, text: str) -> "TextEditor":
        self._snapshot(f"type: '{text[:20]}'")
        self._document.write(text)
        return self

    def delete_chars(self, count: int = 1) -> "TextEditor":
        self._snapshot(f"delete({count})")
        self._document.delete(count)
        return self

    def move_cursor(self, pos: int) -> "TextEditor":
        self._document.move_cursor(pos)
        return self

    def replace_all(self, old: str, new: str) -> "TextEditor":
        self._snapshot(f"replace '{old}' → '{new}'")
        n = self._document.replace_all(old, new)
        print(f"  [TextEditor] Замінено {n} входжень: '{old}' → '{new}'")
        return self

    def clear(self) -> "TextEditor":
        self._snapshot("clear")
        self._document._content = ""
        self._document._cursor_pos = 0
        return self

    # ── Undo / Redo ───────────────────────────────────────────────────────

    def undo(self) -> bool:
        """Скасовує останню дію"""
        if not self._undo_stack:
            print("  [TextEditor] ⚠ Нема чого скасовувати (стек порожній)")
            return False
        # Зберігаємо поточний стан у redo
        self._redo_stack.append(self._document.save("redo-point"))
        # Відновлюємо попередній
        memento = self._undo_stack.pop()
        self._document.restore(memento)
        print(f"  [TextEditor] ↩ Undo: відновлено стан «{memento}»")
        return True

    def redo(self) -> bool:
        """Повторює скасовану дію"""
        if not self._redo_stack:
            print("  [TextEditor] ⚠ Нема що повторювати (redo стек порожній)")
            return False
        self._undo_stack.append(self._document.save("undo-point"))
        memento = self._redo_stack.pop()
        self._document.restore(memento)
        print(f"  [TextEditor] ↪ Redo: відновлено стан «{memento}»")
        return True

    # ── Перегляд ──────────────────────────────────────────────────────────

    def show(self) -> None:
        print(f"\n  ┌─ {self._filename} {'*' if self._modified else ''}"
              f"  [cursor={self._document.cursor_pos}, "
              f"chars={self._document.char_count}, "
              f"lines={self._document.line_count}]")
        content_display = self._document.display()
        for line in content_display.split("\n"):
            print(f"  │{line}")
        print(f"  └─ undo={len(self._undo_stack)}, redo={len(self._redo_stack)}")

    def history(self) -> None:
        print(f"\n  📋 Undo стек ({len(self._undo_stack)} станів):")
        for i, m in enumerate(self._undo_stack):
            print(f"    {i+1}. {m}")
        print(f"  📋 Redo стек ({len(self._redo_stack)} станів):")
        for i, m in enumerate(self._redo_stack):
            print(f"    {i+1}. {m}")

    def save_to_disk(self) -> None:
        """Симуляція збереження файлу"""
        self._modified = False
        print(f"  [TextEditor] 💾 Збережено: {self._filename} "
              f"({self._document.char_count} символів)")


# ══════════════════════════════════════════════════════════════════════════════
#  Демонстрація
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("   ЗАВДАННЯ 5: Мементо — Текстовий редактор")
    print("=" * 60)

    editor = TextEditor("document.txt")

    # ── Сценарій 1: базове редагування та undo ────────────────────────────
    print("\n>>> Сценарій 1: Набір тексту та скасування")
    editor.type_text("Привіт, ")
    editor.show()

    editor.type_text("світ!")
    editor.show()

    editor.type_text(" Це тестовий документ.")
    editor.show()

    print("\n  Undo ×2:")
    editor.undo()
    editor.show()
    editor.undo()
    editor.show()

    print("\n  Redo:")
    editor.redo()
    editor.show()

    # ── Сценарій 2: складне редагування ──────────────────────────────────
    print("\n>>> Сценарій 2: Складне редагування")
    editor2 = TextEditor("essay.txt")
    (editor2
     .type_text("Перший рядок тексту.\n")
     .type_text("Другий рядок тексту.\n")
     .type_text("Третій рядок тексту."))

    editor2.show()
    editor2.save_to_disk()

    print("\n  Замінюємо всі входження 'тексту' на 'документу':")
    editor2.replace_all("тексту", "документу")
    editor2.show()

    print("\n  Видаляємо 9 символів (курсор наприкінці):")
    editor2.delete_chars(9)
    editor2.show()

    print("\n  Undo всіх змін після збереження (3× undo):")
    editor2.undo()
    editor2.undo()
    editor2.undo()
    editor2.show()

    # ── Сценарій 3: повна історія ─────────────────────────────────────────
    print("\n>>> Сценарій 3: Перегляд повної історії")
    editor2.history()

    # ── Сценарій 4: очищення і redo ───────────────────────────────────────
    print("\n>>> Сценарій 4: Очищення документа та redo")
    editor2.clear()
    print("  Документ після clear:")
    editor2.show()

    print("\n  Undo (відновити перед clear):")
    editor2.undo()
    editor2.show()

    print("\n  Redo (clear знову):")
    editor2.redo()
    editor2.show()

    print("\n  Redo на порожньому стеку:")
    editor2.redo()
