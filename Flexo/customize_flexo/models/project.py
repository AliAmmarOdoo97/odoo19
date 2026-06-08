# -*- coding: utf-8 -*-
from odoo import models, fields


class Project(models.Model):
    _inherit = "project.project"

    processing_stage_id = fields.Many2one("project.task.type", string="Processing Stage", tracking=True)
    delivered_after_days = fields.Integer(string="Delivered After Days", tracking=True)
    delivered_current_stage_id = fields.Many2one("project.task.type", string="Delivered Current Stage", tracking=True)
    delivered_stage_id = fields.Many2one("project.task.type", string="Delivered Stage", tracking=True)
    done_after_days = fields.Integer(string="Done After Days", tracking=True)
    done_current_stage_id = fields.Many2one("project.task.type", string="Done Current Stage", tracking=True)
    vendor_follower_removal_stage_id = fields.Many2one("project.task.type", string="Vendor Follower Removal Stage",
                                                       tracking=True,
                                                       help="Remove vendor designer and production from followers from this stage")

    def action_view_tasks(self):
        result = super().action_view_tasks()

        result["context"].update({"search_default_tasks_is_not_done": 1})

        return result

    def cron_delivered_tasks(self):
        current_date = fields.Date.context_today(self)
        for project in self.search([("delivered_current_stage_id", "!=", False), ("delivered_stage_id", "!=", False),
                                    ("delivered_after_days", ">", 0)]):
            for task in project.tasks.filtered(lambda t: t.stage_id == project.delivered_current_stage_id):
                if project.delivered_after_days < (current_date - task.date_last_stage_update.date()).days:
                    task.write({"stage_id": project.delivered_stage_id.id})

    def cron_done_tasks(self):
        current_date = fields.Date.context_today(self)
        for project in self.search([("done_current_stage_id", "!=", False), ("done_after_days", ">", 0)]):
            for task in project.tasks.filtered(lambda t: t.stage_id == project.done_current_stage_id):
                if project.done_after_days < (current_date - task.date_last_stage_update.date()).days:
                    task.write({"is_task_done": True})
