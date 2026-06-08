# -*- coding: utf-8 -*-
from odoo import models, fields


class Document(models.Model):
    _inherit = "documents.document"

    notification_first_time = fields.Boolean(
        string="Notification First Time",
        default=True,
        help="Notification first time download files from share documents",
    )
