from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    max_so_amount_for_delivery_alert = fields.Monetary(
        string="Maximum SO Amount for Delivery Alert",
        currency_field="currency_id",
        help="If Sale Order untaxed amount is lower than this value and no delivery line is set, "
        "a confirmation alert is shown before confirming the order.",
    )
