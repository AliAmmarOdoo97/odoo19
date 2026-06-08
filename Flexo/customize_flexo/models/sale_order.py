# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    attachment_link = fields.Char(string="Attachment Link")
    partner_separation_id = fields.Many2one("res.partner", string="Separation Address",
                                            compute="_compute_partner_separation_id", store=True, readonly=False,
                                            precompute=True,
                                            domain="['|',('id','=',partner_id),'&',('parent_id','=',partner_id),('separations_emails', '=', True),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    partner_invoice_id = fields.Many2one(
        domain="['|',('id','=',partner_id),('parent_id','=',partner_id),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    partner_shipping_id = fields.Many2one(
        domain="['|',('id','=',partner_id),('parent_id','=',partner_id),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    job_code = fields.Char(string="Job Code", readonly=True, copy=False)
    job_code_dots = fields.Char(string="Job Code (Dots)", readonly=True, copy=False)
    customer_type = fields.Selection(related="partner_id.customer_type", readonly=True, store=True)
    sub_customer_id = fields.Many2one("res.partner", string="Sub Customer",
                                      domain="[('agent_id','=',partner_id),('customer_type', '=', 'sub_customer'),'|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    reorder_of = fields.Char(string="Reorder of", copy=False, readonly=True)
    project_type = fields.Selection([
        ("digital", "Digital"),
        ("label", "Label"),
        ("analog", "Analog"),
        ("montage", "Montage")], compute="_compute_project_type", string="Project Type", readonly=True, store=True)

    @api.depends('partner_id', 'sub_customer_id')
    def _compute_partner_invoice_id(self):
        for order in self:
            if order.partner_id.customer_type == 'sub_customer':
                if order.partner_id.agent_id.customer_type == 'agent_by_name':
                    order.partner_invoice_id = order.partner_id.agent_id
                    order.sub_customer_id = order.partner_id
                    order.partner_id = order.partner_id.agent_id
                else:
                    order.partner_invoice_id = order.partner_id
            elif order.partner_id.customer_type == 'agent_by_commission':
                order.partner_invoice_id = order.sub_customer_id
            elif order.partner_id.customer_type == 'agent_by_name':
                order.partner_invoice_id = order.partner_id
            else:
                order.partner_invoice_id = order.partner_id

    @api.depends('partner_id', 'sub_customer_id')
    def _compute_partner_shipping_id(self):
        for order in self:
            if order.partner_id.customer_type == 'sub_customer':
                if order.partner_id.agent_id.customer_type == 'agent_by_name':
                    order.partner_shipping_id = order.partner_id.agent_id
                else:
                    order.partner_shipping_id = order.partner_id
            elif order.partner_id.customer_type == 'agent_by_commission':
                order.partner_shipping_id = order.sub_customer_id
            elif order.partner_id.customer_type == 'agent_by_name':
                order.partner_shipping_id = order.partner_id
            else:
                order.partner_shipping_id = order.partner_id

    @api.depends("partner_id")
    def _compute_partner_separation_id(self):
        for order in self:
            partner_separations = order.partner_id.child_ids.filtered(lambda c: c.separations_emails)

            order.partner_separation_id = partner_separations and partner_separations[0] or order.partner_id

    @api.depends("order_line.project_type")
    def _compute_project_type(self):
        for order in self:
            project_types = order.mapped("order_line.project_type")
            order.project_type = project_types and project_types[0] or False

    @api.depends("order_line.machine_id")
    def _compute_warehouse_id(self):
        super()._compute_warehouse_id()

        stock_warehouse_obj = self.env["stock.warehouse"].sudo()
        for order in self:
            delivery_cities = order.mapped("order_line.delivery_city")
            if delivery_cities:
                warehouse = stock_warehouse_obj.search(
                    [("company_id", "=", order.company_id.id), ("delivery_city", "in", delivery_cities)], limit=1)

                if warehouse:
                    order.warehouse_id = warehouse.id

    def copy(self, default=None):
        new_sale_order = super(SaleOrder, self).copy(default=default)

        product_variant_machine_line = new_sale_order.order_line.filtered(lambda l: l.product_variant_machine)
        if product_variant_machine_line:
            product_variant_machine_line.unlink()

        new_sale_order._compute_partner_invoice_id()
        new_sale_order._compute_partner_shipping_id()

        return new_sale_order

    @api.onchange("partner_id")
    def onchange_partner(self):
        if self.sub_customer_id.agent_id != self.partner_id:
            self.sub_customer_id = False

    def action_generate_job_code(self):
        job_code = str(self.date_order.year)[2:]

        partner = self.partner_id
        if self.sub_customer_id and partner.customer_type in ["agent_by_name", "agent_by_commission"]:
            partner = self.sub_customer_id

        job_code += "." + (partner.ref or "") + "." + ("%0*d" % (3, partner.job_number))

        partner.write({"job_number": partner.job_number + 1})

        return self.write({"job_code_dots": job_code, "job_code": job_code.replace(".", "")})

    def action_confirm(self):
        sale_order_line_obj = self.env["sale.order.line"]
        for order in self.filtered(lambda o: o.state in ["draft", "sent"] and o.project_type and not o.job_code):
            order.action_generate_job_code()

        for line in self.filtered(lambda o: o.state in ["draft", "sent"]).mapped("order_line").filtered(
                lambda l: l.product_variant_line_id):
            sale_order_line_obj.create(line._prepare_product_variant_machine())

        return super(SaleOrder, self).action_confirm()

    def _prepare_invoice(self):
        invoice_vals = super()._prepare_invoice()
        if self.sub_customer_id:
            invoice_vals.update({"sub_customer_id": self.sub_customer_id.id})

        return invoice_vals

    def action_sale_reorder(self):
        new_sale_order = self.copy()
        new_sale_order.write({"reorder_of": self.job_code})

        form = self.env.ref("sale.view_order_form")

        return {
            "type": "ir.actions.act_window",
            "res_model": "sale.order",
            "view_mode": "form",
            "res_id": new_sale_order.id,
            "views": [(form.id, "form")],
            "view_id": form.id,
        }


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # Odoo 16 product.packaging → alternative UoMs via product_uom_id in Odoo 19
    product_packaging_id = fields.Many2one(
        comodel_name="uom.uom",
        string="Packaging",
        compute="_compute_product_packaging_id",
        inverse="_inverse_product_packaging_id",
        readonly=False,
        domain="[('id', 'in', allowed_uom_ids)]",
        help="Alternative unit of measure used as sales packaging (Odoo 19).",
    )

    @api.depends("product_uom_id", "product_id.uom_id")
    def _compute_product_packaging_id(self):
        for line in self:
            if (
                line.product_uom_id
                and line.product_id
                and line.product_uom_id != line.product_id.uom_id
            ):
                line.product_packaging_id = line.product_uom_id
            else:
                line.product_packaging_id = False

    def _inverse_product_packaging_id(self):
        for line in self:
            if line.product_packaging_id:
                line.product_uom_id = line.product_packaging_id
            elif line.product_id:
                line.product_uom_id = line.product_id.uom_id

    job_name = fields.Char(string="Job Name")
    print_side = fields.Selection([
        ("surface", "Surface"),
        ("reverse", "Reverse")], string="Print Side")
    print_material_kind = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize")], string="Print Material Kind")
    print_material_size = fields.Float(string="Print Material Size (mm)")
    lamination_material_kind = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize")], string="Lamination Material Kind")
    left_photocell = fields.Boolean(string="Left photocell")
    left_photocell_mark = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize"),
        ("colored", "Colored"),
        ("black", "Black")], string="Left Photocell Mark")
    left_photocell_path = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize"),
        ("colored", "Colored"),
        ("black", "Black")], string="Left Photocell Path")
    right_photocell = fields.Boolean(string="Right photocell")
    right_photocell_mark = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize"),
        ("colored", "Colored"),
        ("black", "Black")], string="Right Photocell Mark")
    right_photocell_path = fields.Selection([
        ("transparent", "Transparent"),
        ("white", "White"),
        ("metalize", "Metalize"),
        ("colored", "Colored"),
        ("black", "Black")], string="Right Photocell Path")
    barcode = fields.Boolean(string="Barcode")
    barcode_number = fields.Char(string="Barcode Number")
    line_width = fields.Float(string="Line Width (mm)")
    line_repeat = fields.Float(string="Line Repeat")
    print_width = fields.Float(compute="_compute_print_width", string="Print Width (mm)", readonly=True, store=True)
    suitable_machine_ids = fields.Many2many("machine.machine", compute="_compute_suitable_machine_ids")
    machine_id = fields.Many2one("machine.machine", string="Machine's Name", domain="[('id','=',suitable_machine_ids)]")

    project_type_id = fields.Many2one(related="machine_id.project_type_id", string="Project Type", readonly=True,
                                      store=True)
    project_type = fields.Selection(related="machine_id.project_type_id.type", string="Project Type", readonly=True,
                                    store=True)

    delivery_city = fields.Selection([
        ("istanbul", "Istanbul"),
        ("gazi_antep", "Gazi Antep"),
        ("erbil", "Erbil"),
        ("cairo", "Cairo")], string="Delivery City")

    machine_lpi_line_ids = fields.One2many(related="machine_id.lpi_line_ids", string="Machine's LPI")
    lpi_line_id = fields.Many2one("machine.lpi.line", string="LPI", domain="[('id','=',machine_lpi_line_ids)]")
    lpi_value = fields.Float(string="LPI")
    machine_print_width = fields.Float(related="machine_id.print_width", string="Machine's Print Width",
                                       readonly=True, store=True)
    machine_color_count = fields.Integer(related="machine_id.color_count", string="Machine's Color Count",
                                         readonly=True, store=True)
    machine_thickness_id = fields.Many2one(related="machine_id.thickness_id", string="Machine's Thickness",
                                           readonly=True, store=True)
    distortion = fields.Float(related="machine_id.distortion", string="Distortion", readonly=True, store=True)
    machine_margin_width = fields.Float(related="machine_id.margin_width", string="Machine's Margin Width",
                                        readonly=True, store=True)
    machine_margin_length = fields.Float(related="machine_id.margin_length", string="Machine's Margin Length",
                                         readonly=True, store=True)
    displacement_type = fields.Selection([
        ("none", "None"),
        ("gradual", "Gradual"),
        ("serial", "Serial")], string="Displacement Type")
    displacement_value_id = fields.Many2one("displacement.value", string="Displacement Value")
    microdot = fields.Boolean(string="Microdot")
    logo = fields.Boolean(string="Logo")
    cut_mask = fields.Boolean(string="Cut Mask")
    cut_line = fields.Boolean(string="Cut Line")
    separation = fields.Boolean(string="Separation")
    cromalin = fields.Boolean(string="Cromalin")
    machine_notes = fields.Html(related="machine_id.notes", string="Machine's Notes", readonly=True, store=True)
    machine_product_variant_line_ids = fields.One2many(related="machine_id.product_variant_line_ids",
                                                       string="Machine's Product Variants")
    product_variant_line_id = fields.Many2one("machine.product.variant.line", string="Product Variant",
                                              domain="[('id','=',machine_product_variant_line_ids)]")
    product_variant_id = fields.Many2one(related="product_variant_line_id.product_variant_id", string="Product Variant",
                                         readonly=True, store=True)
    product_variant_vendor_pricelist_id = fields.Many2one("machine.product.variant.vendor.pricelist",
                                                          string="Vendor Pricelist",
                                                          domain="[('machine_id','=',machine_id),('product_variant_id','=',product_variant_id)]")
    machine_cylinder_line_ids = fields.One2many(related="machine_id.cylinder_line_ids", string="Machine's Cylinders")
    cylinder_line_id = fields.Many2one("machine.cylinder.line", string="Cylinder",
                                       domain="[('id','=',machine_cylinder_line_ids)]")
    cylinder_id = fields.Many2one(related="cylinder_line_id.cylinder_id", string="Cylinder", readonly=True, store=True)
    cylinder_repeat = fields.Float(string="Cylinder Repeat")
    row_height = fields.Float(compute="_compute_row_height", string="Row Height (mm)", readonly=True, store=True)
    plate_height = fields.Float(compute="_compute_plate_height", string="Plate Height", readonly=True,
                                store=True)
    color_count = fields.Integer(compute="_compute_color_count", string="Color Count", readonly=True, store=True)
    color_pantone = fields.Boolean(string="Color Pantone")
    color_line_ids = fields.One2many("sale.order.color.line", "sale_line_id", string="Color Lines", copy=True)
    pantone_line_ids = fields.One2many("sale.order.pantone.line", "sale_line_id", string="Pantone Lines", copy=True)
    full_print_width = fields.Float(compute="_compute_full_print_width", string="Full Print Width (mm)",
                                    readonly=True, store=True)
    full_print_height = fields.Float(compute="_compute_full_print_height", string="Full Print Height (mm)",
                                     readonly=True, store=True)
    cm_discount = fields.Boolean(string="CM Discount")
    discount_value = fields.Float(string="Discount Value (CM)")
    total_cm = fields.Float(compute="_compute_total_cm", string="Total CM", readonly=True, store=True)
    customer_notes = fields.Html(string="Customer Notes")
    product_variant_machine = fields.Boolean("Product Variant Machine", readonly=True)

    label_width = fields.Float(string="Label Width")
    label_height = fields.Float(string="Label Height")

    material_color = fields.Selection([
        ("white", "White"),
        ("brown", "Brown")], string="Material Color")
    length_mm = fields.Float("Length (mm)")
    width_mm = fields.Float("Width (mm)")
    height_mm = fields.Float("Height (mm)")
    no_copies = fields.Integer("No. of Copies", default=1)
    acetate_height = fields.Float(string="Acetate Height")
    edge_bead_id = fields.Many2one("machine.edge.bead", string="Edge Bead")
    prova = fields.Boolean(string="Prova")
    silicon = fields.Boolean(string="Silicon")
    web_guide = fields.Boolean(string="Web Guide")

    @api.depends("order_partner_id", "order_id.sub_customer_id")
    def _compute_suitable_machine_ids(self):
        for line in self:
            domain = line.order_partner_id.customer_type in ["agent_by_name", "agent_by_commission"] and [
                ("partner_id", "=", line.order_id.sub_customer_id.id)] or [
                         ("partner_id", "=", line.order_partner_id.id)]

            line.suitable_machine_ids = self.env["machine.machine"].search(domain)

    @api.depends("line_width", "line_repeat")
    def _compute_print_width(self):
        for line in self:
            line.print_width = line.line_width * line.line_repeat

    @api.depends("cylinder_id.size", "cylinder_repeat")
    def _compute_row_height(self):
        for line in self:
            cylinder_size = line.cylinder_id and line.cylinder_id.size or 0
            line.row_height = line.cylinder_repeat and cylinder_size / line.cylinder_repeat or 0

    @api.depends("cylinder_id.size", "distortion")
    def _compute_plate_height(self):
        for line in self:
            cylinder_size = line.cylinder_id and line.cylinder_id.size or 0
            line.plate_height = cylinder_size - line.distortion

    @api.depends("color_line_ids.is_checked", "pantone_line_ids")
    def _compute_color_count(self):
        for line in self:
            line.color_count = len(line.color_line_ids.filtered(lambda cl: cl.is_checked)) + len(line.pantone_line_ids)

    @api.depends("print_width", "machine_margin_width")
    def _compute_full_print_width(self):
        for line in self:
            line.full_print_width = line.print_width + line.machine_margin_width

    @api.depends("plate_height", "line_repeat", "displacement_type", "machine_margin_length",
                 "displacement_value_id.value")
    def _compute_full_print_height(self):
        for line in self:
            full_print_height = line.plate_height + line.machine_margin_length

            displacement_value = line.displacement_value_id and line.displacement_value_id.value or False
            if line.displacement_type == "gradual":
                full_print_height += displacement_value
            elif line.displacement_type == "serial":
                full_print_height += (displacement_value * (line.line_repeat - 1))

            line.full_print_height = full_print_height

    @api.depends("full_print_width", "full_print_height", "color_count", "discount_value", "color_line_ids.cm2",
                 "pantone_line_ids.cm2", "no_copies")
    def _compute_total_cm(self):
        for line in self:
            if line.project_type not in ["montage", "analog"]:
                total_cm = ((
                                    line.full_print_width * line.full_print_height * line.color_count) / 100) - line.discount_value
            else:
                total_cm = sum(
                    color_line.cm2 for color_line in line.color_line_ids.filtered(lambda cl: cl.is_checked)) + sum(
                    pantone_line.cm2 for pantone_line in line.pantone_line_ids)

                if line.project_type == "analog":
                    total_cm *= line.no_copies

                total_cm -= line.discount_value

            line.total_cm = total_cm

    @api.model
    def default_get(self, fields):
        res = super(SaleOrderLine, self).default_get(fields)

        res.update({
            "color_line_ids": [
                (0, 0, {"color_id": self.env.ref("customize_flexo.sale_order_color_c").id}),
                (0, 0, {"color_id": self.env.ref("customize_flexo.sale_order_color_m").id}),
                (0, 0, {"color_id": self.env.ref("customize_flexo.sale_order_color_y").id}),
                (0, 0, {"color_id": self.env.ref("customize_flexo.sale_order_color_k").id}),
                (0, 0, {"color_id": self.env.ref("customize_flexo.sale_order_color_w").id})
            ]
        })

        return res

    def write(self, vals):
        res = super(SaleOrderLine, self).write(vals)

        ir_ui_view_obj = self.sudo().env["ir.ui.view"]
        for line in self:
            if line.machine_id and line.task_id:
                line.task_id.write({
                    "turkish_print_card": ir_ui_view_obj._render_template(
                        "customize_flexo.turkish_card_data_table", line._prepare_turkish_card_data_table_template())
                })

            if "product_variant_line_id" in vals.keys() and not line.product_variant_machine:
                product_variant_machine_line = line.order_id.order_line.filtered(lambda l: l.product_variant_machine)

                if product_variant_machine_line:
                    if product_variant_machine_line.product_uom_qty != 0:
                        product_uom_qty = product_variant_machine_line.product_uom_qty

                        product_variant_machine_line.write({
                            "product_uom_qty": 0,
                            "product_variant_machine": False
                        })

                        vals_line = line._prepare_product_variant_machine()
                        vals_line.update({"product_uom_qty": product_uom_qty})
                        self.create(vals_line)
                    else:
                        product_variant_machine_line.write({
                            "name": self.product_variant_line_id.display_name,
                            "product_id": self.product_variant_id.id
                        })

        return res

    @api.onchange("left_photocell")
    def onchange_left_photocell(self):
        self.left_photocell_mark = False
        self.left_photocell_path = False

    @api.onchange("right_photocell")
    def onchange_right_photocell(self):
        self.right_photocell_mark = False
        self.right_photocell_path = False

    @api.onchange("barcode")
    def onchange_barcode(self):
        self.barcode_number = False

    @api.onchange("color_pantone")
    def onchange_color_pantone(self):
        self.pantone_line_ids = False

    @api.onchange("cm_discount")
    def onchange_cm_discount(self):
        self.discount_value = False

    @api.onchange("machine_id")
    def onchange_machine_id(self):
        machine = self.machine_id
        lpi_lines = machine.lpi_line_ids
        product_variant_lines = machine.product_variant_line_ids
        cylinder_lines = machine.cylinder_line_ids

        self.lpi_line_id = lpi_lines and lpi_lines[0] or False
        self.lpi_value = machine.lpi_value
        self.product_id = machine.project_type_id.product_id
        self.product_variant_line_id = product_variant_lines and product_variant_lines[0] or False
        self.cylinder_line_id = cylinder_lines and cylinder_lines[0] or False
        self.displacement_value_id = machine.displacement_value_id
        self.delivery_city = machine.delivery_city
        self.displacement_type = machine.displacement_type
        self.microdot = machine.microdot
        self.logo = machine.logo
        self.cut_mask = machine.cut_mask
        self.cut_line = machine.cut_line
        self.separation = machine.separation
        self.cromalin = machine.cromalin
        self.print_side = machine.print_side
        self.web_guide = machine.web_guide
        self.prova = machine.prova
        self.silicon = machine.silicon
        self.edge_bead_id = machine.edge_bead_id
        self.acetate_height = machine.acetate_height
        self.product_uom_qty = 1
        self.price_unit = 0

    @api.onchange("product_variant_line_id")
    def onchange_product_variant_line_id(self):
        product_variant_vendor_pricelist = False
        if self.product_variant_line_id:
            product_variant_vendor_pricelists = self.machine_id.product_variant_vendor_pricelist_ids.filtered(
                lambda vp: vp.product_variant_id == self.product_variant_id)
            product_variant_vendor_pricelist = product_variant_vendor_pricelists and product_variant_vendor_pricelists[
                0] or False

        self.product_variant_vendor_pricelist_id = product_variant_vendor_pricelist

    @api.onchange("displacement_type")
    def onchange_displacement_type(self):
        if self.displacement_type not in ['gradual', 'serial']:
            self.displacement_value_id = False

    def _prepare_turkish_card_data_table_template(self):
        vendors = self.sudo().order_id._get_purchase_orders().mapped("partner_id")

        colors = ",".join(
            color_line.display_name for color_line in self.color_line_ids.filtered(lambda cl: cl.is_checked))
        if self.pantone_line_ids:
            if colors:
                colors += ","
            colors += ",".join(pantone_line.display_name for pantone_line in self.pantone_line_ids)

        product_variant_name = ",".join(value.name for value in
                                        self.product_variant_line_id.product_variant_id.product_template_attribute_value_ids)

        print_side = ""
        if self.print_side == "surface":
            print_side = _("Üst / Surface")
        elif self.print_side == "reverse":
            print_side = _("Alt / Reverse")

        if self.project_type in ["label", "montage"]:
            lpi_name = self.lpi_value or ""
        else:
            lpi_name = self.lpi_line_id.display_name or ""

        return {
            "project_type": self.project_type,
            "vendor_name": vendors and vendors[0].display_name or "",
            "job_name": self.job_name or "",
            "job_code": self.order_id.job_code or "",
            "print_side": print_side,
            "product_variant_name": product_variant_name,
            "cut_mask": self.cut_mask and _("Evet / Yes") or _("Hayır / No"),
            "lpi_name": lpi_name,
            "color_count": self.color_count,
            "colors": colors,
            "delivery_city": self.delivery_city and dict(
                self._fields["delivery_city"]._description_selection(self.env)).get(self.delivery_city) or "",
            "cromalin": self.cromalin and _("Evet / Yes") or _("Hayır / No"),
            "prova": self.prova and _("Evet / Yes") or _("Hayır / No"),
            "silicon": self.silicon and _("Evet / Yes") or _("Hayır / No"),
            "edge_bead": self.edge_bead_id.display_name or "",
            "acetate_height": self.acetate_height
        }

    def _timesheet_create_task_prepare_values(self, project):
        values = super(SaleOrderLine, self)._timesheet_create_task_prepare_values(project)

        job_code = self.order_id.job_code
        values.update({
            "description": self.customer_notes,
            "job_code": job_code,
            "attachment_link": self.order_id.attachment_link
        })

        if self.machine_id:
            values.update({
                "turkish_print_card": self.sudo().env["ir.ui.view"]._render_template(
                    "customize_flexo.turkish_card_data_table", self._prepare_turkish_card_data_table_template())
            })

        if job_code:
            values.update({
                "name": job_code
            })

        return values

    def _prepare_product_variant_machine(self):
        product = self.product_variant_id
        vals = {
            "name": self.product_variant_line_id.display_name,
            "product_id": product.id,
            "order_id": self.order_id.id,
            "product_uom_qty": 0,
            "product_variant_machine": True
        }
        return vals


