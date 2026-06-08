from odoo import _, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _should_show_delivery_limit_alert(self):
        self.ensure_one()
        limit_amount = self.company_id.max_so_amount_for_delivery_alert
        if self.env.context.get("skip_delivery_limit_check"):
            return False
        if not limit_amount:
            return False
        if self.amount_untaxed >= limit_amount:
            return False
        if self.delivery_set:
            return False
        return True

    def _action_open_delivery_limit_warning_wizard(self):
        self.ensure_one()
        view_id = self.env.ref(
            "sale_delivery_amount_limit.sale_delivery_limit_warning_view_form"
        ).id
        return {
            "name": _("Delivery Alert"),
            "type": "ir.actions.act_window",
            "view_mode": "form",
            "res_model": "sale.delivery.limit.warning.wizard",
            "view_id": view_id,
            "views": [(view_id, "form")],
            "target": "new",
            "context": {
                "default_order_id": self.id,
            },
        }

    def action_confirm(self):
        if len(self) == 1 and self._should_show_delivery_limit_alert():
            return self._action_open_delivery_limit_warning_wizard()
        return super().action_confirm()
