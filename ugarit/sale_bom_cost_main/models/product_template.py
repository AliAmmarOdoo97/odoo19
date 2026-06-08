# -*- coding: utf-8 -*-

from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    sale_line_bom_required = fields.Boolean(
        string="BoM required on sale line",
        help="If enabled, confirming a sales order will fail unless a Bill of Material "
        "is set on each order line for this product.",
    )