class SaleOrderColor(models.Model):
    _name = "sale.order.color"
    _description = "Sale Order Color"

    name = fields.Char(string="Name", required=True, translate=True, index=True)
    value = fields.Char(string="Value", required=True)


class SaleOrderColorLine(models.Model):
    _name = "sale.order.color.line"
    _description = "Color Line"
    _rec_name = "color_id"

    sale_line_id = fields.Many2one("sale.order.line", string="Sale Order Line", ondelete="cascade", required=True)
    color_id = fields.Many2one("sale.order.color", string="Color", required=True, readonly=True)
    color_value = fields.Char(related="color_id.value", string="Color Value", readonly=True, store=True)
    is_checked = fields.Boolean(string="Checked")
    width_mm = fields.Float("Width (mm)")
    height_mm = fields.Float("Height (mm)")
    cm2 = fields.Float(compute="_compute_cm2", string="CM 2", readonly=True, store=True)

    @api.depends("width_mm", "height_mm", "sale_line_id.machine_margin_width", "sale_line_id.machine_margin_length",
                 "is_checked")
    def _compute_cm2(self):
        for color_line in self:
            cm2 = 0
            if color_line.is_checked and color_line.width_mm and color_line.height_mm:
                cm2 = ((color_line.width_mm + color_line.sale_line_id.machine_margin_width) *
                       (color_line.height_mm + color_line.sale_line_id.machine_margin_length)) / 100

            color_line.cm2 = cm2


