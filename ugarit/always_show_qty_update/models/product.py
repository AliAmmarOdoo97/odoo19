# -*- coding: utf-8 -*-

from odoo import models, api


class ProductProduct(models.Model):
    _inherit = 'product.product'

    @api.depends('product_tmpl_id')
    def _compute_show_qty_update_button(self):
        """Override to always show the quantity update button"""
        for product in self:
            product.show_qty_update_button = True


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @api.depends('product_variant_count', 'tracking')
    def _compute_show_qty_update_button(self):
        """Override to always show the quantity update button"""
        for product in self:
            product.show_qty_update_button = True

