from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    max_so_amount_for_delivery_alert = fields.Monetary(
        related="company_id.max_so_amount_for_delivery_alert",
        string="Maximum SO Amount for Delivery Alert",
        readonly=False,
    )
