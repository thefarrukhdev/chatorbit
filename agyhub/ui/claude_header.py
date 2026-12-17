"""claudehub header: Claude's mascot under a night sky, after Claude Code's welcome screen."""

import math
import time
from typing import List, Optional, Tuple

from agyhub.ui import intro
from agyhub.ui.canvas import Canvas, Color, foreground, mix, write_over
from agyhub.ui.colors import Colors
from agyhub.ui.text import fit

_CLAWD = (
    ' ▐▛███▜▌ ',
    '▝▜█████▛▘',
    '  ▘▘ ▝▝  ',
)
_MOON = (
    '   █████▓▓░  ',
    ' ███▓░     ░░',
    '███▓░        ',
    '███▓░        ',
    ' ██▓░░      ▓',
    '   ░▓▓███▓▓░ ',
)
_CLOUD = (
    '         ░░░░░░       ',
    ' ░░░   ░░░░░░░░░░     ',
    '░░░░░░░░░░░░░░░░░░░   ',
)
_SMALL_CLOUD = (
    '   ░░░░    ',
    '░░░░░░░░░░ ',
)
# (row, position as a share of the width, is bright)
_STARS = (
    (0, 0.04, True), (0, 0.30, False), (0, 0.55, True), (0, 0.97, False),
    (1, 0.14, False), (1, 0.66, False), (2, 0.02, False), (2, 0.50, True),
    (2, 0.94, True), (3, 0.17, True), (3, 0.62, False), (3, 0.72, True),
)

ORANGE = '\033[38;2;215;119;87m'
SELECTED = '\033[48;2;215;119;87m\033[38;5;232m'
_MOONLIGHT = '\033[38;2;240;230;200m'
_STARLIGHT = '\033[1;38;2;255;255;255m'
_HAZE = '\033[38;2;110;115;135m'

_SKY: Color = (30, 32, 46)
_WHITE: Color = (255, 255, 255)
_DIM_MOON: Color = (205, 198, 172)
_BRIGHT_MOON: Color = (255, 248, 225)
_CLOUD_COLOR: Color = (110, 115, 135)
_FAR_CLOUD_COLOR: Color = (78, 83, 104)

# Seconds between shooting stars, how long one takes to cross, and how many cells it trails behind
_METEOR_EVERY = 12.0
_METEOR_TIME = 0.9
_METEOR_TRAIL = 6

_CLAWD_COL = 2
_TEXT_COL = _CLAWD_COL + len(_CLAWD[0]) + 3
_CLAWD_ROW = 4
SCENE_HEIGHT = 8
LOGO_HEIGHT = len(_CLAWD)
MIN_SCENE_WIDTH = 76


def _twinkle(index: int, bright: bool, now: float) -> float:
    """Brightness of one star: a slow sine of its own speed and phase, so none blink in step."""
    speed = 1.1 + (index * 0.37) % 1.7
    wave = 0.5 + 0.5 * math.sin(now * speed + index * 1.9)
    return 0.45 + 0.55 * wave if bright else 0.1 + 0.7 * wave


def _drift(now: float, speed: float, offset: float, span: int, art_width: int) -> int:
    """Column of a cloud that drifts to the right and re-enters from the left edge."""
    return int((offset + now * speed) % span) - art_width


def _meteor(canvas: Canvas, width: int, now: float) -> None:
    """A shooting star every so often, down and to the right, with a fading tail."""
    cycle, into = divmod(now, _METEOR_EVERY)
    progress = into / _METEOR_TIME
    if progress >= 1:
        return
    start = width * (0.12 + 0.55 * ((cycle * 0.618) % 1))
    for k in range(_METEOR_TRAIL):
        share = progress - k * 0.05
        if share < 0:
            continue
        col, row = int(start + share * 26), min(3, int(share * 3.4))
        color = mix(_SKY, _WHITE, 1 - k / _METEOR_TRAIL)
        canvas.put(row, col, '*' if k == 0 else '·', ('\033[1m' if k == 0 else '') + foreground(color))


