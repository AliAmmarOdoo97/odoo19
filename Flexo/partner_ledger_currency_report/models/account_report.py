# -*- coding: utf-8 -*-
from odoo import models, fields, _


class AccountReport(models.Model):
    _inherit = "account.report"

    filter_currency = fields.Boolean(string="Currency",
                                     compute=lambda x: x._compute_report_option_filter("filter_currency"),
                                     readonly=False, store=True, depends=["root_report_id"])

    def _init_options_currency(self, options, previous_options=None):
        if not self.filter_currency:
            return

        enable_multi_currency = self.user_has_groups("base.group_multi_currency")
        if not enable_multi_currency:
            return

        if enable_multi_currency:
            previous_selected_currency = False
            for previous_currency in (previous_options or {}).get("currencies", {}):
                if previous_currency.get("selected", False):
                    previous_selected_currency = previous_currency.get("id")

            currency_id = previous_selected_currency or False

            if currency_id == "all":
                currency_id = False

            selected_currency = currency_id and self.env["res.currency"].browse(currency_id) or False

            options["selected_currency_id"] = selected_currency and selected_currency.id or False
            options["selected_currency_name"] = selected_currency and selected_currency.name or _("All")

            currencies = [
                {
                    "id": "all",
                    "model": "res.currency",
                    "name": _("All"),
                    "title": _("All"),
                    "selected": not selected_currency
                }
            ]
            for currency in self.env["res.currency"].search([]):
                currencies.append({
                    "id": currency.id,
                    "model": currency._name,
                    "name": currency.display_name,
                    "title": f"{currency.name} - {currency.symbol}",
                    "selected": currency == selected_currency,
                })

            options["currencies"] = currencies

    def _get_options_currency_domain(self, options):
        domain = []

        selected_currency_id = options.get("selected_currency_id", False)
        if selected_currency_id:
            domain.append(("currency_id", "=", selected_currency_id))
        return domain

    def _get_options_domain(self, options, date_scope):
        self.ensure_one()
        domain = super(AccountReport, self)._get_options_domain(options, date_scope)
        domain += self._get_options_currency_domain(options)

        return domain

    def open_journal_items(self, options, params):
        result = super(AccountReport, self).open_journal_items(options, params)

        selected_currency_id = options.get("selected_currency_id", False)
        if selected_currency_id:
            result["domain"] += [("currency_id", "=", selected_currency_id)]
        return result
