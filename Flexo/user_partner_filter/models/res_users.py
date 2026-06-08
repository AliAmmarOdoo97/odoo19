from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    allowed_country_ids = fields.Many2many(
        "res.country",
        "res_users_allowed_country_rel",
        "user_id",
        "country_id",
        string="Allowed Partner Countries",
        help="User will only see partners whose country is in this list.",
    )

    allowed_category_ids = fields.Many2many(
        "res.partner.category",
        "res_users_allowed_category_rel",
        "user_id",
        "category_id",
        string="Allowed Partner Tags",
        help="User will only see partners that have at least one of these tags.",
    )

    def write(self, vals):
        res = super().write(vals)
        if self.ids and any(
            key in vals for key in ("allowed_country_ids", "allowed_category_ids")
        ):
            self.env["ir.model.access"].call_cache_clearing_methods()
        return res
