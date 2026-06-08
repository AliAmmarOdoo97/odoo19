# -*- coding: utf-8 -*-

from odoo import models
from odoo.tools import SQL


class AccountPartnerLedgerReportHandler(models.AbstractModel):
    _inherit = 'account.partner.ledger.report.handler'

    def _get_additional_column_aml_values(self):
        return SQL('''
            account_move.job_code AS job_code,
            account_move.job_name AS job_name,
            account_move.total_cm AS total_cm,
        ''')
