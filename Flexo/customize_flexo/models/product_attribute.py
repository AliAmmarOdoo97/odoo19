# -*- coding: utf-8 -*-
from odoo import models, fields


class ProductAttribute(models.Model):
    _inherit = "product.attribute"

    is_thickness = fields.Boolean(string="Is Thickness")
    is_plate_kind = fields.Boolean(string="Is Plate Kind")
