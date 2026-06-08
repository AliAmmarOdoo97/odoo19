# -*- coding: utf-8 -*-

from odoo import models, fields


class AccountJournal(models.Model):
    _inherit = "account.journal"

    pdc_done_account_id = fields.Many2one("account.account", string="PDC Done Account", check_company=True)
    pdc_done_bank_auto_post = fields.Boolean(string="PDC Done Bank Auto Post")
