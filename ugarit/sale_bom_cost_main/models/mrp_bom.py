# -*- coding: utf-8 -*-

from odoo import api, fields, models


class MrpBom(models.Model):
    _inherit = "mrp.bom"

    # Ensure BOM Reference is always filled.
    code = fields.Char("Reference", required=True)

    color_code = fields.Char(string="Color Code" , required=True)

    vehicle_brand_id = fields.Many2one(
        "fleet.vehicle.model.brand",
        string="Vehicle Brand",
        required=True
    )
    vehicle_model_id = fields.Many2one(
        "fleet.vehicle.model",
        string="Vehicle Model",
        domain="[('brand_id', '=', vehicle_brand_id)]",

        help="Vehicle model for this BoM; only models of the selected brand are selectable.",
    )

    @api.onchange("vehicle_brand_id")
    def _onchange_vehicle_brand_id(self):
        if self.vehicle_model_id and self.vehicle_model_id.brand_id != self.vehicle_brand_id:
            self.vehicle_model_id = False
