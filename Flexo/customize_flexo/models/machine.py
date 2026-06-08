# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MachineTag(models.Model):
    _name = "machine.tag"
    _description = "Machine Tag"

    name = fields.Char(string="Name", required=True, index=True, translate=True)
    color = fields.Integer(string="Color")


class MachineProjectType(models.Model):
    _name = "machine.project.type"
    _description = "Machine Project Type"

    name = fields.Char(string="Name", required=True, index=True, translate=True)
    type = fields.Selection([
        ("digital", "Digital"),
        ("label", "Label"),
        ("analog", "Analog"),
        ("montage", "Montage")], string="Type", required=True)
    product_id = fields.Many2one("product.product", string="Product", required=True)
    product_template_id = fields.Many2one("product.template", string="Product Template", required=True)


class MachineLpi(models.Model):
    _name = "machine.lpi"
    _description = "Machine LPI"
    _rec_name = "value"

    value = fields.Float(string="Value", required=True)


class MachineEdgeBead(models.Model):
    _name = "machine.edge.bead"
    _description = "Machine Edge Bead"

    name = fields.Char(string="Name", required=True, index=True, translate=True)


class Machine(models.Model):
    _name = "machine.machine"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Machine"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Description", required=True, translate=True, index=True, tracking=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    partner_id = fields.Many2one("res.partner", string="Customer", tracking=True,
                                 domain=[("customer_type", "in", ["sub_customer", "direct_customer"])])
    partner_delivery_address_id = fields.Many2one("res.partner", string="Delivery Address", tracking=True,
                                                  domain=[("type", "=", "delivery")])
    partner_email = fields.Char(related="partner_id.email", string="Email", store=True, readonly=True, tracking=True)
    partner_phone = fields.Char(related="partner_id.phone", string="Phone", store=True, readonly=True, tracking=True)
    cylinder_line_ids = fields.One2many("machine.cylinder.line", "machine_id", string="Cylinders", copy=True)
    anilox_line_ids = fields.One2many("machine.anilox.line", "machine_id", string="Aniloxs", copy=True)
    displacement_value_id = fields.Many2one("displacement.value", string="Displacement Value", tracking=True)
    tag_ids = fields.Many2many("machine.tag", string="Tags")
    color_count = fields.Integer(string="Color Count", tracking=True)
    cromalin = fields.Boolean(string="Cromalin", tracking=True)
    cut_line = fields.Boolean(string="Cut Line", tracking=True)
    cut_mask = fields.Boolean(string="Cut Mask", tracking=True)
    separation = fields.Boolean(string="Separation", tracking=True)
    delivery_city = fields.Selection([
        ("istanbul", "Istanbul"),
        ("gazi_antep", "Gazi Antep"),
        ("erbil", "Erbil"),
        ("cairo", "Cairo")], string="Delivery City", tracking=True)
    displacement_type = fields.Selection([
        ("none", "None"),
        ("gradual", "Gradual"),
        ("serial", "Serial")], string="Displacement Type", tracking=True)
    project_type_id = fields.Many2one("machine.project.type", string="Project Type", tracking=True, required=True)
    project_type = fields.Selection(related="project_type_id.type", string="Project Type", readonly=True, store=True)
    product_variant_line_ids = fields.One2many("machine.product.variant.line", "machine_id", string="Product Variants",
                                               required=True, copy=True)
    product_variant_vendor_pricelist_ids = fields.One2many("machine.product.variant.vendor.pricelist", "machine_id",
                                                           string="Vendor Pricelists", required=True, copy=True)
    logo = fields.Boolean(string="Logo", tracking=True)
    lpi_line_ids = fields.One2many("machine.lpi.line", "machine_id", string="LPI", copy=True)
    lpi_value = fields.Float(string="LPI")
    microdot = fields.Boolean(string="Microdot", tracking=True)
    margin_length = fields.Float(string="Margin Length", tracking=True)
    margin_width = fields.Float(string="Margin Width", tracking=True)
    print_width = fields.Float(string="Print Width", tracking=True)
    distortion = fields.Float(string="Distortion", tracking=True)
    thickness_id = fields.Many2one("product.attribute.value", string="Thickness", tracking=True,
                                   domain=[("attribute_id.is_thickness", "=", True)])
    notes = fields.Html(string="Notes")
    web_guide = fields.Boolean(string="Web Guide", tracking=True)
    active = fields.Boolean(string="Active", default=True, tracking=True)
    prova = fields.Boolean(string="Prova", tracking=True)
    silicon = fields.Boolean(string="Silicon", tracking=True)
    acetate_height = fields.Float(string="Acetate Height", tracking=True)
    edge_bead_id = fields.Many2one("machine.edge.bead", string="Edge Bead", tracking=True)
    print_side = fields.Selection([
        ("surface", "Surface"),
        ("reverse", "Reverse")], string="Print Side", tracking=True)

    @api.onchange("displacement_type")
    def onchange_displacement_type(self):
        if self.displacement_type not in ['gradual', 'serial']:
            self.displacement_value_id = False

    @api.onchange("thickness_id")
    def onchange_thickness(self):
        self.product_variant_line_ids = False

    @api.onchange("project_type_id")
    def onchange_project_type(self):
        self.product_variant_line_ids = False

    @api.onchange("product_variant_line_ids")
    def onchange_product_variant_line_ids(self):
        product_variants = self.mapped("product_variant_line_ids.product_variant_id")
        product_variant_vendor_pricelists = self.product_variant_vendor_pricelist_ids
        if product_variant_vendor_pricelists:
            delete_product_variant_vendor_pricelists = product_variant_vendor_pricelists.filtered(
                lambda vp: vp.product_variant_id not in product_variants)
            if delete_product_variant_vendor_pricelists:
                self.product_variant_vendor_pricelist_ids = [(3, delete_product_variant_vendor_pricelist.id) for
                                                             delete_product_variant_vendor_pricelist in
                                                             delete_product_variant_vendor_pricelists]

    def action_product_variant_pricelist_customer(self):
        pricelist = self.partner_id.property_product_pricelist
        if not pricelist:
            return

        pricelist_items = pricelist.item_ids

        # delete  items is related to variants are deleted
        items = pricelist_items.filtered(
            lambda item: item.machine_id == self and not item.machine_product_variant_line_id)
        if items:
            items.unlink()
            pricelist_items = pricelist.item_ids

        new_items = []
        for product_variant_line in self.product_variant_line_ids:
            if pricelist_items.filtered(lambda item: item.product_tmpl_id == product_variant_line.product_template_id
                                                     and item.product_id == product_variant_line.product_variant_id):
                continue

            item = pricelist_items.filtered(
                lambda item: item.machine_id == self and item.machine_product_variant_line_id == product_variant_line)
            if item:
                new_items.append((1, item.id, product_variant_line._prepare_pricelist_item()))
            else:
                new_items.append((0, 0, product_variant_line._prepare_pricelist_item()))

        if new_items:
            pricelist.write({"item_ids": new_items})

        # delete old items for other pricelist when change customer or pricelist of customer
        items = self.env["product.pricelist.item"].search(
            [("pricelist_id", "!=", pricelist.id), ("machine_id", "=", self.id)])

        if items:
            items.unlink()
        return True

    @api.model
    def create(self, vals):
        res = super(Machine, self).create(vals)

        if res.partner_id:
            self.env["res.partner.machine"].with_context(no_update_machine=True).create({
                "partner_id": res.partner_id.id,
                "machine_id": res.id
            })

        res.action_product_variant_pricelist_customer()

        return res

    def write(self, vals):
        old_partner = False
        update_partner = False
        if "partner_id" in vals.keys() and not self._context.get("no_update_machines_partner", False):
            old_partner = self.partner_id
            update_partner = True

        res = super(Machine, self).write(vals)

        if update_partner:
            res_partner_machine_obj = self.env["res.partner.machine"]
            if old_partner:
                partner_machine = res_partner_machine_obj.search(
                    [("partner_id", "=", old_partner.id), ("machine_id", "=", self.id)])
                if partner_machine:
                    partner_machine.with_context(no_update_machine=True).unlink()

            if self.partner_id:
                res_partner_machine_obj.with_context(no_update_machine=True).create({
                    "partner_id": self.partner_id.id,
                    "machine_id": self.id
                })

        if "product_variant_line_ids" in vals.keys() or "partner_id" in vals.keys():
            self.action_product_variant_pricelist_customer()

        return res


