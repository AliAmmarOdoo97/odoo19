# -*- coding: utf-8 -*-
from odoo import models, fields, api


class StockRule(models.Model):
    _inherit = "stock.rule"

    @api.model
    def _run_buy(self, procurements):
        for procurement, rule in procurements:
            if not procurement.values.get("supplierinfo_id"):
                procurement_group = procurement.values.get("group_id")
                if procurement_group and procurement_group.sale_id and procurement_group.sale_id.order_line.filtered(
                        lambda l: l.product_variant_machine):
                    sale_order = procurement_group.sale_id
                    if sale_order:
                        vendor_pricelists = sale_order.order_line.filtered(
                            lambda l: not l.product_variant_machine).mapped("product_variant_vendor_pricelist_id")

                        if vendor_pricelists:
                            vendor_pricelist = vendor_pricelists[0]
                            procurement.values.update({
                                "supplierinfo_id": vendor_pricelist.vendor_pricelist_id
                            })
                            
        super()._run_buy(procurements)
