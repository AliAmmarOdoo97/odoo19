# -*- coding: utf-8 -*-


from odoo import models, fields


class ResPartners(models.Model):
    _inherit = 'res.partner'

    main_logo_document_id = fields.Many2one("documents.document", string="Main Logo",
                                            domain=[("folder_id.logo_customers", "=", True)])
