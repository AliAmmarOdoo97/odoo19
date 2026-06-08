# -*- coding: utf-8 -*-
from odoo import models, fields


class ProjectTaskType(models.Model):
    _inherit = "project.task.type"

    notification_mail_channel_id = fields.Many2one("discuss.channel", string="Notification Channel")
    notification_template_id = fields.Many2one("mail.template", string="Notification Email Template",
                                               domain="[('model', '=', 'project.task')]")
    change_product_variant = fields.Boolean(string="Change Product Variant")
    is_shipment = fields.Boolean(string="Is Shipment")
    show_portal_duplicate = fields.Boolean(string="Show Portal Duplicate")
    show_portal_reorder = fields.Boolean(string="Show Portal Re-order")
