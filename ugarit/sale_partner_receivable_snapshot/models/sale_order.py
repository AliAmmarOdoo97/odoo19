from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    partner_receivable_at_confirmation = fields.Monetary(
        string="Receivable at Confirmation",
        currency_field="currency_id",
        readonly=True,
        copy=False,
        help="Customer total receivable amount at the moment this order was confirmed.",
    )

    @api.model
    def _get_partner_receivable_amount(self, partner):
        """Return the current receivable balance for the given partner.

        This uses the partner's 'credit' (amount due) in the company of the SO.
        """
        if not partner:
            return 0.0
        # credit is company-dependent in multi-company; use current company context
        return partner.with_company(self.env.company).credit

    def action_confirm(self):
        for order in self:
            if order.state not in ("sale", "done"):
                receivable = order._get_partner_receivable_amount(order.partner_id)
                order.partner_receivable_at_confirmation = receivable
        return super().action_confirm()

