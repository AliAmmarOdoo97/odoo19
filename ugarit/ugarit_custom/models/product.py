from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    production_uom_id = fields.Many2one(
        "uom.uom",
        string="Production UoM",
        help="Preferred unit of measure to use for this product in Bills of Materials and "
             "manufacturing components. If not set, the product's default UoM is used.",
    )


class ProductProduct(models.Model):
    _inherit = "product.product"

    production_uom_id = fields.Many2one(
        "uom.uom",
        string="Production UoM",
        related="product_tmpl_id.production_uom_id",
        readonly=True,
        store=True,
    )


