# -*- coding: utf-8 -*-

from odoo import models, fields, api


class PickingType(models.Model):
    _inherit = "stock.picking.type"

    create_task_batch_transfers = fields.Boolean(string="Create Task on Batch Transfers")
    project_batch_transfers_id = fields.Many2one("project.project", string="Project")
    stage_task_batch_transfers_id = fields.Many2one("project.task.type", string="Stage",
                                                    domain="[('user_id', '=', False),('project_ids', 'in', [project_batch_transfers_id])]")
    done_stage_task_batch_transfers_id = fields.Many2one("project.task.type", string="Done Stage",
                                                         domain="[('user_id', '=', False),('project_ids', 'in', [project_batch_transfers_id])]")

    @api.onchange("create_task_batch_transfers")
    def onchange_create_task_batch_transfers(self):
        self.project_batch_transfers_id = False

    @api.onchange("project_batch_transfers_id")
    def onchange_project_batch_transfers_id(self):
        self.stage_task_batch_transfers_id = False
        self.done_stage_task_batch_transfers_id = False
