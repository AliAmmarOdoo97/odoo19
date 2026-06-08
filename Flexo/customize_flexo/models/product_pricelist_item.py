# -*- coding: utf-8 -*-
from odoo import models, fields


class PricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    machine_id = fields.Many2one("machine.machine", string="Machine", readonly=True, copy=False)
    machine_product_variant_line_id = fields.Many2one("machine.product.variant.line", string="Machine Product Variant",
                                                      readonly=True, copy=False)
