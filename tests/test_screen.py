import contextlib
import io
import re
import unittest
from unittest import mock

from agyhub.ui import intro, screen
from agyhub.ui.text import clip, visible_width

ROWS = ['header one', 'header two', 'heading', 'row a', 'row b', 'prompt > ']


def setUpModule():
    intro.finish()


def capture_rows(*, columns=80, lines=30):
    """Print ROWS through screen.capture and return what was written."""
    out = io.StringIO()
    with mock.patch('shutil.get_terminal_size', return_value=mock.Mock(columns=columns, lines=lines)), \
         contextlib.redirect_stdout(out):
        screen.header_rows = 2
        with screen.capture():
            print('\n'.join(ROWS), end='')
    return out.getvalue()


class TextTest(unittest.TestCase):
    def test_visible_width_ignores_color_codes(self):
        self.assertEqual(visible_width('\x1b[1mab\x1b[0m日'), 4)

    def test_clip_keeps_codes_and_stops_on_columns(self):
        self.assertEqual(clip('\x1b[1mabcdef\x1b[0m', 3), '\x1b[1mabc\x1b[0m')
        self.assertEqual(clip('日本語', 3), '日\x1b[0m')  # a wide character is not cut in half


class OpeningTest(unittest.TestCase):
    def tearDown(self):
        intro.finish()

    def test_frame_is_written_at_fixed_rows_without_clearing(self):
        out = capture_rows()
        self.assertNotIn('\x1b[2J', out)
        for number, text in enumerate(ROWS, 1):
            self.assertIn(f'\x1b[{number};1H\x1b[2K{text}', out)
        self.assertTrue(out.endswith(f'\x1b[{len(ROWS)};{len(ROWS[-1]) + 1}H\x1b[?25h\x1b[?2026l'))

    def test_a_frame_taller_than_the_terminal_is_printed_plainly(self):
        out = capture_rows(lines=3)
        self.assertTrue(out.startswith('\x1b[2J\x1b[H'))
        self.assertIn('prompt >', out)

    def test_rows_wipe_in_one_after_another_and_then_stay(self):
        intro.restart()
        clock = {'now': 1000.0}
        with mock.patch('agyhub.ui.intro.time.time', side_effect=lambda: clock['now']):
            intro.elapsed(clock['now'])
            first = capture_rows()
            self.assertIn('header one', first)  # the header is the sky's, never wiped
            self.assertNotIn('row a', first)
            clock['now'] += 1.1
            early = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', screen.repaint())
            self.assertIn('heading', early)
            self.assertNotIn('prompt', early)
            clock['now'] += 5
            late = screen.repaint()
            self.assertIn('prompt >', late)
            self.assertNotIn('header', late)  # the sky repaints those itself
            self.assertEqual(screen.repaint(), '')  # settled: nothing more to write
