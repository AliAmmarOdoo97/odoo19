from odoo import models

from .report_image import product_report_image_src


class IrQweb(models.AbstractModel):
    _inherit = "ir.qweb"

    def _prepare_environment(self, values):
        super()._prepare_environment(values)
        if not self.env.context.get("minimal_qcontext"):
            values["quote_report_line_image_src"] = self._quote_report_line_image_src
        return self

    def _quote_report_line_image_src(self, line):
        if not line or getattr(line, "_name", None) != "sale.order.line":
            return ""
        return product_report_image_src(self.env, line.product_id)
