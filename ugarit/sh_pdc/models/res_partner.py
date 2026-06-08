# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = "res.partner"

    total_outstanding_pdc = fields.Monetary(compute="_compute_total_outstanding_pdc", string="Total Outstanding PDC",
                                            groups="account.group_account_invoice,account.group_account_readonly")
    pdc_count = fields.Integer(string="PDC Count", compute="_compute_pdc_count")
    deposit_receivable_account_id = fields.Many2one(
        'account.account',
        string="Deposit Receivable Account",
        company_dependent=True,
        domain="[('account_type', 'in', ['asset_current', 'asset_non_current', 'asset_receivable'])]",
        help="This account will be used instead of the default receivable account "
             "when a PDC payment is marked as a deposit.",
    )
    deposit_payable_account_id = fields.Many2one(
        'account.account',
        string="Deposit Payable Account",
        company_dependent=True,
        domain="[('account_type', 'in', ['liability_current', 'liability_non_current', 'liability_payable'])]",
        help="This account will be used instead of the default payable account "
             "when a PDC payment is marked as a deposit.",
    )

    @api.depends_context("company")
    def _compute_total_outstanding_pdc(self):
        pdc_wizard_obj = self.env["pdc.wizard"].sudo()
        for partner in self:
            total_outstanding_pdc = 0

            for pdc_payment in pdc_wizard_obj.search(
                    [("partner_id", "=", partner.id), ("state", "not in", ["draft", "done", "cancel"]),
                     ("payment_type", "=", "receive_money"),
                     ("company_id", "child_of", self.env.company.root_id.id)]):
                amount = pdc_payment.payment_amount

                if partner.currency_id != pdc_payment.currency_id:
                    amount = pdc_payment.currency_id._convert(amount, partner.currency_id, pdc_payment.company_id,
                                                              pdc_payment.payment_date)

                total_outstanding_pdc += amount

            partner.total_outstanding_pdc = total_outstanding_pdc

    def _compute_pdc_count(self):
        for partner in self:
            partner.pdc_count = self.env["pdc.wizard"].search_count([("partner_id", "=", partner.id)])

    def action_view_pdc_payments(self):
        self.ensure_one()
        action = {
            'name': 'PDC Payments',
            'type': 'ir.actions.act_window',
            'res_model': 'pdc.wizard',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.id),('state', 'in', ['done' , 'cancel'])],
            'context': {'default_partner_id': self.id},
        }
        return action
