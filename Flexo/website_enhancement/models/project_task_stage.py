# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ProjectTaskStage(models.Model):
    _name = "project.task.stage"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Stage Name", copy=False, required=True, translate=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    key = fields.Char(string="Key", copy=False, required=True)
    stage_ids = fields.Many2many("project.task.type", string="Task Stages", required=True)
    all_stage = fields.Boolean(string="All Stage")

    @api.constrains("key")
    def _check_key(self):
        for stage in self:
            if self.search_count([("id", "!=", stage.id), ("key", "=", stage.key)]):
                raise ValidationError(_("You can't duplicate key %s", stage.key))

    def get_all_stages(self):
        return self.env["project.task.stage"].search([])
