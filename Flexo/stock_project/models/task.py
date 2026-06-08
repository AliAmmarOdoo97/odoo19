# -*- coding: utf-8 -*-

from odoo import models, fields


class Task(models.Model):
    _inherit = "project.task"

    stock_move_id = fields.Many2one("stock.move", string="Stock Move", copy=True, readonly=True)
    picking_id = fields.Many2one(
        related="stock_move_id.picking_id",
        string="Picking",
        copy=True,
        readonly=True,
    )

    def action_get_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False

        return {
            "type": "ir.actions.act_window",
            "res_model": "stock.picking",
            "view_mode": "form",
            "res_id": self.picking_id.id,
            "views": [(False, "form")],
        }
