# -*- coding: utf-8 -*-

from odoo.addons.stock_picking_batch.models.stock_picking import StockPicking
from odoo.osv import expression


def _get_possible_pickings_domain(self):
    self.ensure_one()
    domain = [
        # ('id', '!=', self.id),
        ('company_id', '=', self.company_id.id if self.company_id else False),
        ('immediate_transfer', '=', False),
        ('state', '=', 'assigned'),
        ('picking_type_id', '=', self.picking_type_id.id),
        ('batch_id', '=', False),
    ]

    if self.picking_type_id.batch_group_by_partner:
        domain = expression.AND([domain, [('partner_id', '=', self.partner_id.id)]])
    if self.picking_type_id.batch_group_by_destination:
        domain = expression.AND([domain, [('partner_id.country_id', '=', self.partner_id.country_id.id)]])
    if self.picking_type_id.batch_group_by_src_loc:
        domain = expression.AND([domain, [('location_id', '=', self.location_id.id)]])
    if self.picking_type_id.batch_group_by_dest_loc:
        domain = expression.AND([domain, [('location_dest_id', '=', self.location_dest_id.id)]])

    return domain


setattr(StockPicking, "_get_possible_pickings_domain", _get_possible_pickings_domain)
