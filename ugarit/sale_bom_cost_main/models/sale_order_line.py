from odoo import _, api, fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _check_sale_line_bom_when_required(self):
        for order in self:
            invalid = order.order_line.filtered(
                lambda l: not l.display_type
                and not l.is_downpayment
                and l.product_id
                and l.product_template_id.sale_line_bom_required
                and not l.bom_id
            )
            if invalid:
                products = ", ".join(invalid.mapped("product_id.display_name"))
                raise UserError(
                    _(
                        "The following products require a Bill of Materials on the "
                        "sales order line. Select a BoM on each line before confirming "
                        "the order:\n%(products)s",
                        products=products,
                    )
                )

    def action_sync_bom_to_mo(self):
        for rec in self:
            # 1. Check if we actually have Manufacturing Orders
            if rec.mrp_production_count > 0:
                for mo in rec.mrp_production_ids:
                    # 2. Find the SO Line that matches this MO's product
                    # We use .filtered to find the line with the same product
                    matching_line = rec.order_line.filtered(lambda l: l.product_id == mo.product_id)
                    # 3. If a match is found and that line has a custom BoM set
                    # Note: This assumes you added 'bom_id' to sale.order.line
                    if matching_line and matching_line[0].bom_id:
                        mo.write({
                            'bom_id': matching_line[0].bom_id.id,
                            'state' : 'draft'
                        })
                       

    def action_confirm(self):
        self._check_sale_line_bom_when_required()
        res = super(SaleOrder, self).action_confirm()
        self.action_sync_bom_to_mo()
        return res

class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    bom_id = fields.Many2one(
        "mrp.bom",
        string="Bill of Material",
        domain="[('product_tmpl_id', '=', product_template_id)]",
        help="Main Bill of Material used for this product on this sale line.",
    )
    bom_cost = fields.Monetary(
        string="BoM Total Cost",
        compute="_compute_bom_cost",
        store=True,
        currency_field="currency_id",
        help="Cost of the selected BoM, computed from its component lines.",
    )

    @api.depends(
        "bom_id",
        "bom_id.bom_line_ids",
        "bom_id.bom_line_ids.product_id",
        "bom_id.bom_line_ids.product_qty",
    )
    def _compute_bom_cost(self):
        for line in self:
            cost = 0.0
            if line.bom_id:
                for bom_line in line.bom_id.bom_line_ids:
                    if bom_line.product_id:
                        cost += bom_line.product_id.standard_price * bom_line.product_qty
            line.bom_cost = cost

    def _prepare_procurement_values(self):
        values = super()._prepare_procurement_values()
        if self.bom_id:
            values["bom_id"] = self.bom_id
        return values



