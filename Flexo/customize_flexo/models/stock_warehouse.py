# -*- coding: utf-8 -*-
from odoo import models, fields


class StockWarehouse(models.Model):
    _inherit = "stock.warehouse"

    delivery_city = fields.Selection([
        ("istanbul", "Istanbul"),
        ("gazi_antep", "Gazi Antep"),
        ("erbil", "Erbil"),
        ("cairo", "Cairo")], string="Delivery City")
