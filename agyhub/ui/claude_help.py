"""claudehub's help page: the keys and the command line, kept off the main screen."""

from typing import List

from agyhub.i18n.manager import _t
from agyhub.ui.claude_header import ORANGE
from agyhub.ui.help_page import page

_KEYS = (
    ('↑ ↓', 'help_move'), ('← →', 'help_page'), ('Enter', 'claude_help_enter'), ('12 Enter', 'help_number'),
    ('s', 'claude_help_search'), ('r', 'claude_help_rename'), ('t', 'help_tag'), ('p', 'help_pin'),
    ('u', 'help_update'), ('? / h', 'help_helpkey'), ('q / Esc', 'help_quit'),
)
_COMMANDS = (
    ('claudehub 3', 'claude_help_c_resume'), ('claudehub -s "vercel"', 'claude_help_c_search'),
    ('claudehub --name "Deploy" 3', 'claude_help_c_rename'), ('claudehub -t work 3', 'claude_help_c_tag'),
    ('claudehub --pin 3', 'claude_help_c_pin'), ('claudehub --list', 'claude_help_c_list'),
)


def help_lines(columns: int) -> List[str]:
    return page(_t('claude_help_title'), [(_t('help_keys'), _KEYS, 10), (_t('help_cli'), _COMMANDS, 29)],
                [_t('claude_help_live')], columns, ORANGE)
