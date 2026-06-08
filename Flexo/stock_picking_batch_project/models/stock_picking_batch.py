# -*- coding: utf-8 -*-

from odoo import models, fields


class StockPickingBatch(models.Model):
    _inherit = "stock.picking.batch"

    task_id = fields.Many2one("project.task", string="Task", readonly=True, copy=False)

    def _prepare_task_batch(self):
        picking_type = self.picking_type_id
        vals = {
            "name": self.name,
            "project_id": picking_type.project_batch_transfers_id.id,
            "stage_id": picking_type.stage_task_batch_transfers_id.id,
            "picking_batch_id": self.id
        }

        return vals

    def action_confirm(self):
        res = super(StockPickingBatch, self).action_confirm()

        task_obj = self.sudo().env["project.task"]
        for picking_batch in self.filtered(
                lambda pb: pb.picking_type_id.create_task_batch_transfers and not pb.task_id):
            task = task_obj.create(self._prepare_task_batch())
            picking_batch.write({"task_id": task.id})

        return res

    def action_done(self):
        super(StockPickingBatch, self).action_done()

        for picking_batch in self.filtered(
                lambda pb: pb.task_id and pb.picking_type_id.done_stage_task_batch_transfers_id):
            picking_batch.task_id.write(
                {"stage_id": picking_batch.picking_type_id.done_stage_task_batch_transfers_id.id})

    def action_get_task(self):
        if not self.task_id:
            return

        form = self.env.ref("project.view_task_form2")
        return {
            "type": "ir.actions.act_window",
            "res_model": "project.task",
            "view_mode": "form",
            "res_id": self.task_id.id,
            "views": [(form.id, "form")],
            "view_id": form.id,
        }
