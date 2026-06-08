# -*- coding: utf-8 -*-
from odoo import models, fields, api


class StockMove(models.Model):
    _inherit = "stock.move"

    def write(self, vals):
        res = super().write(vals)

        if "state" in vals and vals["state"] == "assigned":
            for picking in self.picking_id:
                picking._find_auto_batch()

        return res
