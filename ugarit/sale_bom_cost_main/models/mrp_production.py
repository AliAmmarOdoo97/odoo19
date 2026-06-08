# -*- coding: utf-8 -*-

import hashlib
import math

from odoo import _, models
from odoo.exceptions import UserError
from odoo.fields import Command


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def action_confirm(self):
        for production in self:
            if not production.bom_id:
                raise UserError(
                    _("You must set a Bill of Materials before confirming this manufacturing order.")
                )
            if not (production.bom_id.color_code or "").strip():
                raise UserError(
                    _(
                        "The Bill of Materials must have a Color Code before you can confirm "
                        "this manufacturing order."
                    )
                )
        res = super().action_confirm()
        self._sale_bom_cost_create_producing_lots_on_confirm()
        return res

    def _sale_bom_cost_create_producing_lots_on_confirm(self):
        """Standard Odoo does not create lots on confirm; only on Generate Serial / Mark Done.

        Create finished lots/serials right after confirm so names use BoM color + sequence.
        """
        for mo in self:
            if mo.product_tracking not in ("lot", "serial"):
                continue
            if mo.lot_producing_ids:
                continue
            color = (mo.bom_id.color_code or "").strip() if mo.bom_id else ""
            if not color:
                continue
            if mo.product_tracking == "lot":
                mo.lot_producing_ids = [Command.create(mo._prepare_stock_lot_values())]
            else:
                n = mo._sale_bom_cost_serial_slots_to_create()
                mo.lot_producing_ids = [
                    Command.create(mo._prepare_stock_lot_values()) for __ in range(n)
                ]
                mo.qty_producing = len(mo.lot_producing_ids)
                mo._set_qty_producing()

    def _sale_bom_cost_serial_slots_to_create(self):
        self.ensure_one()
        qty = self.product_uom_id._compute_quantity(
            self.product_qty, self.product_id.uom_id, rounding_method="HALF-UP"
        )
        return max(1, int(math.ceil(qty - 1e-10)))

    def _prepare_stock_lot_values(self):
        self.ensure_one()
        color = (self.bom_id.color_code or "").strip() if self.bom_id else ""
        if color:
            name = self._next_lot_name_for_bom_color(color)
            return {
                "product_id": self.product_id.id,
                "name": name,
            }
        return super()._prepare_stock_lot_values()

    def _bom_color_lot_sequence_code(self, company, color_code):
        digest = hashlib.sha256(
            f"{company.id}\0{color_code}".encode("utf-8")
        ).hexdigest()
        return f"mrp.bom.lot.color.{digest}"

    def _get_or_create_bom_color_lot_sequence(self, company, color_code):
        code = self._bom_color_lot_sequence_code(company, color_code)
        Sequence = self.env["ir.sequence"].sudo()
        seq = Sequence.search(
            [("code", "=", code), ("company_id", "=", company.id)], limit=1
        )
        if not seq:
            seq = Sequence.create(
                {
                    "name": _("Manufacturing lot (%s)", color_code),
                    "code": code,
                    "implementation": "standard",
                    "prefix": "",
                    "suffix": "",
                    "padding": 5,
                    "number_next": 1,
                    "number_increment": 1,
                    "company_id": company.id,
                }
            )
        return seq

    def _next_lot_name_for_bom_color(self, color_code):
        """Lot name = color code + padded sequence number (e.g. #asdw00005)."""
        self.ensure_one()
        company = self.company_id
        seq = self._get_or_create_bom_color_lot_sequence(company, color_code)
        Lot = self.env["stock.lot"].sudo()
        for __ in range(100):
            number_part = seq.next_by_id()
            name = f"{color_code}{number_part}"
            exists = Lot.search(
                [
                    ("product_id", "=", self.product_id.id),
                    "|",
                    ("company_id", "=", False),
                    ("company_id", "=", company.id),
                    ("name", "=", name),
                ],
                limit=1,
            )
            if not exists:
                return name
        raise UserError(
            _("Could not generate a unique lot/serial number for color code %s.", color_code)
        )
