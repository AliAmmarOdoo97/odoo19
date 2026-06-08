from odoo import api, models


class MrpBomLine(models.Model):
    _inherit = "mrp.bom.line"

    @api.onchange("product_id")
    def onchange_product_id(self):
        """When a component is chosen on a BoM line, prefer the product's Production UoM."""
        super().onchange_product_id()
        if self.product_id:
            production_uom = self.product_id.product_tmpl_id.production_uom_id
            if production_uom:
                self.product_uom_id = production_uom.id

    @api.model_create_multi
    def create(self, vals_list):
        """Default the BoM line UoM from Production UoM when set, else from product UoM."""
        Product = self.env["product.product"]
        for vals in vals_list:
            if vals.get("product_id") and not vals.get("product_uom_id"):
                product = Product.browse(vals["product_id"])
                production_uom = product.product_tmpl_id.production_uom_id
                vals["product_uom_id"] = (production_uom or product.uom_id).id
        return super().create(vals_list)


