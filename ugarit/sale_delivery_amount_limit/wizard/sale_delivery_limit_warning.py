from odoo import fields, models


class SaleDeliveryLimitWarningWizard(models.TransientModel):
    _name = "sale.delivery.limit.warning.wizard"
    _description = "Sale Delivery Limit Warning Wizard"

    order_id = fields.Many2one("sale.order", required=True, readonly=True)
    company_currency_id = fields.Many2one(
        related="order_id.company_id.currency_id", readonly=True
    )
    limit_amount = fields.Monetary(
        related="order_id.company_id.max_so_amount_for_delivery_alert",
        currency_field="company_currency_id",
        readonly=True,
    )
    order_amount = fields.Monetary(
        related="order_id.amount_untaxed",
        currency_field="company_currency_id",
        readonly=True,
    )

    def action_choose_yes_add_delivery(self):
        self.ensure_one()
        action = self.order_id.action_open_delivery_wizard()
        action_context = dict(action.get("context", {}))
        action_context["allow_manual_delivery_price"] = True
        action_context["auto_confirm_so_after_delivery_add"] = True
        action["context"] = action_context
        return action

    def action_choose_no_continue_without_delivery(self):
        self.ensure_one()
        self.order_id.with_context(skip_delivery_limit_check=True).action_confirm()
        return {"type": "ir.actions.act_window_close"}

    def action_cancel(self):
        return {"type": "ir.actions.act_window_close"}
