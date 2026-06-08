# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResUsers(models.Model):
    _inherit = "res.users"

    allowed_project_ids = fields.Many2many("project.project", string="Allowed Projects")
    allowed_stage_ids = fields.Many2many("project.task.type", string="Allowed Stages", domain=[("user_id", "=", False)])
    allowed_istanbul_tasks = fields.Boolean(string="Allowed Istanbul Tasks")
    allowed_gazi_antep_tasks = fields.Boolean(string="Allowed Gazi Antep Tasks")
    allowed_erbil_tasks = fields.Boolean(string="Allowed Erbil Tasks")
    allowed_cairo_tasks = fields.Boolean(string="Allowed Cairo Tasks")
    delivery_cities = fields.Char(compute="_compute_delivery_cities", string="delivery Cities", store=True,
                                  readonly=True)

    @api.depends("allowed_istanbul_tasks", "allowed_gazi_antep_tasks", "allowed_erbil_tasks", "allowed_cairo_tasks")
    def _compute_delivery_cities(self):
        for user in self:
            delivery_cities = ""
            if (not user.allowed_istanbul_tasks and not user.allowed_gazi_antep_tasks
                    and not user.allowed_erbil_tasks and not user.allowed_cairo_tasks):
                delivery_cities = "istanbul,gazi_antep,erbil,cairo"
            else:
                if user.allowed_istanbul_tasks:
                    delivery_cities = "istanbul"

                if user.allowed_gazi_antep_tasks:
                    if delivery_cities:
                        delivery_cities += ","

                    delivery_cities = "gazi_antep"

                if user.allowed_erbil_tasks:
                    if delivery_cities:
                        delivery_cities += ","

                    delivery_cities = "erbil"

                if user.allowed_cairo_tasks:
                    if delivery_cities:
                        delivery_cities += ","

                    delivery_cities = "cairo"

            user.delivery_cities = str(delivery_cities)

    def write(self, vals):
        res = super(ResUsers, self).write(vals)

        if self.ids and any(
                key in ["allowed_project_ids", "allowed_stage_ids", "allowed_istanbul_tasks",
                        "allowed_gazi_antep_tasks", "allowed_erbil_tasks",
                        "allowed_cairo_tasks"] for key in vals.keys()):
            self.env["ir.model.access"].call_cache_clearing_methods()
        return res

    def recompute_delivery_cities(self):
        for user in self:
            user._compute_delivery_cities()
