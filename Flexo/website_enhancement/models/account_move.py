# -*- coding: utf-8 -*-

from odoo import api, models


class AccountMove(models.Model):
    _name = "account.move"
    _inherit = ["account.move", "website.searchable.mixin", "website.published.mixin"]

    def _compute_website_url(self):
        super()._compute_website_url()
        for move in self:
            move.website_url = move.get_portal_url()

    def _default_is_published(self):
        return True

    @api.model
    def _search_get_detail(self, website, order, options):
        partner = self.env.user.partner_id
        if partner.customer_type == "employees":
            partner = partner.parent_id

        domain = [
            ("partner_id", "=", partner.id),
            ("state", "not in", ("cancel", "draft")),
            (
                "move_type",
                "in",
                (
                    "out_invoice",
                    "out_refund",
                    "in_invoice",
                    "in_refund",
                    "out_receipt",
                    "in_receipt",
                ),
            ),
        ]
        mapping = {
            "name": {"name": "name", "type": "text", "match": True},
            "website_url": {"name": "website_url", "type": "text", "truncate": False},
        }
        return {
            "model": "account.move",
            "base_domain": [domain],
            "search_fields": ["name", "job_code"],
            "fetch_fields": ["id", "name", "website_url"],
            "mapping": mapping,
            "icon": "fa fa-dollar",
            "order": order,
        }
