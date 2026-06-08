# -*- coding: utf-8 -*-
from odoo import models, fields


class DeliverCarrier(models.Model):
    _inherit = "delivery.carrier"

    provider_link = fields.Char(string="Provider Link")
