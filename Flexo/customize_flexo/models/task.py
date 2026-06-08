# -*- coding: utf-8 -*-
import base64
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _


class Task(models.Model):
    _inherit = "project.task"
    _order = "priority desc,date_last_stage_update,sequence, id desc"

    job_name = fields.Char(related="sale_line_id.job_name", string="Job Name", readonly=True, store=True)
    sub_customer_id = fields.Many2one(related="sale_line_id.order_id.sub_customer_id", string="Sub Customer",
                                      readonly=True, store=True)
    print_side = fields.Selection(related="sale_line_id.print_side", string="Print Side", readonly=True, store=True)
    print_material_kind = fields.Selection(related="sale_line_id.print_material_kind", string="Print Material Kind",
                                           readonly=True, store=True)
    print_material_size = fields.Float(related="sale_line_id.print_material_size", string="Print Material Size (mm)",
                                       readonly=True, store=True)
    lamination_material_kind = fields.Selection(related="sale_line_id.lamination_material_kind",
                                                string="Lamination Material Kind", readonly=True, store=True)
    left_photocell = fields.Boolean(related="sale_line_id.left_photocell", string="Left photocell", readonly=True,
                                    store=True)
    left_photocell_mark = fields.Selection(related="sale_line_id.left_photocell_mark", string="Left Photocell Mark",
                                           readonly=True, store=True)
    left_photocell_path = fields.Selection(related="sale_line_id.left_photocell_path", string="Left Photocell Path",
                                           readonly=True, store=True)
    right_photocell = fields.Boolean(related="sale_line_id.right_photocell", string="Right photocell", readonly=True,
                                     store=True)
    right_photocell_mark = fields.Selection(related="sale_line_id.right_photocell_mark", string="Right Photocell Mark",
                                            readonly=True, store=True)
    right_photocell_path = fields.Selection(related="sale_line_id.right_photocell_path", string="Right Photocell Path",
                                            readonly=True, store=True)
    barcode = fields.Boolean(related="sale_line_id.barcode", string="Barcode", readonly=True, store=True)
    barcode_number = fields.Char(related="sale_line_id.barcode_number", string="Barcode Number", readonly=True,
                                 store=True)
    line_width = fields.Float(related="sale_line_id.line_width", string="Line Width (mm)", readonly=True, store=True)
    line_repeat = fields.Float(related="sale_line_id.line_repeat", string="Line Repeat", readonly=True, store=True)
    print_width = fields.Float(related="sale_line_id.print_width", string="Print Width (mm)", readonly=True,
                               store=True)
    machine_id = fields.Many2one(related="sale_line_id.machine_id", string="Machine's Name", readonly=True, store=True)
    project_type_id = fields.Many2one(related="sale_line_id.project_type_id", string="Project Type", readonly=True,
                                      store=True)
    project_type = fields.Selection(related="machine_id.project_type_id.type", string="Project Type", readonly=True,
                                    store=True)
    delivery_city = fields.Selection([
        ("istanbul", "Istanbul"),
        ("gazi_antep", "Gazi Antep"),
        ("erbil", "Erbil"),
        ("cairo", "Cairo")], compute="_compute_delivery_city", string="Delivery City", readonly=True,
        store=True)
    lpi_line_id = fields.Many2one(related="sale_line_id.lpi_line_id", string="LPI", readonly=True, store=True)
    lpi_value = fields.Float(related="sale_line_id.lpi_value", string="LPI", readonly=True, store=True)
    machine_print_width = fields.Float(related="sale_line_id.machine_print_width", string="Machine's Print Width",
                                       readonly=True, store=True)
    machine_color_count = fields.Integer(related="sale_line_id.machine_color_count", string="Machine's Color Count",
                                         readonly=True, store=True)
    machine_thickness_id = fields.Many2one(related="sale_line_id.machine_thickness_id", string="Machine's Thickness",
                                           readonly=True, store=True)
    machine_thickness_name = fields.Char(related="machine_thickness_id.name", string="Machine's Thickness")

    machine_notes = fields.Html(related="sale_line_id.machine_notes", string="Machine's Notes", readonly=True,
                                store=True)
    distortion = fields.Float(related="sale_line_id.distortion", string="Distortion", readonly=True, store=True)
    displacement_type = fields.Selection(related="sale_line_id.displacement_type", string="Displacement Type",
                                         readonly=True, store=True)
    displacement_value_id = fields.Many2one(related="sale_line_id.displacement_value_id", string="Displacement value",
                                            readonly=True, store=True)
    product_variant_line_id = fields.Many2one(related="sale_line_id.product_variant_line_id", string="Product Variant",
                                              readonly=True, store=True)
    product_plate_kind_value = fields.Char(compute="_compute_product_plate_kind_value", string="Plate Kind")
    product_variant_vendor_pricelist_id = fields.Many2one(related="sale_line_id.product_variant_vendor_pricelist_id",
                                                          string="Vendor Pricelist", readonly=True, store=True)
    vendor_designer_id = fields.Many2one(related="product_variant_vendor_pricelist_id.vendor_designer_id",
                                         string="Vendor Designer", readonly=True, store=True)
    vendor_production_id = fields.Many2one(related="product_variant_vendor_pricelist_id.vendor_production_id",
                                           string="Vendor Production", readonly=True, store=True)
    microdot = fields.Boolean(related="sale_line_id.microdot", string="Microdot", readonly=True, store=True)
    logo = fields.Boolean(related="sale_line_id.logo", string="Logo", readonly=True, store=True)
    cut_mask = fields.Boolean(related="sale_line_id.cut_mask", string="Cut Mask", readonly=True, store=True)
    cut_line = fields.Boolean(related="sale_line_id.cut_line", string="Cut Line", readonly=True, store=True)
    separation = fields.Boolean(related="sale_line_id.separation", string="Separation", readonly=True, store=True)
    cromalin = fields.Boolean(related="sale_line_id.cromalin", string="Cromalin", readonly=True, store=True)
    cylinder_id = fields.Many2one(related="sale_line_id.cylinder_id", string="Cylinder", readonly=True, store=True)
    cylinder_repeat = fields.Float(related="sale_line_id.cylinder_repeat", string="Cylinder Repeat", readonly=True,
                                   store=True)
    row_height = fields.Float(related="sale_line_id.row_height", string="Row Height (mm)", readonly=True, store=True)
    plate_height = fields.Float(related="sale_line_id.plate_height", string="Plate Height (mm)", readonly=True,
                                store=True)
    color_count = fields.Integer(related="sale_line_id.color_count", string="Color Count", readonly=True, store=True)
    color_pantone = fields.Boolean(related="sale_line_id.color_pantone", string="Color Pantone", readonly=True,
                                   store=True)
    color_line_ids = fields.Many2many("sale.order.color.line", compute="_compute_color_line_ids",
                                      string="Color Lines", store=True, readonly=True)
    pantone_line_ids = fields.Many2many("sale.order.pantone.line", compute="_compute_pantone_line_ids",
                                        string="Pantone Lines", store=True, readonly=True)
    full_print_width = fields.Float(related="sale_line_id.full_print_width", string="Full Print Width (mm)",
                                    readonly=True, store=True)
    full_print_height = fields.Float(related="sale_line_id.full_print_height", string="Full Print Height (mm)",
                                     readonly=True, store=True)
    cm_discount = fields.Boolean(related="sale_line_id.cm_discount", string="CM Discount", readonly=True, store=True)
    discount_value = fields.Float(related="sale_line_id.discount_value", string="Discount Value (CM)", readonly=True,
                                  store=True)
    total_cm = fields.Float(related="sale_line_id.total_cm", string="Total CM", readonly=True, store=True)
    material_color = fields.Selection(related="sale_line_id.material_color", string="Material Color", readonly=True,
                                      store=True)
    no_copies = fields.Integer(related="sale_line_id.no_copies", string="No. of Copies", readonly=True, store=True)
    label_width = fields.Float(related="sale_line_id.label_width", string="Label Width", readonly=True, store=True)
    label_height = fields.Float(related="sale_line_id.label_height", string="Label Height", readonly=True, store=True)
    length_mm = fields.Float(related="sale_line_id.length_mm", string="Length (mm)", readonly=True, store=True)
    width_mm = fields.Float(related="sale_line_id.width_mm", string="Width (mm)", readonly=True, store=True)
    height_mm = fields.Float(related="sale_line_id.height_mm", string="Height (mm)", readonly=True, store=True)
    acetate_height = fields.Float(related="sale_line_id.acetate_height", string="Acetate Height", readonly=True,
                                  store=True)
    edge_bead_id = fields.Many2one(related="sale_line_id.edge_bead_id", string="Edge Bead", readonly=True, store=True)
    prova = fields.Boolean(related="sale_line_id.prova", string="Prova", readonly=True, store=True)
    silicon = fields.Boolean(related="sale_line_id.silicon", string="Silicon", readonly=True, store=True)
    web_guide = fields.Boolean(related="sale_line_id.web_guide", string="Web Guide", readonly=True, store=True)
    turkish_print_card = fields.Html(string="Turkish Print Card")
    job_code = fields.Char(string="Job Code", readonly=True, copy=False)
    documents_folder_id = fields.Many2one(
        related="project_id.documents_folder_id",
        string="Documents Folder",
    )
    job_document_folder_id = fields.Many2one(
        "documents.document",
        string="Workspace Job",
        domain=[("type", "=", "folder")],
        readonly=True,
        copy=False,
    )
    attachment_link = fields.Char(string="Attachment Link", readonly=True, copy=False)
    main_image = fields.Binary(compute="_compute_main_image", string="Main Image")
    po_vendor_id = fields.Many2one("res.partner", compute="_compute_po_vendor_id", string="Vendor", store=True,
                                   readonly=True)
    show_change_product_variant_button = fields.Boolean(compute="_compute_show_change_product_variant_button",
                                                        string="Show Change Product Variant Button")
    is_task_done = fields.Boolean(string="Is Task Done", copy=False, tracking=True, readonly=True)
    document_count = fields.Integer(compute="_compute_document_count", string="Document Count")

    # new processing date field
    processing_date = fields.Datetime(string="", required=False, )

    @api.depends("document_ids")
    def _compute_document_count(self):
        for task in self:
            task.document_count = len(task.document_ids)

    def action_view_documents_project_task(self):
        """Open Documents app on the job folder (Odoo 19 replacement for documents_project action)."""
        self.ensure_one()
        folder = self.job_document_folder_id or self.documents_folder_id
        action = self.env["ir.actions.actions"]._for_xml_id("documents.document_action_preference")
        context = {
            "active_id": self.id,
            "active_model": "project.task",
            "default_partner_id": self.partner_id.id,
        }
        if folder:
            context["searchpanel_default_user_folder_id"] = str(folder.id)
        return action | {
            "view_mode": "kanban,list",
            "context": context,
        }


    def print_daily_all_tasks_report(self, city_name=""):
        # tamplate_id = "customize_flexo.report_task_id_report"
        today = fields.Date.to_string(fields.Date.today() - relativedelta(days=1))
        report_action = self.env['ir.actions.report'].sudo()
        domain = [('processing_date', '>=', today + " 00:00:00"), ('processing_date', '<=', today + " 23:59:59")]

        if city_name == "istanbul":
            domain.append(('delivery_city', '=', 'istanbul'))
        if city_name == "gaziantep":
            domain.append(('delivery_city', '=', 'gazi_antep'))
        if city_name == "erbil":
            domain.append(('delivery_city', '=', 'erbil'))
        if city_name == "cairo":
            domain.append(('delivery_city', '=', 'cairo'))

        tasks = self.env['project.task'].search(domain, order='job_code ASC')

        if tasks:
            # Generate the report and get the report content for the specific tasks
            content, content_type = report_action._render_qweb_pdf('customize_flexo.report_task_report', tasks.ids)

            # Create a new attachment
            download_name = f"{today} {city_name} Daily Report.pdf"
            attachment = self.env['ir.attachment'].create({
                'name': download_name,
                'type': 'binary',
                'datas': base64.encodebytes(content),
                'res_model': self._name,
                'res_id': self.id,
                'mimetype': 'application/pdf'
            })

            # Download the attachment
            return {
                'type': 'ir.actions.act_url',
                'url': '/web/content/%s?download=1' % attachment.id,
                'target': 'self',
            }
        return False

    def _compute_product_plate_kind_value(self):
        for task in self:
            task.product_plate_kind_value = task.product_variant_line_id.product_variant_id.product_template_attribute_value_ids.filtered(
                lambda pta: pta.attribute_id.is_plate_kind).product_attribute_value_id.name

    @api.depends("sale_line_id.color_line_ids")
    def _compute_color_line_ids(self):
        for task in self:
            task.color_line_ids = [(6, 0, task.sale_line_id.color_line_ids.ids)]

    @api.depends("sale_line_id.pantone_line_ids")
    def _compute_pantone_line_ids(self):
        for task in self:
            task.pantone_line_ids = [(6, 0, task.sale_line_id.pantone_line_ids.ids)]

    def _compute_main_image(self):
        for task in self:
            main_image_documents = task.document_ids.filtered(lambda d: d.task_file_type == 'main')
            task.main_image = main_image_documents and main_image_documents[0].datas or False

    @api.depends("sale_line_id.state")
    def _compute_po_vendor_id(self):
        for task in self:
            purchase_orders = task.sudo().sale_line_id.order_id._get_purchase_orders()
            task.po_vendor_id = purchase_orders and purchase_orders[0].partner_id or False

    @api.depends("sale_line_id.delivery_city", "child_ids.sale_line_id.delivery_city")
    def _compute_delivery_city(self):
        for task in self:
            if task.sale_line_id:
                delivery_city = task.sale_line_id.delivery_city
            else:
                sale_lines = task.mapped("child_ids.sale_line_id")
                delivery_city = sale_lines and sale_lines[0].delivery_city or False

            task.delivery_city = delivery_city

    def recompute_delivery_city(self):
        for task in self:
            task._compute_delivery_city()

    def _compute_show_change_product_variant_button(self):
        for task in self:
            task.show_change_product_variant_button = (task.sale_line_id and task.stage_id.change_product_variant)

    def _prepare_parent_folder_document(self, name, parent_folder):
        return {
            "name": name,
            "type": "folder",
            "folder_id": parent_folder.id,
            "notification_first_time": parent_folder.notification_first_time,
        }

    def generate_documents_structure(self):
        job_code_dots = self.sale_line_id.order_id.job_code_dots
        if job_code_dots and self.documents_folder_id:
            parent_folder = self.documents_folder_id
            Document = self.env["documents.document"]

            for item_job_code in job_code_dots.split("."):
                item_folder = Document.search([
                    ("folder_id", "=", parent_folder.id),
                    ("name", "=", item_job_code),
                    ("type", "=", "folder"),
                ], limit=1)
                if not item_folder:
                    item_folder = Document.create(
                        self._prepare_parent_folder_document(item_job_code, parent_folder))

                parent_folder = item_folder

            if parent_folder:
                self.write({"job_document_folder_id": parent_folder.id})

        return True

    def send_message_notification_channel(self):
        stage = self.stage_id
        if stage.notification_mail_channel_id and stage.notification_template_id:
            notification_template = stage.notification_template_id
            body = notification_template._render_field("body_html", self.ids, post_process=True, compute_lang=True)[
                self.id]
            subject = notification_template._render_field("subject", self.ids, compute_lang=True)[self.id]

            stage.notification_mail_channel_id.message_post(body=body, subject=subject, message_type="comment",
                                                            subtype_xmlid="mail.mt_comment")

        return True

    @api.model
    def create(self, vals):
        res = super(Task, self).create(vals)

        if res.sale_line_id:
            if res.partner_id not in res.message_partner_ids:
                res._message_subscribe([res.partner_id.id])

            attachments = self.env["ir.attachment"].search(
                [("res_id", "=", res.sale_line_id.order_id.id), ("res_model", "=", "sale.order")])
            if attachments:
                attachments_task = attachments.copy()
                attachments_task.write({
                    "res_id": res.id,
                    "res_model": self._name
                })

            # generate documents structure
            res.generate_documents_structure()

        res.send_message_notification_channel()
        return res

    def write(self, vals):
        update_stage = False
        if "stage_id" in vals.keys():
            update_stage = True

        print("Sdcksckjsjk",vals)
        res = super(Task, self).write(vals)

        if update_stage:
            email_template_vendors = self.env.ref("customize_flexo.email_template_task_download_package_vendors", False)
            for task in self:
                documents_package = task.document_ids.filtered(lambda d: d.task_file_type == "package")
                if documents_package and not documents_package[0].send_notification_first_time:
                    task.write({"state": "04_waiting_normal", "package_download_pending": True})

                task.send_message_notification_channel()

                if task.sale_line_id and (
                        task.project_id.processing_stage_id == task.stage_id or task.project_id.vendor_follower_removal_stage_id == task.stage_id):
                    partner_ids = set()
                    if task.vendor_designer_id:
                        partner_ids.add(task.vendor_designer_id.id)

                    if task.vendor_production_id:
                        partner_ids.add(task.vendor_production_id.id)

                    if task.project_id.processing_stage_id == task.stage_id:
                        purchase_orders = task.sudo().sale_line_id.order_id._get_purchase_orders()
                        if purchase_orders:
                            purchase_orders.button_confirm()

                        if partner_ids:
                            task._message_subscribe(list(partner_ids))

                        if email_template_vendors and task.get_vendors_task():
                            if not task.access_token:
                                task._portal_ensure_token()

                            email_template_vendors.sudo().send_mail(task.id, force_send=True)

                    if task.project_id.vendor_follower_removal_stage_id == task.stage_id and partner_ids:
                        task.message_unsubscribe(list(partner_ids))

                    # set processing date
                    if not task.processing_date:
                        task.processing_date = fields.Datetime.now()

        return res

    def action_add_services_sale(self):
        if not self.sale_line_id:
            return

        action = self.sudo().env.ref("customize_flexo.action_add_service_sale_task_wizard")
        result = action.read()[0]
        result["context"] = {"default_company_id": self.sale_line_id.company_id.id}

        return result

    def action_change_product_variant(self):
        if not self.show_change_product_variant_button:
            return

        action = self.sudo().env.ref("customize_flexo.action_change_product_variant_sale_task_wizard")
        result = action.read()[0]
        result["context"] = {"default_machine_id": self.machine_id.id}

        return result

    def check_credit_limit_client(self):
        result = super(Task, self).check_credit_limit_client()

        sale_line = self.sale_line_id
        partner = sale_line.order_partner_id

        if not result and partner.use_partner_credit_limit:
            product_variant_machine_line = sale_line.order_id.order_line.filtered(lambda l: l.product_variant_machine)
            if product_variant_machine_line:
                tax_base_line_dict = product_variant_machine_line._convert_to_tax_base_line_dict()
                tax_base_line_dict.update({"quantity": self.total_cm})
                tax_results = self.env["account.tax"]._compute_taxes([tax_base_line_dict])
                totals = list(tax_results["totals"].values())[0]
                price_total = totals["amount_untaxed"] + totals["amount_tax"]
                updated_credit = partner.credit + sale_line.order_id.amount_total + price_total
                if updated_credit > partner.credit_limit:
                    return True
        return result

    def action_update_product_variant_machine_line(self):
        sale_order = self.sale_line_id.order_id
        product_variant_machine_line = sale_order.order_line.filtered(lambda l: l.product_variant_machine)
        if product_variant_machine_line:
            sale_order.action_unlock()
            product_variant_machine_line.write({"product_uom_qty": self.total_cm})
            sale_order.action_done()

        return True

    def action_other_operations_after_approved(self):
        if self.sale_line_id:
            self.action_update_product_variant_machine_line()

            # create invoice and post
            invoices = self.sale_line_id.order_id._create_invoices(final=True)
            invoices.action_post()

            if self.machine_id:
                self.write({
                    "turkish_print_card": self.sudo().env["ir.ui.view"]._render_template(
                        "customize_flexo.turkish_card_data_table",
                        self.sale_line_id._prepare_turkish_card_data_table_template())
                })

        return super(Task, self).action_other_operations_after_approved()

    def action_upload_main_image(self):
        result = super(Task, self).action_upload_main_image()

        if self.job_document_folder_id:
            result["context"]["default_folder_id"] = self.job_document_folder_id.id

        return result

    def action_upload_separation_document(self):
        result = super(Task, self).action_upload_separation_document()

        if self.job_document_folder_id:
            result["context"]["default_folder_id"] = self.job_document_folder_id.id

        return result

    def action_upload_package_document(self):
        result = super(Task, self).action_upload_package_document()

        if self.job_document_folder_id:
            result["context"]["default_folder_id"] = self.job_document_folder_id.id

        return result

    def action_upload_cromalin_document(self):
        return {
            'type': 'ir.actions.act_window',
            "name": _("Upload Cromalin"),
            "view_mode": 'form',
            "res_model": "documents.document",
            "context": {
                "default_task_file_type": "cromalin",
                "default_res_model": "project.task",
                "default_res_id": self.id,
                "default_partner_id": self.partner_id.id,
                "default_folder_id": self.job_document_folder_id.id or self.documents_folder_id.id,
                "default_tag_ids": [(6, 0, self.env["documents.tag"].search([("task_tag_type", "=", "cromalin")]).ids)]
            },
            "view_id": self.env.ref("customize_flexo.view_customize_flexo_document_upload_cromalin_form").id,
            "target": "new"
        }

    def show_approve_reject_portal_buttons(self):
        if not self.env.user.orders_access:
            return False

        return super().show_approve_reject_portal_buttons()

    def get_vendors_task(self):
        vendors = False
        if self.vendor_designer_id:
            vendors = str(self.vendor_designer_id.id)

        if self.vendor_production_id:
            if vendors:
                vendors += ","
            vendors += str(self.vendor_production_id.id)

        return vendors

    def show_download_package_vendor(self):
        current_partner = self.env.user.partner_id
        if self.sale_line_id and self.project_id.processing_stage_id == self.stage_id and current_partner == self.vendor_designer_id:
            return True

        return False

    def show_done_processing_vendor(self):
        current_partner = self.env.user.partner_id
        if self.sale_line_id and self.project_id.processing_stage_id == self.stage_id and current_partner == self.vendor_production_id:
            return True

        return False

    def get_download_package_url(self):
        return "%s/task/download/package?token=%s" % (self.get_base_url(), self.access_token)


class ProjectTaskChecklistLine(models.Model):
    _inherit = "project.task.checklist.line"

    def action_checked(self):
        if self.is_checked:
            return

        super(ProjectTaskChecklistLine, self).action_checked()

        if self.option_id.received_po:
            pickings = self.task_id.sudo().sale_line_id.order_id._get_purchase_orders().mapped("picking_ids").filtered(
                lambda p: p.state not in ["done", "cancel"])

            if pickings:
                pickings.action_set_quantities_to_reservation()
                pickings.button_validate()

        if self.option_id.set_quantities:
            pickings = self.task_id.sudo().sale_line_id.order_id.picking_ids.filtered(
                lambda p: p.state not in ["done", "cancel"])

            if pickings:
                pickings.action_set_quantities_to_reservation()
