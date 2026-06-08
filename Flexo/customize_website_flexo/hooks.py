# -*- coding: utf-8 -*-
"""Clear stale accounting wizard rows before module install/upgrade."""

_WIZARD_PARENT_TABLES = (
    "account_payment_register",
    "account_move_send_wizard",
    "account_move_send_batch_wizard",
)

_WIZARD_RELATION_TABLES = (
    "account_payment_register_move_line_rel",
    "account_move_send_wizard_res_partner_rel",
    "account_move_account_move_send_batch_wizard_rel",
    "account_move_send_batch_wizard_account_move_rel",
)


def _table_exists(cr, table_name):
    cr.execute(
        """
        SELECT EXISTS (
            SELECT FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name = %s
        )
        """,
        (table_name,),
    )
    return cr.fetchone()[0]


def pre_init_hook(env):
    cr = env.cr
    for table_name in _WIZARD_RELATION_TABLES:
        if _table_exists(cr, table_name):
            cr.execute(f'DELETE FROM "{table_name}"')
    for table_name in _WIZARD_PARENT_TABLES:
        if _table_exists(cr, table_name):
            cr.execute(f'TRUNCATE TABLE "{table_name}" RESTART IDENTITY CASCADE')
