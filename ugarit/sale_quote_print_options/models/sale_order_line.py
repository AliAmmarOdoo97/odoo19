from odoo import models

from .report_image import product_report_image_src


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def get_report_image_src(self):
        self.ensure_one()
        return product_report_image_src(self.env, self.product_id)
