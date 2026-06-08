# -*- coding: utf-8 -*-

from odoo import fields, models, api


class ChangeProductVariantSaleTaskWizard(models.TransientModel):
    _name = "change.product.variant.sale.task"
    _description = "Change Product Variant Sale Order Task"

    machine_id = fields.Many2one("machine.machine", string="Machine's Name", required=True)
    machine_product_variant_line_ids = fields.One2many(related="machine_id.product_variant_line_ids",
                                                       string="Machine's Product Variants")
    product_variant_line_id = fields.Many2one("machine.product.variant.line", string="Product Variant",
                                              domain="[('id','=',machine_product_variant_line_ids)]", required=True)
    product_variant_id = fields.Many2one(related="product_variant_line_id.product_variant_id", string="Product Variant",
                                         readonly=True, store=True)
    product_variant_vendor_pricelist_id = fields.Many2one("machine.product.variant.vendor.pricelist",
                                                          string="Vendor Pricelist", required=True,
                                                          domain="[('machine_id','=',machine_id),('product_variant_id','=',product_variant_id)]")

    @api.onchange("product_variant_line_id")
    def onchange_product_variant_line_id(self):
        product_variant_vendor_pricelist = False
        if self.product_variant_line_id:
            product_variant_vendor_pricelists = self.machine_id.product_variant_vendor_pricelist_ids.filtered(
                lambda vp: vp.product_variant_id == self.product_variant_id)
            product_variant_vendor_pricelist = product_variant_vendor_pricelists and product_variant_vendor_pricelists[
                0] or False

        self.product_variant_vendor_pricelist_id = product_variant_vendor_pricelist

    def action_apply(self):
        task = self.env["project.task"].browse(self._context.get("active_id", False))
        if not task.show_change_product_variant_button:
            return

        sale_order_line = task.sale_line_id
        if not sale_order_line:
            return

        if sale_order_line.product_variant_line_id != self.product_variant_line_id:
            sale_order = sale_order_line.order_id
            sale_order.action_unlock()
            sale_order_line.write({
                "product_variant_line_id": self.product_variant_line_id.id,
                "product_variant_vendor_pricelist_id": self.product_variant_vendor_pricelist_id.id
            })

            product_variant_machine_line = sale_order.order_line.filtered(lambda l: l.product_variant_machine)
            if product_variant_machine_line:
                product_variant_machine_line.write({
                    "name": self.product_variant_line_id.display_name,
                    "product_id": self.product_variant_id.id,
                })

            sale_order.action_done()
        return True
