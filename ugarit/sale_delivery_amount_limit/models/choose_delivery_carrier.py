from odoo import api, models


class ChooseDeliveryCarrier(models.TransientModel):
    _inherit = "choose.delivery.carrier"

    @api.onchange("display_price")
    def _onchange_display_price_manual_delivery_limit(self):
        if self.env.context.get("allow_manual_delivery_price"):
            self.delivery_price = self.display_price

    def button_confirm(self):
        res = super().button_confirm()
        if self.env.context.get("auto_confirm_so_after_delivery_add"):
            self.order_id.with_context(skip_delivery_limit_check=True).action_confirm()
        return res