class SaleOrderPantoneColor(models.Model):
    _name = "sale.order.pantone.color"
    _description = "Pantone Color"

    name = fields.Char(string="Name", required=True, translate=True, index=True)
    value = fields.Char(string="Value", required=True)


class SaleOrderPantoneLine(models.Model):
    _name = "sale.order.pantone.line"
    _description = "Pantone Line"
    _rec_name = "color_id"

    sale_line_id = fields.Many2one("sale.order.line", string="Sale Order Line", ondelete="cascade", required=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    color_id = fields.Many2one("sale.order.pantone.color", string="Color", required=True)
    color_value = fields.Char(related="color_id.value", string="Color Value", readonly=True, store=True)
    width_mm = fields.Float("Width (mm)")
    height_mm = fields.Float("Height (mm)")
    cm2 = fields.Float(compute="_compute_cm2", string="CM 2", readonly=True, store=True)

    @api.constrains("color_id")
    def _check_color_id(self):
        for pantone_line in self:
            if self.search_count([("id", "!=", pantone_line.id), ("sale_line_id", "=", pantone_line.sale_line_id.id),
                                  ("color_id", "=", pantone_line.color_id.id)]) != 0:
                raise ValidationError(_("You Can't duplicate pantone color %s for order line %s" % (
                    pantone_line.color_id.display_name, pantone_line.sale_line_id.display_name)))

    @api.depends("width_mm", "height_mm", "sale_line_id.machine_margin_width", "sale_line_id.machine_margin_length")
    def _compute_cm2(self):
        for pantone_line in self:
            cm2 = 0
            if pantone_line.width_mm and pantone_line.height_mm:
                cm2 = ((pantone_line.width_mm + pantone_line.sale_line_id.machine_margin_width) *
                       (pantone_line.height_mm + pantone_line.sale_line_id.machine_margin_length)) / 100

            pantone_line.cm2 = cm2
