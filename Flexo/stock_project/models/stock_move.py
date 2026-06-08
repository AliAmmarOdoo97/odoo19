# -*- coding: utf-8 -*-

from odoo import models, fields


class StockMove(models.Model):
    _inherit = "stock.move"

    task_id = fields.Many2one("project.task", string="Task", readonly=True, copy=False)

    def _prepare_task_delivery(self):
        self.ensure_one()
        product = self.product_id
        picking = self.picking_id
        name = picking.name
        if len(picking.move_ids) > 1:
            name += " - " + product.display_name

        return {
            "name": name,
            "project_id": product.project_delivery_id.id,
            "stage_id": product.stage_task_delivery_id.id,
            "stock_move_id": self.id,
        }

    def action_create_task_delivery(self):
        self.ensure_one()
        task = self.env["project.task"].sudo().create(self._prepare_task_delivery())
        self.write({"task_id": task.id})
        return True
