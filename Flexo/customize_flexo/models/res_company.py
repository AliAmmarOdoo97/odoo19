from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    email_from_download_package_vendors = fields.Char(string="Email From (Vendors Package Download)")
