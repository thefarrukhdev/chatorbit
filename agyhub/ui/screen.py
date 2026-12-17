"""The whole screen as lines, so that its opening can be played and the picture above it can move.

A view prints inside `capture()`. The lines are written at fixed rows over the old screen, without clearing it
first, and kept: while the opening plays they are repainted with the rows below the header wiping in one after
another, without the view having to read its data again.
"""

import contextlib
import io
import shutil
import sys
from typing import Iterator, List

from agyhub.ui import intro
from agyhub.ui.text import clip, visible_width

# Rows of the header at the top; the sky repaints those itself
header_rows = 0

_lines: List[str] = []
_painted: List[str] = []
_settled = True

_WIPE_START, _WIPE_STAGGER, _WIPE_TIME = 0.9, 0.07, 0.45


def _reveal(line: str, index: int, seconds, columns: int) -> str:
    """One row of the table as the opening has it: not there yet, half wiped in, or whole."""
    if seconds is None or seconds >= intro.LENGTH:
        return line
    share = intro.settle(seconds, _WIPE_START + min(index, 18) * _WIPE_STAGGER, _WIPE_TIME)
    if share <= 0:
        return ''
    return line if share >= 1 else clip(line, int(columns * share))


def _rows() -> List[str]:
    seconds, columns = intro.seconds(), shutil.get_terminal_size((120, 30)).columns
    return [line if i < header_rows else _reveal(line, i - header_rows, seconds, columns)
            for i, line in enumerate(_lines)]


def _cursor() -> str:
    """Where the cursor belongs: at the end of the last line, as if everything had been printed plainly."""
    return f'\033[{len(_lines)};{visible_width(_lines[-1]) + 1}H'


@contextlib.contextmanager
def capture() -> Iterator[None]:
    """Collect what a view prints, then put it on screen as one frame."""
    global _lines, _painted, _settled
    real, buffer = sys.stdout, io.StringIO()
    sys.stdout = buffer
    try:
        yield
    finally:
        sys.stdout = real
    text = buffer.getvalue()
    _lines = text.split('\n')
    if len(_lines) > shutil.get_terminal_size((120, 30)).lines:  # would scroll: rows could not be addressed
        _lines, _painted, _settled = [], [], True
        sys.stdout.write('\033[2J\033[H' + text)
        sys.stdout.flush()
        return
    _painted = _rows()
    _settled = False
    body = ''.join(f'\033[{i};1H\033[2K{row}' for i, row in enumerate(_painted, 1))
    sys.stdout.write(f'\033[?2026h\033[?25l{body}\033[J{_cursor()}\033[?25h\033[?2026l')
    sys.stdout.flush()


def repaint() -> str:
    """Escape codes for the rows below the header that the opening has changed since the last paint."""
    global _painted, _settled
    if _settled or not _lines:
        return ''
    rows = _rows()
    seconds = intro.seconds()
    _settled = seconds is None or seconds >= intro.LENGTH
    changed = [(i, row) for i, row in enumerate(rows, 1)
               if i > header_rows and (i > len(_painted) or row != _painted[i - 1])]
    _painted = rows
    if not changed:
        return ''
    body = ''.join(f'\033[{i};1H\033[2K{row}' for i, row in changed)
    return f'\033[?25l{body}{_cursor()}\033[?25h'
