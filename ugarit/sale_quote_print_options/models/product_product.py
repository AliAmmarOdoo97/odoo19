from odoo import models

from .report_image import product_report_image_src


class ProductProduct(models.Model):
    _inherit = "product.product"

    def get_quote_report_image_src(self):
        self.ensure_one()
        return product_report_image_src(self.env, self)
