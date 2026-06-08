# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    machine_ids = fields.One2many("res.partner.machine", "partner_id", string="Machines")
    customer_type = fields.Selection([
        ("agent_by_name", "Agent by Name"),
        ("agent_by_commission", "Agent by Commission"),
        ("sub_customer", "Sub Customer"),
        ("direct_customer", "Direct Customer"),
        ("employees", "Employees")], string="Customer Type")
    agent_id = fields.Many2one("res.partner", string="Agent",
                               domain=[("customer_type", "in", ["agent_by_name", "agent_by_commission"])])
    type = fields.Selection(selection_add=[("sub_customer", "sub-customer")], ondelete={"sms": "set default"})
    invoices_emails = fields.Boolean(string="Invoices Emails", tracking=True)
    shipments_emails = fields.Boolean(string="Shipments Emails", tracking=True)
    separations_emails = fields.Boolean(string="Separation Emails", tracking=True)
    invoices_access = fields.Boolean(string="Invoices Access", tracking=True)
    shipments_access = fields.Boolean(string="Shipments Access", tracking=True)
    tracking_shipments_access = fields.Boolean(string="Tracking Shipments Access", tracking=True)
    account_statements_access = fields.Boolean(string="Account Statements Access", tracking=True)
    orders_access = fields.Boolean(string="Orders Access", tracking=True)
    job_number = fields.Integer(string="Job Number", default=1, readonly=True)
    show_tasks_as_vendor = fields.Boolean(string="Show Tasks As Vendor")
    invoice_without_currency_symbol = fields.Boolean(string="Invoice without Currency Symbol")
    shipping_vendor_id = fields.Many2one(comodel_name="res.partner", string="", required=False, )
    shipping_product_id = fields.Many2one(comodel_name="product.product", string="", required=False, )
    show_shipping_2 = fields.Boolean(string="", related='country_id.require_second_shipping_options')
    shipping_vendor_2_id = fields.Many2one(comodel_name="res.partner", string="", required=False, )
    shipping_product_2_id = fields.Many2one(comodel_name="product.product", string="", required=False, )

    # will be removed
    is_invoice = fields.Boolean(string="Invoice")
    is_technical = fields.Boolean(string="Technical")
    is_separation = fields.Boolean(string="Separation")

    @api.onchange("customer_type")
    def onchange_customer_type(self):
        if self.customer_type == "sub_customer":
            self.type = "sub_customer"

        if self.customer_type not in ["sub_customer", "direct_customer"]:
            self.machine_ids = False

        if self.customer_type != "sub_customer":
            self.agent_id = False

    @api.onchange("type")
    def onchange_contact_type(self):
        self.invoices_emails = False
        self.shipments_emails = False
        self.separations_emails = False

        if self.customer_type == "sub_customer":
            self.type = "sub_customer"

    @api.onchange("agent_id")
    def onchange_agent(self):
        if self.customer_type == "sub_customer" and self.agent_id and self.agent_id.customer_type == "agent_by_name":
            agent = self.agent_id
            self.property_payment_term_id = agent.property_payment_term_id
            self.property_product_pricelist = agent.property_product_pricelist
            self.shipping_vendor_id = agent.shipping_vendor_id
            self.shipping_product_id = agent.shipping_product_id
            self.property_delivery_carrier_id = agent.property_delivery_carrier_id

    def generate_customer_code(self):
        if self.customer_type in ["agent_by_name", "agent_by_commission"]:
            agents_count = self.search_count([("customer_type", "in", ["agent_by_name", "agent_by_commission"])])
            self.write({"ref": "%0*d" % (2, agents_count)})
        elif self.customer_type == "sub_customer":
            agent = self.agent_id
            if self.customer_type == "sub_customer" and agent and \
                    agent.customer_type in ["agent_by_name", "agent_by_commission"] and agent.ref:
                sub_customers_count = self.search_count(
                    [("agent_id", "=", agent.id), ("customer_type", "=", "sub_customer")])
                self.write({"ref": agent.ref + ".%0*d" % (2, sub_customers_count)})
        elif self.customer_type == "direct_customer":
            direct_customers_count = self.search_count([("customer_type", "=", "direct_customer")])
            self.write({"ref": "%0*d" % (4, direct_customers_count)})

        return True

    def create_pricelist_customer_type(self):
        pricelist = self.sudo().env["product.pricelist"].create({
            "name": self.name + _(" Pricelist"),
            "currency_id": self.env.company.currency_id.id
        })

        return self.write({"property_product_pricelist": pricelist.id})

    @api.model
    def create(self, vals):
        res = super(ResPartner, self).create(vals)

        res.generate_customer_code()

        if res.customer_type in ["direct_customer", "sub_customer"] and not res.property_product_pricelist:
            res.create_pricelist_customer_type()

        return res

    def write(self, vals):
        res = super().write(vals)

        if any(field_name in vals for field_name in
               ["property_payment_term_id", "property_product_pricelist", "shipping_vendor_id", "shipping_product_id",
                "property_delivery_carrier_id"]):
            for partner in self.filtered(lambda p: p.customer_type == "agent_by_name"):
                sub_customers = self.search([("agent_id", "=", partner.id), ("customer_type", "=", "sub_customer")])
                if sub_customers:
                    sub_customers.write({
                        "property_payment_term_id": partner.property_payment_term_id.id,
                        "property_product_pricelist": partner.property_product_pricelist.id,
                        "shipping_vendor_id": partner.shipping_vendor_id.id,
                        "shipping_product_id": partner.shipping_product_id.id,
                        "property_delivery_carrier_id": partner.property_delivery_carrier_id.id,
                    })

        return res

    def cron_reset_job_number_customers_year(self):
        customers = self.search([("job_number", "!=", 1)])
        if customers:
            customers.write({"job_number": 1})


