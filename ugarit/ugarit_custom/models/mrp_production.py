from odoo import models, _
from odoo.exceptions import UserError


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def action_confirm(self):
        """Override to check if any product in move_raw_ids is in ugarit_inventory_product_ids"""
        for production in self:
            # Get the company's ugarit_inventory_product_ids
            ugarit_products = production.company_id.ugarit_inventory_product_ids
            
            # Only check if there are configured products and move_raw_ids exist
            if ugarit_products and production.move_raw_ids:
                # Get product templates from move_raw_ids
                move_raw_product_templates = production.move_raw_ids.product_id.product_tmpl_id
                
                # Check if any product template is in ugarit_inventory_product_ids
                if not (move_raw_product_templates & ugarit_products):
                    raise UserError(_(
                        "Cannot confirm manufacturing order. "
                        "At least one product in the components (move_raw_ids) must be in the Ugarit Inventory Products list. "
                        "Please add a product from the configured list or update the manufacturing order lines."
                    ))
        
        return super().action_confirm()

