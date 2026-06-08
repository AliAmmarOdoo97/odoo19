# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Picking(models.Model):
    _inherit = "stock.picking"

    def _find_auto_batch(self):
        if self.state != "assigned":
            return False

        return super()._find_auto_batch()

    def write(self, vals):
        res = super().write(vals)

        if "state" in vals and vals["state"] == "assigned":
            for picking in self:
                picking._find_auto_batch()

        return res
