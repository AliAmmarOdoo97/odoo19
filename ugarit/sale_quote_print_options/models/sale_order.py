from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    print_quote_without_header = fields.Boolean(string="Print quote without header")
    print_quote_with_product_image = fields.Boolean(
        string="Print quote with product images",
        default=True,
    )
