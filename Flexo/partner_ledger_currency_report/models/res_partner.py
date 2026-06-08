# -*- coding: utf-8 -*-
from odoo import models, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    def open_partner_ledger_currency(self):
        return {
            "type": "ir.actions.client",
            "name": _("Partner Ledger Currency"),
            "tag": "account_report",
            "params": {
                "options": {"partner_ids": [self.id]},
                "ignore_session": "both",
            },
            "context": {
                "report_id": self.env.ref("partner_ledger_currency_report.account_partner_ledger_currency_report").id
            }
        }