class ResPartnerMachine(models.Model):
    _name = "res.partner.machine"
    _description = "Contact Machine"

    partner_id = fields.Many2one("res.partner", string="Partner", ondelete="cascade", required=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    machine_id = fields.Many2one("machine.machine", string="Machine", domain=[("partner_id", "=", False)],
                                 required=True, ondelete="cascade")
    machine_distortion = fields.Float(related="machine_id.distortion", string="Machine's Distortion", readonly=True,
                                      store=True)
    machine_print_width = fields.Float(related="machine_id.print_width", string="Machine's Print Width", readonly=True,
                                       store=True)
    machine_displacement_value_id = fields.Many2one(related="machine_id.displacement_value_id",
                                                    string="Machine's Displacement Value", readonly=True, store=True)
    machine_displacement_type = fields.Selection(related="machine_id.displacement_type",
                                                 string="Machine's Displacement Type", readonly=True, store=True)
    machine_color_count = fields.Integer(related="machine_id.color_count", string="Machine's Color Count",
                                         readonly=True, store=True)
    machine_thickness_id = fields.Many2one(related="machine_id.thickness_id", string="Machine's Thickness",
                                           readonly=True, store=True)

    @api.model
    def create(self, vals):
        res = super(ResPartnerMachine, self).create(vals)

        res.machine_id.with_context(no_update_machines_partner=True).write({"partner_id": res.partner_id.id})

        return res

    def write(self, vals):
        old_machine = False
        update_machine = False
        if "machine_id" in vals.keys() and not self._context.get("no_update_machine", False):
            old_machine = self.machine_id
            update_machine = True

        res = super(ResPartnerMachine, self).write(vals)

        if update_machine:
            if old_machine:
                old_machine.with_context(no_update_machines_partner=True).write({"partner_id": False})

            if self.machine_id:
                self.machine_id.with_context(no_update_machines_partner=True).write({"partner_id": self.partner_id.id})

        return res

    def unlink(self):
        if not self._context.get("no_update_machine", False):
            for partner_machine in self:
                partner_machine.machine_id.with_context(no_update_machines_partner=True).write({"partner_id": False})

        return super(ResPartnerMachine, self).unlink()
