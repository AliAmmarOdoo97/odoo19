# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class PosConfig(models.Model):
    _inherit = 'pos.config'

    # Discount Control for Cashier Role
    discount_allow_cashier = fields.Boolean(
        string='Allow Manual Discount (Cashier)',
        default=True,
        help='Allow cashiers to give manual discounts on orders.'
    )
    discount_max_cashier = fields.Float(
        string='Max Discount % (Cashier)',
        default=10.0,
        help='Maximum discount percentage that cashiers can apply. Set to 0 to block all discounts.',
        digits=(16, 2)
    )

    # Discount Control for Manager Role
    discount_allow_manager = fields.Boolean(
        string='Allow Manual Discount (Manager)',
        default=True,
        help='Allow managers to give manual discounts on orders.'
    )
    discount_max_manager = fields.Float(
        string='Max Discount % (Manager)',
        default=50.0,
        help='Maximum discount percentage that managers can apply. Set to 0 to block all discounts.',
        digits=(16, 2)
    )

    @api.constrains('discount_max_cashier', 'discount_max_manager')
    def _check_discount_max_values(self):
        """Validate that discount max values are between 0 and 100"""
        for config in self:
            if config.discount_max_cashier < 0 or config.discount_max_cashier > 100:
                raise ValidationError(_('Cashier Max Discount % must be between 0 and 100.'))
            if config.discount_max_manager < 0 or config.discount_max_manager > 100:
                raise ValidationError(_('Manager Max Discount % must be between 0 and 100.'))

    @api.model
    def _load_pos_data_fields(self, config):
        """Load discount control fields to POS frontend"""
        fields_list = super()._load_pos_data_fields(config)
        # Ensure use_pricelist is included (required by core _load_pos_data_read)
        if 'use_pricelist' not in fields_list:
            fields_list.append('use_pricelist')
        fields_list.extend([
            'discount_allow_cashier',
            'discount_max_cashier',
            'discount_allow_manager',
            'discount_max_manager',
        ])
        return fields_list

    @api.model
    def _load_pos_data_read(self, records, config):
        """Override to safely handle use_pricelist field"""
        read_records = super()._load_pos_data_read(records, config)
        if not read_records:
            return read_records
        
        # Ensure use_pricelist exists in the record to prevent KeyError
        record = read_records[0]
        if 'use_pricelist' not in record:
            # If use_pricelist is missing, set it from the actual config record
            record['use_pricelist'] = config.use_pricelist if hasattr(config, 'use_pricelist') else False
        
        return read_records

