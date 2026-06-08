# -*- coding: utf-8 -*-

from odoo import models, fields


class DisplacementValue(models.Model):
    _name = "displacement.value"
    _description = "Displacement Value"
    _order = "sequence asc, id asc"
    _rec_name = "value"

    value = fields.Integer(string="Value (mm)", required=True, index=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    active = fields.Boolean(string="Active", default=True)
