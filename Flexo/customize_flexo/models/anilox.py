# -*- coding: utf-8 -*-

from odoo import models, fields


class Anilox(models.Model):
    _name = "anilox.anilox"
    _description = "Anilox"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Name", required=True, translate=True, index=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    image = fields.Binary(string="Image")
    notes = fields.Html(string="Notes")
    active = fields.Boolean(string="Active", default=True)
