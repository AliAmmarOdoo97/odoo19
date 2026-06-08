from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    ugarit_inventory_product_ids = fields.Many2many(
        "product.template",
        "ugarit_company_product_rel",
        "company_id",
        "product_tmpl_id",
        string="Ugarit Inventory Products",
        help="Custom list of products configurable from Inventory settings.",
    )


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    ugarit_inventory_product_ids = fields.Many2many(
        related="company_id.ugarit_inventory_product_ids",
        string="Ugarit Inventory Products",
        readonly=False,
    )


