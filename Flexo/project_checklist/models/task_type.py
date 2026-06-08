# -*- coding: utf-8 -*-
from odoo import models, fields


class ProjectTaskType(models.Model):
    _inherit = "project.task.type"

    is_not_visible_users = fields.Boolean(string="Is not Visible to Users ?")
