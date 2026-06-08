# -*- coding: utf-8 -*-

from odoo import models, fields, api


class StockPickingBatch(models.Model):
    _name = "stock.picking.batch"
    _inherit = ["stock.picking.batch", "portal.mixin"]

    carrier_id = fields.Many2one("delivery.carrier", string="Carrier", check_company=True, tracking=True)
    carrier_tracking_ref = fields.Char(string="Tracking Reference", copy=False, tracking=True)
    carrier_tracking_url = fields.Char(string="Tracking URL", compute="_compute_carrier_tracking_url")
    vendor_id = fields.Many2one("res.partner", string="Vendor", domain=[("supplier_rank", ">", 0)], tracking=True)
    partner_id = fields.Many2one("res.partner", compute="_compute_partner_id", string="Customer", readonly=True,
                                 store=True)
    product_id = fields.Many2one("product.product", string="Product", tracking=True)
    purchase_price = fields.Float(string="Purchase Price", tracking=True)
    purchase_price_2 = fields.Float(string="Purchase Price", tracking=True)
    sales_price = fields.Float(string="Sales Price", tracking=True)
    sales_price_2 = fields.Float(string="Sales Price", tracking=True)
    invoice_ids = fields.Many2many("account.move", string="Invoices", readonly=True, copy=False)

    show_shipping_2 = fields.Boolean(string="", related='partner_id.country_id.require_second_shipping_options')
    vendor_2_id = fields.Many2one("res.partner", string="Vendor 2", domain=[("supplier_rank", ">", 0)], tracking=True)
    product_2_id = fields.Many2one("product.product", string="Product 2", tracking=True)

    vendor_1_pricing_method = fields.Selection(string="", selection=[('weight', 'By Weight'), ('piece', 'By Piece'), ],
                                               required=False, )
    vendor_2_pricing_method = fields.Selection(string="", selection=[('weight', 'By Weight'), ('piece', 'By Piece'), ],
                                               required=False, )

    shipping_weight_1 = fields.Float(string="Shipping Weight (kg)", required=False, )
    shipping_weight_2 = fields.Float(string="Shipping Weight (kg)", required=False, )

    shipping_pieces_1 = fields.Float(string="", required=False, )
    shipping_pieces_2 = fields.Float(string="", required=False, )

    price_per_kg_1 = fields.Float(string="Price Per Kg", required=False, )
    price_per_kg_2 = fields.Float(string="Price Per Kg", required=False, )

    price_per_piece_1 = fields.Float(string="Price Piece Kg", required=False, )
    price_per_piece_2 = fields.Float(string="Price Piece Kg", required=False, )

    validation_date = fields.Datetime(string="Validation Date", copy=False, readonly=True)

    @api.depends("carrier_id", "carrier_tracking_ref")
    def _compute_carrier_tracking_url(self):
        for batch_picking in self:
            carrier_tracking_url = False
            if batch_picking.carrier_id and batch_picking.carrier_tracking_ref:
                if batch_picking.carrier_id:
                    if batch_picking.carrier_id.provider_link :
                        carrier_tracking_url = batch_picking.carrier_id.provider_link + batch_picking.carrier_tracking_ref
                else:
                    carrier_tracking_url = batch_picking.carrier_id.get_tracking_link(batch_picking)
            batch_picking.carrier_tracking_url = carrier_tracking_url

    @api.onchange("vendor_2_pricing_method", 'price_per_kg_2', 'price_per_piece_2', 'shipping_weight_2',
                  'shipping_pieces_2')
    def onchange_vendor_2_pricing_method(self):
        self.purchase_price_2 = 0
        if self.vendor_2_pricing_method:
            self.purchase_price_2 = self.shipping_weight_2 * self.price_per_kg_2 \
                if self.vendor_2_pricing_method == 'weight' \
                else self.shipping_pieces_2 * self.price_per_piece_2

    @api.onchange("vendor_1_pricing_method", 'price_per_kg_1', 'price_per_piece_1', 'shipping_weight_1',
                  'shipping_pieces_1')
    def onchange_vendor_1_pricing_method(self):
        self.purchase_price = 0
        if self.vendor_1_pricing_method:
            self.purchase_price = self.shipping_weight_1 * self.price_per_kg_1 \
                if self.vendor_1_pricing_method == 'weight' \
                else self.shipping_pieces_1 * self.price_per_piece_1

    @api.onchange('partner_id')
    def _set_customer_default_data(self):
        if self.partner_id:
            self.vendor_id = self.partner_id.shipping_vendor_id.id
            self.product_id = self.partner_id.shipping_product_id.id
            if self.show_shipping_2:
                self.vendor_2_id = self.partner_id.shipping_vendor_2_id.id
                self.product_2_id = self.partner_id.shipping_product_2_id.id

        else:
            self.vendor_id = False
            self.product_id = False
            self.vendor_2_id = False
            self.product_2_id = False

    @api.model
    def create(self, values):
        res = super(StockPickingBatch, self).create(values)
        if res.partner_id:
            res.vendor_id = res.partner_id.shipping_vendor_id.id
            res.product_id = res.partner_id.shipping_product_id.id
            if res.show_shipping_2:
                res.vendor_2_id = res.partner_id.shipping_vendor_2_id.id
                res.product_2_id = res.partner_id.shipping_product_2_id.id
        return res

    def _compute_access_url(self):
        super()._compute_access_url()
        for picking_batch in self:
            picking_batch.access_url = f"/my/shipments/{picking_batch.id}"

    @api.depends("picking_ids.partner_id")
    def _compute_partner_id(self):
        for picking_batch in self:
            partners = picking_batch.picking_ids.partner_id
            picking_batch.partner_id = partners and partners[0] or False

    def write(self, vals):
        res = super().write(vals)

        if "picking_ids" in vals.keys():
            for picking_batch in self.filtered(lambda pb: pb.task_id):
                picking_batch.task_id.write({"child_ids": [(6, 0, [])]})

                sale_tasks = picking_batch.picking_ids.mapped("move_ids.sale_line_id").filtered(
                    lambda l: l.product_variant_machine).mapped("order_id.order_line").filtered(
                    lambda l: not l.product_variant_machine).mapped("task_id")

                if sale_tasks:
                    sale_tasks.write({"parent_id": picking_batch.task_id.id})

        return res

    def action_confirm(self):
        res = super(StockPickingBatch, self).action_confirm()

        for picking_batch in self.filtered(lambda pb: pb.task_id):
            sale_tasks = picking_batch.picking_ids.mapped("move_ids.sale_line_id").filtered(
                lambda l: l.product_variant_machine).mapped("order_id.order_line").filtered(
                lambda l: not l.product_variant_machine).mapped("task_id")

            if sale_tasks:
                sale_tasks.write({"parent_id": picking_batch.task_id.id})
                for sale_task in sale_tasks:
                    sale_task.action_check_all()

        return res

    def action_done(self):
        super(StockPickingBatch, self).action_done()

        for picking_batch in self.filtered(lambda pb: pb.task_id):
            sale_tasks = picking_batch.picking_ids.mapped("move_ids.sale_line_id").filtered(
                lambda l: l.product_variant_machine).mapped("order_id.order_line").filtered(
                lambda l: not l.product_variant_machine).mapped("task_id")

            for sale_task in sale_tasks:
                sale_task.action_check_all()

        self.write({"validation_date": fields.Datetime.now()})

    def _prepare_task_batch(self):
        vals = super(StockPickingBatch, self)._prepare_task_batch()

        if self.partner_id:
            vals.update({"partner_id": self.partner_id.id})

        return vals

    def _prepare_customer_vendor_invoice(self, partner, type, invoice_lines):
        return {
            "partner_id": partner.id,
            "invoice_origin": self.name,
            "invoice_date": self.scheduled_date.date(),
            "move_type": type,
            "invoice_line_ids": invoice_lines
        }

    def action_create_invoices(self):
        if self.state != "done" or self.invoice_ids or not self.vendor_id or not self.product_id:
            return

        # create customer invoice and vendor bill
        customers = self.picking_ids.partner_id
        account_move_obj = self.env["account.move"]
        if customers:
            customer = customers[0]
            invoices = []

            # create customer invoice if Sale Price != 0
            if self.sales_price:
                invoice_lines = [(0, 0, {
                    "product_id": self.product_id.id,
                    "price_unit": self.sales_price
                })]
                invoice = account_move_obj.create(
                    self._prepare_customer_vendor_invoice(customer, "out_invoice", invoice_lines))
                invoices.append(invoice.id)
            # create customer 2 invoice if Sale Price != 0 and is Syrian
            if self.sales_price_2 and self.show_shipping_2:
                invoice_lines = [(0, 0, {
                    "product_id": self.product_2_id.id,
                    "price_unit": self.sales_price_2
                })]
                invoice = account_move_obj.create(
                    self._prepare_customer_vendor_invoice(customer, "out_invoice", invoice_lines))
                invoices.append(invoice.id)

            # create vendor bill
            invoice_lines = [(0, 0, {
                "product_id": self.product_id.id,
                "price_unit": self.purchase_price
            })]
            invoice = account_move_obj.create(
                self._prepare_customer_vendor_invoice(self.vendor_id, "in_invoice", invoice_lines))
            invoices.append(invoice.id)

            # create vendor 2 bill if is Syrian
            if self.show_shipping_2:
                invoice_lines = [(0, 0, {
                    "product_id": self.product_2_id.id,
                    "price_unit": self.purchase_price_2
                })]
                invoice = account_move_obj.create(
                    self._prepare_customer_vendor_invoice(self.vendor_2_id, "in_invoice", invoice_lines))
                invoices.append(invoice.id)

            self.write({"invoice_ids": [(6, 0, invoices)]})
        return True

    def action_get_invoices(self):
        if not self.invoice_ids:
            return

        action = self.sudo().env.ref("sale.action_invoice_salesteams")
        result = action.read()[0]

        result["domain"] = [("id", "in", self.invoice_ids.ids)]
        result["context"] = {}
        return result

    def _get_report_base_filename(self):
        self.ensure_one()
        return "Shipment-%s" % (self.name)
