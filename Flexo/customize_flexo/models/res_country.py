from odoo import api, fields, models


class Country(models.Model):
    _inherit = 'res.country'

    require_second_shipping_options = fields.Boolean(string="", )
