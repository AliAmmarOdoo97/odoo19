# -*- coding: utf-8 -*-

from odoo import models, fields


class Picking(models.Model):
    _inherit = "stock.picking"

    tasks_count = fields.Integer(
        compute="_compute_tasks_count",
        string="Tasks",
        groups="project.group_project_user",
    )

    def _compute_tasks_count(self):
        for picking in self:
            picking.tasks_count = len(picking.move_ids.task_id)

    def action_confirm(self):
        res = super().action_confirm()

        outgoing_moves = self.filtered(
            lambda p: p.picking_type_code == "outgoing"
        ).move_ids.filtered(lambda m: not m.task_id)

        for move in outgoing_moves:
            if move.product_id.create_task_delivery_orders:
                move.action_create_task_delivery()

        return res

    def button_validate(self):
        res = super().button_validate()

        moves = self.filtered(lambda p: p.picking_type_code == "outgoing").move_ids
        for move in moves.filtered("task_id"):
            done_stage = move.product_id.done_stage_task_delivery_id
            if done_stage:
                move.task_id.write({"stage_id": done_stage.id})

        return res

    def action_cancel(self):
        res = super().action_cancel()

        moves = self.filtered(lambda p: p.picking_type_code == "outgoing").move_ids
        for move in moves.filtered("task_id"):
            cancel_stage = move.product_id.cancel_stage_task_delivery_id
            if cancel_stage:
                move.task_id.write({"stage_id": cancel_stage.id})

        return res

    def action_get_tasks(self):
        self.ensure_one()
        tasks = self.move_ids.task_id
        if not tasks:
            return False

        if len(tasks) == 1:
            return {
                "type": "ir.actions.act_window",
                "res_model": "project.task",
                "view_mode": "form",
                "res_id": tasks.id,
                "views": [(False, "form")],
            }

        action = self.env.ref("project.action_view_all_task")
        result = action.read()[0]
        result["domain"] = [("id", "in", tasks.ids)]
        return result
