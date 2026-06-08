# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ProjectChecklistOption(models.Model):
    _inherit = "project.checklist.option"

    received_po = fields.Boolean(string="Received PO", tracking=True)
    set_quantities = fields.Boolean(string="Set Quantities", tracking=True)
