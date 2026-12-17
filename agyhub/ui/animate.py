"""Repaints the picture above a table, and the opening of the table, while the program waits for a key."""

import shutil
import sys
from typing import Callable

from agyhub.ui import screen


def animator(sky: Callable[[], str]):
    """A tick for read_key: paints the opening and the sky, and reports True once the terminal was resized."""
    size = shutil.get_terminal_size((120, 30))

    def tick() -> bool:
        if shutil.get_terminal_size((120, 30)) != size:
            return True
        out = screen.repaint() + sky()
        if out:
            sys.stdout.write('\033[?2026h' + out + '\033[?2026l')
            sys.stdout.flush()
        return False

    return tick
