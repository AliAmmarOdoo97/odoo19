# -*- coding: utf-8 -*-

from odoo import models


class Website(models.Model):
    _inherit = "website"

    def _search_get_details(self, search_type, order, options):
        result = super()._search_get_details(search_type, order, options)
        if search_type in ["all", "tasks"]:
            result.append(self.env["project.task"]._search_get_detail(self, order, options))
        if search_type in ["all", "moves"]:
            result.append(self.env["account.move"]._search_get_detail(self, order, options))
        if search_type in ["all", "batch_transfers"]:
            result.append(self.env["stock.picking.batch"]._search_get_detail(self, order, options))
        return result
