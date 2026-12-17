"""agyhub's help pages, one for each view: the keys that work there and the matching commands."""

from typing import List

from agyhub.i18n.manager import _t
from agyhub.ui.help_page import page

_BLUE = '\033[38;5;39m'

_TAIL = (('? / h', 'help_helpkey'), ('q / Esc', 'help_quit'))
_VIEWS = {
    'CHATS': ('agy_help_title_chats', (
        ('↑ ↓', 'help_move'), ('← → < >', 'help_page'), ('Enter', 'agy_help_enter'), ('12 Enter', 'help_number'),
        ('s', 'agy_help_search'), ('t', 'help_tag'), ('p', 'help_pin'), ('n', 'agy_help_new'),
        ('a', 'agy_help_accounts'), ('c', 'agy_help_limits'), ('r', 'agy_help_rules'), ('Tab', 'agy_help_tab'),
        ('u', 'help_update'),
    ) + _TAIL, (
        ('agyhub 5', 'agy_help_c_resume'), ('agyhub -s "react"', 'agy_help_c_search'),
        ('agyhub -t "Backend" 3', 'agy_help_c_tag'),
    )),
    'ACCOUNTS': ('agy_help_title_accounts', (
        ('↑ ↓', 'agy_help_move_list'), ('Enter', 'agy_help_switch'), ('1-9', 'agy_help_switch_number'),
        ('a', 'agy_help_add_account'), ('s', 'agy_help_add'), ('d', 'agy_help_delete'),
        ('c', 'agy_help_limits'), ('r', 'agy_help_rules'), ('Tab', 'agy_help_tab'), ('Esc', 'agy_help_back'),
        ('? / h', 'help_helpkey'),
    ), (
        ('agyhub --accounts', 'agy_help_accounts'), ('agyhub --add-account', 'agy_help_add'),
        ('agyhub --switch-account EMAIL', 'agy_help_c_switch'), ('agyhub --rotate-account', 'agy_help_c_rotate'),
        ('agyhub --limits', 'agy_help_limits'),
    )),
    'RULES': ('agy_help_title_rules', (
        ('↑ ↓', 'agy_help_move_list'), ('Enter / Space', 'agy_help_toggle'), ('i', 'agy_help_install'),
        ('d', 'agy_help_deactivate'), ('u', 'agy_help_sync'), ('a', 'agy_help_accounts'), ('Tab', 'agy_help_tab'),
        ('Esc', 'agy_help_back'), ('? / h', 'help_helpkey'),
    ), (
        ('agyhub --rules', 'agy_help_c_rules'), ('agyhub --install-rules', 'agy_help_install'),
        ('agyhub --uninstall-rules', 'agy_help_c_uninstall'), ('agyhub --sync-rules', 'agy_help_sync'),
    )),
}


def help_lines(view: str, columns: int) -> List[str]:
    """The help page for `view` ('CHATS', 'ACCOUNTS' or 'RULES')."""
    title, keys, commands = _VIEWS[view]
    return page(_t(title), [(_t('help_keys'), keys, 14), (_t('help_cli'), commands, 30)], [], columns, _BLUE)
