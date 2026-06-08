# -*- coding: utf-8 -*-

from odoo import api, models


class StockPickingBatch(models.Model):
    _name = "stock.picking.batch"
    _inherit = ["stock.picking.batch", "website.searchable.mixin", "website.published.mixin"]

    def _compute_website_url(self):
        super()._compute_website_url()
        for batch in self:
            batch.website_url = batch.get_portal_url()

    def _default_is_published(self):
        return True

    @api.model
    def _search_get_detail(self, website, order, options):
        partner = self.env.user.partner_id
        if partner.customer_type == "employees":
            domain = [("partner_id", "=", partner.parent_id.id)]
        else:
            domain = [("partner_id", "=", partner.id)]

        mapping = {
            "name": {"name": "name", "type": "text", "match": True},
            "website_url": {"name": "website_url", "type": "text", "truncate": False},
        }
        return {
            "model": "stock.picking.batch",
            "base_domain": [domain],
            "search_fields": ["name", "picking_ids.job_code"],
            "fetch_fields": ["id", "name", "website_url"],
            "mapping": mapping,
            "icon": "fa fa-truck",
            "order": order,
        }
