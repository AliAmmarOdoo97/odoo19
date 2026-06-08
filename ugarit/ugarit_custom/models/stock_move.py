from odoo import api, models


class StockMove(models.Model):
    _inherit = "stock.move"

    @api.onchange("product_id")
    def _ugarit_onchange_product_id_production_uom(self):
        """For manufacturing component moves, prefer the Production UoM of the product."""
        # Do not interfere with other stock moves than MO components.
        for move in self:
            if not move.product_id or not move.raw_material_production_id:
                continue
            production_uom = move.product_id.product_tmpl_id.production_uom_id
            if production_uom:
                move.product_uom = production_uom


