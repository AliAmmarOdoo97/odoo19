# -*- coding: utf-8 -*-
from odoo import models, fields, api


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    job_code = fields.Char(related="picking_id.job_code", string="Job Code", store=True, readonly=True)
