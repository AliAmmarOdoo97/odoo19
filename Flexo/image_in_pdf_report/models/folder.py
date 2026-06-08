# -*- coding: utf-8 -*-

from odoo import fields, models


class DocumentsDocument(models.Model):
    _inherit = "documents.document"

    logo_customers = fields.Boolean(string="Logo Customers")
