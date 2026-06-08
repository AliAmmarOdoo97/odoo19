# -*- coding: utf-8 -*-
from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    job_code = fields.Char(compute="_compute_job_code", string="Job Code", store=True, readonly=True)

    @api.depends("order_line.sale_order_id")
    def _compute_job_code(self):
        for purchase_order in self:
            sale_orders = purchase_order._get_sale_orders()
            purchase_order.job_code = ",".join(sale_order.job_code for sale_order in sale_orders)
