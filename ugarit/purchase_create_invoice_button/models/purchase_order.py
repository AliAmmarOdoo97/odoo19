from odoo import models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def action_create_invoice_purchase_only(self):
        """
        Delegate to Odoo's existing `action_create_invoice`.
        This button will only be visible when state == 'purchase'.
        """
        orders = self.filtered(lambda o: o.state == "purchase")
        if not orders:
            return False
        return orders.action_create_invoice()

