# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountPayment(models.Model):
    _inherit = "account.payment"

    # Odoo 16 exposed this via _inherits on account.move; Odoo 19 requires an explicit field.
    sub_customer_id = fields.Many2one(
        "res.partner",
        string="Sub Customer",
        domain="[('agent_id', '=', partner_id), ('customer_type', '=', 'sub_customer'), "
               "'|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    @api.onchange("partner_id")
    def onchange_partner(self):
        if self.sub_customer_id.agent_id != self.partner_id:
            self.sub_customer_id = False

    @api.model
    def _get_trigger_fields_to_synchronize(self):
        return super()._get_trigger_fields_to_synchronize() + ("sub_customer_id",)

    def _synchronize_to_moves(self, changed_fields):
        super()._synchronize_to_moves(changed_fields)

        if "sub_customer_id" in changed_fields:
            for payment in self.with_context(skip_account_move_synchronization=True):
                if payment.move_id:
                    payment.move_id.sub_customer_id = payment.sub_customer_id
                    payment.move_id.line_ids.write(
                        {"sub_customer_id": payment.sub_customer_id.id}
                    )
