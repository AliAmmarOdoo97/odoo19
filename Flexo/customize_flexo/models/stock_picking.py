# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Picking(models.Model):
    _inherit = "stock.picking"

    job_code = fields.Char(compute="_compute_job_code", string="Job Code", store=True, readonly=True)
    job_name = fields.Char(compute="_compute_job_name", string="Job Name", store=True, readonly=True)
    total_qty = fields.Float(compute="_compute_total_qty", string="Total Qty", digits="Product Unit of Measure",
                             store=True, readonly=True)

    @api.depends("sale_id.job_code", "purchase_id.job_code")
    def _compute_job_code(self):
        for picking in self:
            job_code = ""
            if picking.sale_id:
                job_code = picking.sale_id.job_code
            elif picking.purchase_id:
                job_code = picking.purchase_id.job_code

            picking.job_code = job_code

    @api.depends("sale_id.order_line.job_name")
    def _compute_job_name(self):
        for picking in self:
            job_name = ""
            if picking.sale_id:
                job_name = ",".join(line.job_name for line in picking.sale_id.order_line.filtered(lambda l: l.job_name))

            picking.job_name = job_name

    @api.depends("state", "move_line_ids.quantity", "move_line_ids.quantity_product_uom")
    def _compute_total_qty(self):
        for picking in self:
            picking.total_qty = sum(picking.move_line_ids.mapped("quantity_product_uom"))
