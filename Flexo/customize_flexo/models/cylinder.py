# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class CylinderTag(models.Model):
    _name = "cylinder.tag"
    _description = "Cylinder Tag"

    name = fields.Char(string="Name", required=True, index=True)
    color = fields.Integer(string="Color")


class Cylinder(models.Model):
    _name = "cylinder.cylinder"
    _description = "Cylinder"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Name", required=True, translate=True, index=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    image = fields.Binary(string="Image")
    notes = fields.Html(string="Notes")
    size = fields.Float(string="Size")
    tag_ids = fields.Many2many("cylinder.tag", string="Tags")
    active = fields.Boolean(string="Active", default=True)

    def name_get(self):
        return [(cylinder.id, "%s/%s" % (cylinder.name, cylinder.size)) for cylinder in self]
