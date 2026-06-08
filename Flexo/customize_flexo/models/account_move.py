# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = "account.move"

    job_code = fields.Char(compute="_compute_job_code", string="Job Code", store=True, readonly=True)
    job_name = fields.Char(compute="_compute_job_name", string="Job Name", store=True, readonly=True)
    total_cm = fields.Float(compute="_compute_total_cm", digits="Product Unit of Measure", string="Total CM",
                            store=True, readonly=True)
    sub_customer_id = fields.Many2one("res.partner", string="Sub Customer", readonly=False, tracking=True,
                                      index=True,
                                      domain="[('agent_id','=',partner_id),('customer_type', '=', 'sub_customer'),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    @api.depends("line_ids.sale_line_ids", "line_ids.purchase_line_id")
    def _compute_job_code(self):
        for move in self:
            job_code = False
            if move.move_type in ["out_invoice", "out_refund"]:
                job_code = ",".join(sale_order.job_code for sale_order in
                                    move.line_ids.mapped("sale_line_ids.order_id").filtered(lambda o: o.job_code))
            elif move.move_type in ["in_invoice", "in_refund"]:
                job_code = ",".join(purchase_order.job_code for purchase_order in
                                    move.line_ids.mapped("purchase_order_id").filtered(lambda o: o.job_code))

            move.job_code = job_code

    @api.depends("line_ids.sale_line_ids")
    def _compute_job_name(self):
        for move in self:
            move.job_name = ",".join(
                sale_order_line.job_name for sale_order_line in
                move.line_ids.mapped("sale_line_ids").filtered(lambda l: l.job_name))

    @api.depends("line_ids.has_total_cm", "line_ids.quantity")
    def _compute_total_cm(self):
        for move in self:
            move.total_cm = sum(line.quantity for line in
                                move.line_ids.filtered(lambda l: l.display_type == "product").filtered(
                                    lambda l: l.has_total_cm))

    def recompute_job_code(self):
        for move in self:
            move._compute_job_code()

    @api.onchange("partner_id")
    def onchange_partner(self):
        if self.sub_customer_id.agent_id != self.partner_id:
            self.sub_customer_id = False

    def _get_mail_template(self):
        return (
            'account.email_template_edi_credit_note'
            if all(move.move_type == 'out_refund' for move in self)
            else 'customize_flexo.email_template_task_invoice_ready'
        )


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    has_total_cm = fields.Boolean(related="product_id.has_total_cm", string="Has Total CM", readonly=True, store=True)
    machine_sale_line_id = fields.Many2one("sale.order.line", string="Machine Sale Line",
                                           compute="_compute_machine_sale_order_line_id")
    sub_customer_id = fields.Many2one("res.partner", string="Sub Customer",
                                      compute="_compute_sub_customer_id", inverse="_inverse_sub_customer_id",
                                      store=True,
                                      readonly=False, precompute=True,
                                      domain="[('agent_id','=',partner_id),('customer_type', '=', 'sub_customer'),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    def _compute_sub_customer_id(self):
        for line in self:
            line.sub_customer_id = line.move_id.sub_customer_id

    def _compute_machine_sale_order_line_id(self):
        for line in self:
            machine_sale_line = False
            if line.sale_line_ids.filtered(lambda l: l.product_variant_machine):
                machine_sale_lines = line.sale_line_ids.mapped("order_id.order_line").filtered(
                    lambda l: not l.product_variant_machine)

                if machine_sale_lines:
                    machine_sale_line = machine_sale_lines[0]

            line.machine_sale_line_id = machine_sale_line

    @api.onchange("sub_customer_id")
    def _inverse_sub_customer_id(self):
        self._conditional_add_to_compute("account_id", lambda line: (line.display_type == "payment_term"))

    @api.onchange("partner_id")
    def onchange_partner(self):
        if self.sub_customer_id.agent_id != self.partner_id:
            self.sub_customer_id = False