def _scene(width: int, now: float, seconds: float) -> List[str]:
    """The sky as rendered lines, `seconds` after it first appeared; the text area next to the mascot is blank."""
    canvas = Canvas(width, SCENE_HEIGHT - 1)
    for index, (row, share, bright) in enumerate(_STARS):
        # Stars switch on one after another
        glow = _twinkle(index, bright, now) * intro.ramp(seconds, 0.1 + 1.0 * ((index * 0.618) % 1), 0.5)
        if glow <= 0:
            continue
        canvas.put(row, int(share * (width - 1)), '*' if glow > 0.3 else '·',
                   ('\033[1m' if glow > 0.85 else '') + foreground(mix(_SKY, _WHITE, glow)))
    _meteor(canvas, width, now)
    moon = mix(_DIM_MOON, _BRIGHT_MOON, 0.5 + 0.5 * math.sin(now * 0.8))
    moon_slide = round((1 - intro.settle(seconds, 0.0, 1.5)) * 30)  # the moon rises in from the right
    canvas.draw(_MOON, 0, width - len(_MOON[0]) - 5 + moon_slide, foreground(moon))
    # Clouds are drawn last so they pass in front of the stars and the moon
    far_span, near_span = width + len(_SMALL_CLOUD[0]), width + len(_CLOUD[0])
    cloud_slide = round((1 - intro.settle(seconds, 0.2, 1.6)) * width * 0.35)  # and the clouds from the left
    canvas.draw(_SMALL_CLOUD, 2, _drift(now, 2.6, far_span * 0.55, far_span, len(_SMALL_CLOUD[0])) - cloud_slide,
                foreground(_FAR_CLOUD_COLOR))
    canvas.draw(_CLOUD, 0, _drift(now, 1.5, near_span * 0.2, near_span, len(_CLOUD[0])) - cloud_slide,
                foreground(_CLOUD_COLOR))
    drop = intro.settle(seconds, 0.3, 1.0)  # the mascot lands from above
    canvas.draw(_CLAWD, round(-3 + (_CLAWD_ROW + 3) * drop), _CLAWD_COL, ORANGE)
    return canvas.lines()


# What the last header showed, so that `sky_frame` can repaint it; None when it had no sky
_shown: Optional[Tuple[str, str, int]] = None
# The lines now on screen, so that a repaint writes only what changed
_printed: List[str] = []


def claude_header(title: str, stats: str, columns: int, with_scene: bool, now: Optional[float] = None) -> List[str]:
    """Header lines; falls back to the mascot alone when there is no room for the sky."""
    global _shown, _printed
    _shown = (title, stats, columns) if with_scene and columns >= MIN_SCENE_WIDTH else None
    texts = ((Colors.BOLD, title), (Colors.DIM, stats))

    if not with_scene or columns < MIN_SCENE_WIDTH:
        room = max(1, columns - _TEXT_COL - 1)
        lines = []
        for i, art in enumerate(_CLAWD):
            style, text = texts[i] if i < len(texts) else ('', '')
            lines.append(f"{' ' * _CLAWD_COL}{ORANGE}{art}{Colors.RESET}   {style}{fit(text, room).rstrip()}{Colors.RESET}")
        return lines

    width = columns - 1
    room = width - len(_MOON[0]) - 5 - _TEXT_COL - 2
    now = time.time() if now is None else now
    seconds = intro.elapsed(now)
    lines = _scene(width, now, seconds)
    for i, (style, text) in enumerate(texts):
        row = _CLAWD_ROW + i
        lines[row] = write_over(lines[row], _TEXT_COL, style + intro.typed(fit(text, room).rstrip(), seconds, 1.2 + i * 0.5))
    lines.append(f"{_HAZE}{'…' * width}{Colors.RESET}")
    _printed = lines
    return lines


def sky_frame() -> str:
    """Escape codes that repaint, in place, the lines of the last header that changed; '' if none did."""
    if _shown is None:
        return ''
    title, stats, columns = _shown
    before = _printed
    lines = claude_header(title, stats, columns, with_scene=True)
    changed = [(row, line) for row, line in enumerate(lines, 1) if row > len(before) or line != before[row - 1]]
    if not changed:
        return ''
    return '\0337\033[?25l' + ''.join(f'\033[{row};1H{line}' for row, line in changed) + '\0338\033[?25h'
