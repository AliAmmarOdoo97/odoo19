# -*- coding: utf-8 -*-

from odoo import models, fields


class ProductProduct(models.Model):
    _inherit = "product.product"

    has_total_cm = fields.Boolean(string="Has Total CM", tracking=True)
    hide_in_invoice_print = fields.Boolean(string="Hide in Invoice Print", tracking=True)
