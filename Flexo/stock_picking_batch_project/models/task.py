# -*- coding: utf-8 -*-

from odoo import models, fields


class Task(models.Model):
    _inherit = "project.task"

    picking_batch_id = fields.Many2one("stock.picking.batch", string="Batch Transfer", copy=True, readonly=True)

    def action_get_picking_batch(self):
        if not self.picking_batch_id:
            return

        form = self.env.ref("stock_picking_batch.stock_picking_batch_form")

        return {
            "type": "ir.actions.act_window",
            "res_model": "stock.picking.batch",
            "view_mode": "form",
            "res_id": self.picking_batch_id.id,
            "views": [(form.id, "form")],
            "view_id": form.id,
        }
