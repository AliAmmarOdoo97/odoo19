# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    create_task_delivery_orders = fields.Boolean(string="Create Task on Delivery Orders")
    project_delivery_id = fields.Many2one("project.project", string="Project")
    stage_task_delivery_id = fields.Many2one(
        "project.task.type",
        string="Stage",
        domain="[('user_id', '=', False), ('project_ids', 'in', project_delivery_id)]",
    )
    done_stage_task_delivery_id = fields.Many2one(
        "project.task.type",
        string="Done Stage",
        domain="[('user_id', '=', False), ('project_ids', 'in', project_delivery_id)]",
    )
    cancel_stage_task_delivery_id = fields.Many2one(
        "project.task.type",
        string="Cancelled Stage",
        domain="[('user_id', '=', False), ('project_ids', 'in', project_delivery_id)]",
    )

    @api.onchange("create_task_delivery_orders")
    def onchange_create_task_delivery_orders(self):
        self.project_delivery_id = False
        self.stage_task_delivery_id = False
        self.done_stage_task_delivery_id = False
        self.cancel_stage_task_delivery_id = False

    @api.onchange("project_delivery_id")
    def onchange_project_delivery_id(self):
        self.stage_task_delivery_id = False
        self.done_stage_task_delivery_id = False
        self.cancel_stage_task_delivery_id = False