class MachineProductVariantLine(models.Model):
    _name = "machine.product.variant.line"
    _description = "Machine Product Variant Line"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Name", required=True, translate=True, index=True)
    machine_id = fields.Many2one("machine.machine", string="Machine", ondelete="cascade", required=True)
    product_template_id = fields.Many2one(related="machine_id.project_type_id.product_template_id",
                                          string="Product Template", readonly=True, store=True)
    thickness_id = fields.Many2one(related="machine_id.thickness_id", string="Thickness", readonly=True, store=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    product_variant_id = fields.Many2one("product.product", string="Product Variant", required=True,
                                         domain="[('product_tmpl_id','=',product_template_id),('product_template_variant_value_ids.product_attribute_value_id','=',thickness_id)]")

    @api.constrains("product_variant_id")
    def _check_product_variant_id(self):
        for machine_product_variant_line in self:
            if self.search_count(
                    [("id", "!=", machine_product_variant_line.id),
                     ("machine_id", "=", machine_product_variant_line.machine_id.id),
                     ("product_variant_id", "=", machine_product_variant_line.product_variant_id.id)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate product variant %s" % machine_product_variant_line.product_variant_id.display_name))

    @api.onchange("product_variant_id")
    def onchange_product_variant_id(self):
        self.name = self.product_variant_id.display_name

    def _prepare_pricelist_item(self):
        return {
            "product_tmpl_id": self.product_template_id.id,
            "product_id": self.product_variant_id.id,
            "machine_id": self.machine_id.id,
            "machine_product_variant_line_id": self.id
        }


class MachineProductVariantVendorPricelist(models.Model):
    _name = "machine.product.variant.vendor.pricelist"
    _description = "Machine Product Variant Vendor Pricelist"
    _rec_name = "vendor_pricelist_id"
    _order = "sequence asc, id asc"

    machine_id = fields.Many2one("machine.machine", string="Machine", ondelete="cascade", required=True)
    suitable_product_variant_ids = fields.Many2many("product.product", compute="_compute_suitable_product_variant_ids")
    product_variant_id = fields.Many2one("product.product", string="Product Variant", required=True,
                                         domain="[('id','=',suitable_product_variant_ids)]")
    vendor_pricelist_id = fields.Many2one("product.supplierinfo", string="Vendor PriceList", required=True,
                                          domain="[('product_id','=',product_variant_id)]")
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    vendor_designer_id = fields.Many2one("res.partner", string="Vendor Designer", required=True,
                                         domain=[("supplier_rank", ">", 0)])
    vendor_production_id = fields.Many2one("res.partner", string="Vendor Production", required=True,
                                           domain=[("supplier_rank", ">", 0)])

    @api.constrains("vendor_pricelist_id")
    def _check_vendor_pricelist_id(self):
        for product_variant_vendor_pricelist in self:
            if self.search_count(
                    [("id", "!=", product_variant_vendor_pricelist.id),
                     ("machine_id", "=", product_variant_vendor_pricelist.machine_id.id),
                     ("product_variant_id", "=", product_variant_vendor_pricelist.product_variant_id.id),
                     ("vendor_pricelist_id", "=", product_variant_vendor_pricelist.vendor_pricelist_id.id)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate product vendor price %s" % product_variant_vendor_pricelist.vendor_pricelist_id.display_name))

    @api.depends("machine_id.product_variant_line_ids.product_variant_id")
    def _compute_suitable_product_variant_ids(self):
        for product_variant_vendor_pricelist in self:
            product_variant_vendor_pricelist.suitable_product_variant_ids = product_variant_vendor_pricelist.machine_id.mapped(
                "product_variant_line_ids.product_variant_id")

    @api.onchange("product_variant_id")
    def onchange_product_variant_id(self):
        if self.product_variant_id and self.vendor_pricelist_id and self.product_variant_id != self.vendor_pricelist_id.product_id:
            self.vendor_pricelist_id = False


class MachineCylinderLine(models.Model):
    _name = "machine.cylinder.line"
    _description = "Machine Cylinder Line"
    _rec_name = "cylinder_id"
    _order = "sequence asc, id asc"

    machine_id = fields.Many2one("machine.machine", string="Machine", ondelete="cascade", required=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    cylinder_id = fields.Many2one("cylinder.cylinder", string="Cylinder", required=True)

    @api.constrains("cylinder_id")
    def _check_cylinder_id(self):
        for machine_cylinder_line in self:
            if self.search_count(
                    [("id", "!=", machine_cylinder_line.id), ("machine_id", "=", machine_cylinder_line.machine_id.id),
                     ("cylinder_id", "=", machine_cylinder_line.cylinder_id.id)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate cylinder %s" % machine_cylinder_line.cylinder_id.display_name))


class MachineLpiLine(models.Model):
    _name = "machine.lpi.line"
    _description = "Machine LPI Line"
    _rec_name = "lpi_id"
    _order = "sequence asc, id asc"

    machine_id = fields.Many2one("machine.machine", string="Machine", ondelete="cascade", required=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    lpi_id = fields.Many2one("machine.lpi", string="LPI", required=True)

    @api.constrains("lpi_id")
    def _check_lpi_id(self):
        for machine_lpi_line in self:
            if self.search_count(
                    [("id", "!=", machine_lpi_line.id), ("machine_id", "=", machine_lpi_line.machine_id.id),
                     ("lpi_id", "=", machine_lpi_line.lpi_id.id)]) != 0:
                raise ValidationError(_("You Can't duplicate lpi %s" % machine_lpi_line.lpi_id.display_name))


class MachineAniloxsLine(models.Model):
    _name = "machine.anilox.line"
    _description = "Machine Aniloxs Line"
    _rec_name = "anilox_id"
    _order = "sequence asc, id asc"

    machine_id = fields.Many2one("machine.machine", string="Machine", ondelete="cascade", required=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    anilox_id = fields.Many2one("anilox.anilox", string="Aniloxs", required=True)

    @api.constrains("anilox_id")
    def _check_anilox_id(self):
        for machine_anilox_line in self:
            if self.search_count(
                    [("id", "!=", machine_anilox_line.id), ("machine_id", "=", machine_anilox_line.machine_id.id),
                     ("anilox_id", "=", machine_anilox_line.anilox_id.id)]) != 0:
                raise ValidationError(_("You Can't duplicate aniloxs %s" % machine_anilox_line.anilox_id.display_name))
