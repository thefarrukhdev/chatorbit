"""The layout shared by the help pages: a title, sections of key and what it does, a footer."""

from typing import List, Sequence, Tuple

from agyhub.i18n.manager import _t
from agyhub.ui.colors import Colors
from agyhub.ui.text import fit

_INDENT = 4

# (what to press or type, translation key of what it does)
Rows = Sequence[Tuple[str, str]]


def section(title: str, rows: Rows, label_width: int, columns: int, accent: str) -> List[str]:
    lines = [f'  {Colors.BOLD}{title}{Colors.RESET}']
    for label, key in rows:
        text = fit(_t(key), max(10, columns - _INDENT - label_width - 3)).rstrip()
        lines.append(f"{' ' * _INDENT}{accent}{fit(label, label_width)}{Colors.RESET}  {text}")
    return lines


def page(title: str, sections: Sequence[Tuple[str, Rows, int]], notes: Sequence[str], columns: int,
         accent: str) -> List[str]:
    """The page, one string per line, no wider than `columns`; the last line asks for a key."""
    lines = [f' {Colors.BOLD}{accent}{title}{Colors.RESET}']
    for i, (heading, rows, width) in enumerate(sections):
        lines += section(heading, rows, width, columns, accent)
        if i + 1 < len(sections):
            lines.append('')
    lines.append('')
    lines += [f'  {Colors.DIM}{fit(note, columns - 4).rstrip()}{Colors.RESET}' for note in notes]
    lines.append(f"  {Colors.DIM}{_t('claude_any_key')}{Colors.RESET}")
    return lines
