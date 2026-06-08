# -*- coding: utf-8 -*-
import base64
import json
import requests
import traceback
import werkzeug.exceptions
from collections import OrderedDict
from odoo import fields, http, _
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError, MissingError
from odoo.http import request, serialize_exception, content_disposition
from odoo.osv.expression import OR
from odoo.tools import groupby as groupbyelem, html_sanitize
from odoo.tools import html_escape
from operator import itemgetter


class PortalAccount(CustomerPortal):
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id

        stock_picking_batch_obj = request.env["stock.picking.batch"]

        if "picking_batch_count" in counters:
            if partner.customer_type == "employees":
                domain = [("partner_id", "=", partner.parent_id.id)]
            else:
                domain = [("partner_id", "=", partner.id)]

            values["picking_batch_count"] = (
                    stock_picking_batch_obj.check_access_rights("read", raise_exception=False) and
                    stock_picking_batch_obj.search_count(domain) or 0)

        return values

    def _picking_batches_get_searchbar_sortings(self):
        values = {
            "scheduled_date": {"label": _("Newest"), "order": "scheduled_date desc", "sequence": 1},
            "name": {"label": _("Name"), "order": "name", "sequence": 2}
        }
        return dict(sorted(values.items(), key=lambda item: item[1]["sequence"]))

    def _picking_batches_get_searchbar_inputs(self):
        values = {
            "all": {"input": "all", "label": _("Search in All"), "order": 1},
            "name": {"input": "name", "label": _("Search in Name"), "order": 2},
            "job_code": {"input": "job_code", "label": _("Search in Job Code"), "order": 3},
            "status": {"input": "status", "label": _("Search in Status"), "order": 4}
        }

        return dict(sorted(values.items(), key=lambda item: item[1]["order"]))

    def _picking_batches_get_search_domain(self, search_in, search):
        search_domain = []
        if search_in in ("name", "all"):
            search_domain.append([('name', 'ilike', search)])
        if search_in in ("job_code", "all"):
            search_domain.append([("picking_ids.job_code", 'ilike', search)])
        if search_in in ('status', 'all'):
            search_domain.append([("state", "ilike",
                                   "draft" if search == "Draft" else "in_progress"
                                   if search == "In Progress" else "done" if search == "Done" else "cancel" if search == "Cancelled" else search)])
        return OR(search_domain)

    @http.route(["/my/shipments", "/my/shipments/page/<int:page>"], type="http", auth="user", website=True)
    def portal_my_picking_batches(self, page=1, stage=None, date_begin=None, date_end=None, sortby=None, search=None,
                                  search_in="all", **kw):
        if not request.env.user.shipments_access:
            return request.redirect("/my")

        values = self._prepare_portal_layout_values()
        searchbar_sortings = self._picking_batches_get_searchbar_sortings()
        searchbar_inputs = self._picking_batches_get_searchbar_inputs()

        stock_picking_batch_obj = request.env["stock.picking.batch"]

        partner = request.env.user.partner_id
        if partner.customer_type == "employees":
            domain = [("partner_id", "=", partner.parent_id.id)]
        else:
            domain = [("partner_id", "=", partner.id)]

        # default sort by value
        if not sortby:
            sortby = "scheduled_date"

        order = searchbar_sortings[sortby]["order"]

        if date_begin and date_end:
            domain += [("scheduled_date", ">", date_begin), ("scheduled_date", "<=", date_end)]

        # stage
        if not stage:
            stage = "all"

        if stage == "under_shipment":
            domain += [("state", "in", ["draft", "in_progress"])]
        elif stage == "sent":
            domain += [("state", "=", "done")]
        elif stage == "cancel":
            domain += [("state", "=", "cancel")]

        # search
        if search and search_in:
            domain += self._picking_batches_get_search_domain(search_in, search)

        # pager
        pager = portal_pager(
            url="/my/shipments",
            url_args={"stage": stage, "date_begin": date_begin, "date_end": date_end, "sortby": sortby,
                      "search_in": search_in, "search": search},
            total=stock_picking_batch_obj.search_count(domain),
            page=page,
            step=self._items_per_page
        )

        picking_batches = stock_picking_batch_obj.search(domain, order=order, limit=self._items_per_page,
                                                         offset=pager["offset"])
        request.session["my_picking_batches_history"] = picking_batches.ids[:100]

        values.update({
            "date": date_begin,
            "date_end": date_end,
            "picking_batches": picking_batches,
            "page_name": "shipment",
            "default_url": "/my/shipments",
            "pager": pager,
            "searchbar_sortings": searchbar_sortings,
            "searchbar_inputs": searchbar_inputs,
            "stage": stage,
            "search_in": search_in,
            "search": search,
            "sortby": sortby
        })

        return request.render("customize_flexo.portal_my_stock_picking_batches", values)

    def _picking_batch_get_page_view_values(self, picking_batch, access_token, **kwargs):
        values = {
            "page_name": "shipment",
            "picking_batch": picking_batch
        }
        return self._get_page_view_values(picking_batch, access_token, values, "my_picking_batches_history", False,
                                          **kwargs)

    @http.route(["/my/shipments/<int:picking_batch_id>"], type="http", auth="user", website=True)
    def portal_my_picking_batch(self, picking_batch_id, access_token=None, report_type=None, download=False, **kw):
        try:
            if not request.env.user.shipments_access:
                return request.redirect("/my")

            picking_batch_sudo = self._document_check_access("stock.picking.batch", picking_batch_id, access_token)
        except (AccessError, MissingError):
            return request.redirect("/my")

        values = self._picking_batch_get_page_view_values(picking_batch_sudo, access_token, **kw)
        return request.render("customize_flexo.portal_my_stock_picking_batch_shipment", values)

    def _task_get_searchbar_inputs(self, milestones_allowed):
        values = super(PortalAccount, self)._task_get_searchbar_inputs(milestones_allowed)
        values["job_name"] = {"input": "job_name", "label": _("Search in Job Name"), 'order': 11}
        values["job_name"] = {"input": "job_name", "label": _("Search in Job Name"), 'order': 12}
        return dict(sorted(values.items(), key=lambda item: item[1]["order"]))

    def _task_get_search_domain(self, search_in, search):
        search_domain = [super(PortalAccount, self)._task_get_search_domain(search_in, search)]

        if search_in in ("job_name", "all"):
            search_domain.append([("job_name", 'ilike', search)])
        return OR(search_domain)

    def _get_my_tasks_searchbar_filters(self, project_domain=None, task_domain=None):
        if request.env.user.show_tasks_as_vendor:
            return {'all': {'label': _('All'), 'domain': [('project_id', '!=', False)]}}

        return super(PortalAccount, self)._get_my_tasks_searchbar_filters(project_domain, task_domain)

    def _prepare_tasks_values(self, page, date_begin, date_end, sortby, search, search_in, groupby, url="/my/tasks",
                              domain=None, su=False):

        groupby = None

        values = super(PortalAccount, self)._prepare_tasks_values(page, date_begin, date_end, sortby, search, search_in,
                                                                  groupby, url, domain, su)

        values.update({
            "searchbar_groupby": False
        })

        if request.env.user.show_tasks_as_vendor:
            values.update({
                "searchbar_sortings": False
            })
        return values

    @http.route(auth="user")
    def portal_my_task(self, task_id, report_type=None, access_token=None, project_sharing=False, **kw):
        return super(PortalAccount, self).portal_my_task(task_id, report_type, access_token, project_sharing, **kw)

    def _task_get_page_view_values(self, task, access_token, **kwargs):
        values = super()._task_get_page_view_values(task, access_token, **kwargs)

        new_task_link_section = []

        new_task_link_section.append({
            "access_url": f"/task/download/separation?token={task.access_token}",
            "title": _("Separation"),
        })
        new_task_link_section.append({
            "access_url": f"/task/download/cromalin?token={task.access_token}",
            "title": _("Cromalin"),
        })

        if task.sale_line_id.order_id:
            if task.stage_id.show_portal_duplicate:
                new_task_link_section.append({
                    "access_url": f"/my/quotes/duplicate?token={task.sale_line_id.order_id.access_token}",
                    "title": _("Duplicate"),
                })

            if task.stage_id.show_portal_reorder:
                new_task_link_section.append({
                    "access_url": f"/my/quotes/reorder?token={task.sale_line_id.order_id.access_token}",
                    "title": _("Re-order"),
                })

        for task_link in values["task_link_section"]:
            if "invoices" in task_link["access_url"] and request.env.user.invoices_access:
                new_task_link_section.append(task_link)

        values["task_link_section"] = new_task_link_section
        return values

    def _prepare_machine_data_quotation(self, machine):
        vals = {
            "id": machine.id,
            "partner_id": machine.partner_id.id,
            "name": machine.name,
            "margin_width": machine.margin_width,
            "project_type": machine.project_type_id.type,
            "thickness": machine.thickness_id.name,
            "print_width": machine.print_width,
            "color_count": machine.color_count,
            "distortion": machine.distortion,
            "margin_length": machine.margin_length,
            "notes": str(machine.notes or ""),
            "delivery_city": machine.delivery_city or "",
            "print_side": machine.print_side or "",
            "displacement_type": machine.displacement_type or "",
            "microdot": machine.microdot and "true" or "false",
            "logo": machine.logo and "true" or "false",
            "cut_mask": machine.cut_mask and "true" or "false",
            "cut_line": machine.cut_line and "true" or "false",
            "separation": machine.separation and "true" or "false",
            "cromalin": machine.cromalin and "true" or "false",
            "prova": machine.prova and "true" or "false",
            "web_guide": machine.web_guide and "true" or "false",
            "silicon": machine.silicon and "true" or "false",
            "acetate_height": machine.acetate_height,
            "edge_bead_id": machine.edge_bead_id.id or "",
            "product_variant_lines": [{"id": product_variant_line.id, "name": product_variant_line.display_name} for
                                      product_variant_line in machine.product_variant_line_ids],
            "cylinder_lines": [{"id": cylinder_line.id,
                                "name": cylinder_line.display_name,
                                "size": cylinder_line.cylinder_id.size
                                } for cylinder_line in machine.cylinder_line_ids],
            "lpi_lines": [{"id": lpi_line.id, "name": lpi_line.display_name} for lpi_line in machine.lpi_line_ids],
            "lpi_value": machine.lpi_value,
            "displacement_value_id": machine.displacement_value_id.id or ""
        }
        return vals

    def _prepare_data_create_quotation(self, sale_order=False, quotation_create=True, duplicate=False):
        order_line = False
        if sale_order:
            order_lines = sale_order.order_line.filtered(lambda l: l.machine_id)
            order_line = order_lines and order_lines[0] or False

            partner = sale_order.partner_id
            machines = partner.machine_ids.mapped("machine_id")
            default_machine_id = order_line and order_line.machine_id.id or False
        else:
            partner = request.env.user.partner_id
            if partner.customer_type == "employees":
                partner = partner.parent_id

            machines = partner.machine_ids.mapped("machine_id")
            default_machine_id = machines and machines[0].id or False

        sub_customers = []
        default_sub_customer_id = False

        if partner.customer_type in ["agent_by_name", "agent_by_commission"]:
            sub_customers = request.env["res.partner"].search(
                [("customer_type", "=", "sub_customer"), ("agent_id", "=", partner.id)])

            machines = sub_customers.mapped("machine_ids.machine_id")
            if sale_order:
                default_sub_customer_id = sale_order.sub_customer_id.id or False
            else:
                default_sub_customer_id = sub_customers and sub_customers[0].id or False
                default_machine_id = machines and machines[0].id or False

        data = {
            "page_name": quotation_create and "Create Order" or "Reorder",
            "quotation_create": True,
            "machines": [self._prepare_machine_data_quotation(machine) for machine in machines],
            "colors": {
                "color_c_id": request.env.ref("customize_flexo.sale_order_color_c").id,
                "color_m_id": request.env.ref("customize_flexo.sale_order_color_m").id,
                "color_y_id": request.env.ref("customize_flexo.sale_order_color_y").id,
                "color_k_id": request.env.ref("customize_flexo.sale_order_color_k").id,
                "color_w_id": request.env.ref("customize_flexo.sale_order_color_w").id,
            },
            "pantone_colors": [{"id": pantone_color.id,
                                "name": pantone_color.name,
                                "value": pantone_color.value} for pantone_color in
                               request.env["sale.order.pantone.color"].sudo().search([])],
            "displacement_values": request.env["displacement.value"].sudo().search([]),
            "edge_beads": request.env["machine.edge.bead"].sudo().search([]),
            "default_machine_id": default_machine_id,
            "partner_id": partner.id,
            "agent_partner": partner.customer_type in ["agent_by_name", "agent_by_commission"],
            "sub_customers": sub_customers,
            "default_sub_customer_id": default_sub_customer_id,
            "reorder_of": (sale_order and not duplicate) and sale_order.job_code or "",
            "copy_order_data": False
        }

        if order_line:
            data.update({
                "copy_order_data": {
                    "job_name": order_line.job_name or "",
                    "print_side": order_line.print_side or "",
                    "print_material_kind": order_line.print_material_kind or "",
                    "lamination_material_kind": order_line.lamination_material_kind or "",
                    "left_photocell": order_line.left_photocell and "true" or "false",
                    "left_photocell_mark": order_line.left_photocell_mark or "",
                    "left_photocell_path": order_line.left_photocell_path or "",
                    "right_photocell": order_line.right_photocell and "true" or "false",
                    "right_photocell_mark": order_line.right_photocell_mark or "",
                    "right_photocell_path": order_line.right_photocell_path or "",
                    "barcode": order_line.barcode and "true" or "false",
                    "barcode_number": order_line.barcode_number or "",
                    "material_color": order_line.material_color or "",
                    "no_copies": order_line.no_copies or "",
                    "print_material_size": order_line.print_material_size or "",
                    "cylinder_line_id": order_line.cylinder_line_id.id or "",
                    "line_repeat": order_line.line_repeat or "",
                    "cylinder_repeat": order_line.cylinder_repeat or "",
                    "line_width": order_line.line_width or "",
                    "label_width": order_line.label_width or "",
                    "label_height": order_line.label_height or "",
                    "length_mm": order_line.length_mm or "",
                    "width_mm": order_line.width_mm or "",
                    "height_mm": order_line.height_mm or "",
                    "displacement_type": order_line.displacement_type or "",
                    "displacement_value_id": order_line.displacement_value_id.id or "",
                    "product_variant_line_id": order_line.product_variant_line_id.id or "",
                    "lpi_line_id": order_line.lpi_line_id.id or "",
                    "lpi_value": order_line.lpi_value or "",
                    "logo": order_line.logo and "true" or "false",
                    "prova": order_line.prova and "true" or "false",
                    "silicon": order_line.silicon and "true" or "false",
                    "acetate_height": order_line.acetate_height or "",
                    "separation": order_line.separation and "true" or "false",
                    "cromalin": order_line.cromalin and "true" or "false",
                    "web_guide": order_line.web_guide and "true" or "false",
                    "edge_bead_id": order_line.edge_bead_id.id or "",
                    "color_line_ids": [{
                        "color_id": color_line.color_id.id,
                        "width_mm": color_line.width_mm,
                        "height_mm": color_line.height_mm
                    } for color_line in order_line.color_line_ids.filtered(lambda cl: cl.is_checked)],
                    "color_pantone": order_line.color_pantone and "true" or "false",
                    "pantone_line_ids": [{
                        "color_id": pantone_line.color_id.id,
                        "width_mm": pantone_line.width_mm,
                        "height_mm": pantone_line.height_mm
                    } for pantone_line in order_line.pantone_line_ids]
                }
            })
        return data

    @http.route()
    def portal_my_quotes(self, **kwargs):
        if request.env.user.show_tasks_as_vendor:
            return request.redirect("/my")
        return super().portal_my_quotes(**kwargs)

    @http.route()
    def portal_my_orders(self, **kwargs):
        if request.env.user.show_tasks_as_vendor:
            return request.redirect("/my")
        return super().portal_my_orders(**kwargs)

    @http.route()
    def portal_my_projects(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        if request.env.user.has_group("base.group_portal"):
            return request.redirect("/my")
        return super().portal_my_projects(page, date_begin, date_end, sortby, **kw)

    @http.route()
    def portal_my_timesheets(
        self,
        page=1,
        sortby=None,
        filterby=None,
        search=None,
        search_in="all",
        groupby="none",
        **kw,
    ):
        if request.env.user.has_group("base.group_portal"):
            return request.redirect("/my")
        return super().portal_my_timesheets(
            page, sortby, filterby, search, search_in, groupby, **kw
        )

    @http.route()
    def portal_my_requests_for_quotation(
        self, page=1, date_begin=None, date_end=None, sortby=None, filterby=None, **kw
    ):
        if request.env.user.show_tasks_as_vendor:
            return request.redirect("/my")
        return super().portal_my_requests_for_quotation(
            page, date_begin, date_end, sortby, filterby, **kw
        )

    @http.route()
    def portal_my_purchase_orders(
        self, page=1, date_begin=None, date_end=None, sortby=None, filterby=None, **kw
    ):
        if request.env.user.show_tasks_as_vendor:
            return request.redirect("/my")
        return super().portal_my_purchase_orders(
            page, date_begin, date_end, sortby, filterby, **kw
        )

    @http.route(["/my/quotes/create"], methods=["GET"], type="http", auth="user", website=True)
    def portal_create_quotation(self, access_token=None, *args, **kwargs):
        if request.env.user.show_tasks_as_vendor or not request.env.user.orders_access:
            return request.redirect("/my")

        return request.render("customize_flexo.portal_quotation_create",
                              self._prepare_data_create_quotation(quotation_create=True))

    @http.route(["/my/quotes/reorder"], methods=["GET"], type="http", auth="user", website=True)
    def quotation_reorder(self, token, **post):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        sale_order = request.env["sale.order"].sudo().search([("access_token", "=", token)])

        if not sale_order:
            return request.not_found()

        return request.render("customize_flexo.portal_quotation_create",
                              self._prepare_data_create_quotation(sale_order, quotation_create=False))

    @http.route(["/my/quotes/duplicate"], methods=["GET"], type="http", auth="user", website=True)
    def quotation_duplicate(self, token, **post):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        sale_order = request.env["sale.order"].sudo().search([("access_token", "=", token)])

        if not sale_order:
            return request.not_found()

        return request.render("customize_flexo.portal_quotation_create",
                              self._prepare_data_create_quotation(sale_order, quotation_create=False, duplicate=True))

    # @http.route(["/my/quotes/validation_data"], methods=["POST"], type="http", website=True, auth="user", csrf=False)
    # def validation_data_page_quotation(self,page):
    #     print("dcjksdjkcsjk")

    def validation_data_quotation(self, data):
        errors = ""

        if not data.get("job_name", False):
            errors += _("<br/> Job Name is required")

        attachment_link = data["attachment_link"]
        if attachment_link:
            try:
                requests.head(attachment_link)
            except Exception as e:
                errors += _("<br/> Invalid Attachment Link")
        elif len(request.httprequest.files.getlist("attachment")) == 0:
            errors += _("<br/> Must add at least one attachment or link")

        partner_obj = request.env["res.partner"]
        partner = partner_obj.browse(int(data["partner_id"]))
        if partner.customer_type in ["agent_by_name", "agent_by_commission"]:
            sub_customer_id = data.get("sub_customer_id", False)
            if not sub_customer_id:
                errors += _("<br/> Sub Customer is required")
            else:
                if not sub_customer_id.isnumeric():
                    errors += _("<br /> Invalid Sub Customer")
                else:
                    sub_customer = partner_obj.browse(int(sub_customer_id))
                    if not sub_customer.exists():
                        errors += _("<br /> Sub Customer is not found")

        machine_id = data.get("machine_id", False)
        project_type = False
        if not machine_id:
            errors += _("<br/> Machine is required")
        else:
            if not machine_id.isnumeric():
                errors += _("<br /> Invalid Machine")
            else:
                machine = request.env["machine.machine"].browse(int(machine_id))
                if not machine.exists():
                    errors += _("<br /> Machine is not found")
                else:
                    project_type = machine.project_type

        if project_type == "digital":
            if not data.get("print_material_size", False):
                errors += _("<br/> Print Material Size is required")

            if not data.get("lamination_material_kind", False):
                errors += _("<br/> Lamination Material Kind is required")

            if not data.get("delivery_city", False):
                errors += _("<br/> Delivery City is required")

            displacement_type = data.get("displacement_type", False)
            if displacement_type:
                displacement_value_id = data.get("displacement_value_id", False)
                if displacement_value_id:
                    if not displacement_value_id.isnumeric():
                        errors += _("<br /> Invalid Displacement Value")
                    else:
                        displacement_value = request.env["displacement.value"].browse(int(displacement_value_id))
                        if not displacement_value.exists():
                            errors += _("<br /> Displacement Value is not found")
                elif displacement_type != "none":
                    errors += _("<br/> Displacement Value is required")
            else:
                errors += _("<br/> Displacement Type is required")

        if project_type not in ["label", "montage"]:
            if not data.get("print_side", False):
                errors += _("<br/> Print Side is required")

        if project_type not in ["analog", "montage"]:
            if not data.get("print_material_kind", False):
                errors += _("<br/> Print Material Kind is required")

            if data["left_photocell"] == "true":
                if not data.get("left_photocell_mark", False):
                    errors += _("<br/> Left Photocell Mark is required")

                if not data.get("left_photocell_path", False):
                    errors += _("<br/> Left Photocell Path is required")

            if data["right_photocell"] == "true":
                if not data.get("right_photocell_mark", False):
                    errors += _("<br/> Right Photocell Mark is required")

                if not data.get("right_photocell_path", False):
                    errors += _("<br/> Right Photocell Path is required")

            if data["barcode"] == "true" and not data.get("barcode_number", False):
                errors += _("<br/> Barcode Number is required")

            cylinder_line_id = data.get("cylinder_line_id", False)
            if cylinder_line_id:
                if not cylinder_line_id.isnumeric():
                    errors += _("<br /> Invalid Cylinder")
                else:
                    cylinder_line = request.env["machine.cylinder.line"].browse(int(cylinder_line_id))
                    if not cylinder_line.exists():
                        errors += _("<br /> Cylinder is not found")

            if not data.get("line_repeat", False):
                errors += _("<br/> Line Repeat is required")

            if not data.get("cylinder_repeat", False):
                errors += _("<br/> Cylinder Repeat is required")
        else:
            if not data.get("width_mm", False):
                errors += _("<br/> Width (mm) is required")

            if not data.get("height_mm", False):
                errors += _("<br/> Height (mm) is required")

        if project_type == "montage":
            if not data.get("material_color", False):
                errors += _("<br/> Material Color is required")

            if not data.get("length_mm", False):
                errors += _("<br/> Length (mm) is required")

        if project_type == "analog":
            if not data.get("no_copies", False):
                errors += _("<br/> No. of Copies is required")

        if project_type == "label":
            if not data.get("label_width", False):
                errors += _("<br/> Label Width is required")

            if not data.get("label_height", False):
                errors += _("<br/> Label Height is required")

        if project_type in ["digital", "analog"]:
            lpi_line_id = data.get("lpi_line_id", False)
            if lpi_line_id:
                if not lpi_line_id.isnumeric():
                    errors += _("<br /> Invalid LPI")
                else:
                    lpi_line = request.env["machine.lpi.line"].browse(int(lpi_line_id))
                    if not lpi_line.exists():
                        errors += _("<br /> LPI is not found")
            else:
                errors += _("<br/> LPI is required")
        else:
            if not data.get("lpi_value", False):
                errors += _("<br/> LPI is required")

        product_variant_line_id = data.get("product_variant_line_id", False)
        if product_variant_line_id:
            if not product_variant_line_id.isnumeric():
                errors += _("<br /> Invalid Product Variant")
            else:
                product_variant_line = request.env["machine.product.variant.line"].browse(int(product_variant_line_id))
                if not product_variant_line.exists():
                    errors += _("<br /> Product Variant is not found")
        else:
            errors += _("<br/> Product Variant is required")

        sale_order_pantone_color_obj = request.env["sale.order.pantone.color"].sudo()
        if data["color_pantone"] == "true":
            pantone_lines = eval(data.get("pantone_lines", "[]"))
            if len(pantone_lines) != 0:
                for pantone_line in pantone_lines:
                    color_id = pantone_line.get("color_id", False)

                    if not color_id:
                        errors += _("<br/> Pantone Color is required")
                        break
                    else:
                        if not color_id.isnumeric():
                            errors += _("<br /> Invalid Pantone Color")
                            break
                        else:
                            color = sale_order_pantone_color_obj.browse(int(color_id))
                            if not color.exists():
                                errors += _("<br /> Pantone Color is not found")
                                break
            else:
                errors += _("<br/> Must add at least one pantone color")
        else:
            one_color = False
            for color_line in eval(data.get("color_lines", "[]")):
                if color_line["is_checked"] == "true":
                    one_color = True
                    break

            if not one_color:
                errors += _("<br/> Must add at least one color")
        return errors

    def _prepare_quotation_line(self, data):
        machine = request.env["machine.machine"].sudo().browse(int(data["machine_id"]))
        product_variant_line = request.env["machine.product.variant.line"].sudo().browse(
            int(data["product_variant_line_id"]))
        cylinder_line_id = data.get("cylinder_line_id", False)
        lpi_line_id = data.get("lpi_line_id", False)
        displacement_value_id = data.get("displacement_value_id", False)
        edge_bead_id = data.get("edge_bead_id", False)

        product = machine.project_type_id.product_id

        product_variant_vendor_pricelists = machine.product_variant_vendor_pricelist_ids.filtered(
            lambda vp: vp.product_variant_id == product_variant_line.product_variant_id)

        barcode = data["barcode"] == "true" and True or False
        left_photocell = data["left_photocell"] == "true" and True or False
        right_photocell = data["right_photocell"] == "true" and True or False

        color_lines = []
        for color_line in eval(data.get("color_lines", "[]")):
            color_line["color_id"] = int(color_line["color_id"])
            color_line["is_checked"] = color_line["is_checked"] == "true" and True or False
            color_lines.append((0, 0, color_line))

        color_pantone = data["color_pantone"] == "true" and True or False
        pantone_lines = []
        if color_pantone:
            for pantone_line in eval(data.get("pantone_lines", "[]")):
                pantone_line["color_id"] = int(pantone_line["color_id"])
                pantone_lines.append((0, 0, pantone_line))

        vals = {
            "machine_id": machine.id,
            "cylinder_line_id": cylinder_line_id and int(cylinder_line_id) or False,
            "lpi_line_id": lpi_line_id and int(lpi_line_id) or False,
            "lpi_value": data["lpi_value"],
            "product_variant_line_id": product_variant_line.id,
            "product_variant_vendor_pricelist_id": product_variant_vendor_pricelists and
                                                   product_variant_vendor_pricelists[0].id or False,
            "displacement_value_id": displacement_value_id and int(displacement_value_id) or False,
            "name": product.display_name,
            "product_id": product.id,
            "product_uom_qty": 1,
            "price_unit": 0,
            "job_name": data["job_name"],
            "print_side": data["print_side"],
            "print_material_kind": data["print_material_kind"],
            "print_material_size": data["print_material_size"],
            "lamination_material_kind": data["lamination_material_kind"],
            "material_color": data["material_color"],
            "no_copies": data["no_copies"],
            "barcode": barcode,
            "barcode_number": barcode and data["barcode_number"] or "",
            "label_width": data["label_width"],
            "label_height": data["label_height"],
            "line_width": data["line_width"],
            "line_repeat": data["line_repeat"],
            "cylinder_repeat": data["cylinder_repeat"],
            "length_mm": data["length_mm"],
            "width_mm": data["width_mm"],
            "height_mm": data["height_mm"],
            "left_photocell": left_photocell,
            "left_photocell_mark": left_photocell and data["left_photocell_mark"] or "",
            "left_photocell_path": left_photocell and data["left_photocell_path"] or "",
            "right_photocell": right_photocell,
            "right_photocell_mark": right_photocell and data["right_photocell_mark"] or "",
            "right_photocell_path": right_photocell and data["right_photocell_path"] or "",
            "color_line_ids": color_lines,
            "color_pantone": color_pantone,
            "pantone_line_ids": pantone_lines,
            "delivery_city": data["delivery_city"],
            "displacement_type": data["displacement_type"],
            "microdot": data["microdot"] == "true" and True or False,
            "logo": data["logo"] == "true" and True or False,
            "cut_mask": data["cut_mask"] == "true" and True or False,
            "cut_line": data["cut_line"] == "true" and True or False,
            "separation": data["separation"] == "true" and True or False,
            "cromalin": data["cromalin"] == "true" and True or False,
            "prova": data["prova"] == "true" and True or False,
            "web_guide": data["web_guide"] == "true" and True or False,
            "silicon": data["silicon"] == "true" and True or False,
            "acetate_height": data["acetate_height"],
            "customer_notes": data["customer_notes"],
            "edge_bead_id": edge_bead_id and int(edge_bead_id) or False,
        }
        return vals

    def _prepare_quotation(self, data):
        sub_customer_id = data.get("sub_customer_id", False)
        vals = {
            "partner_id": int(data["partner_id"]),
            "sub_customer_id": sub_customer_id and int(sub_customer_id) or False,
            "attachment_link": data["attachment_link"],
            "reorder_of": data["reorder_of"],
            "order_line": [(0, 0, self._prepare_quotation_line(data))]
        }
        return vals

    def _prepare_attachment_quotation(self, attachment, quotation):
        vals = {
            "name": attachment.filename,
            "mimetype": attachment.content_type,
            "datas": base64.b64encode(attachment.read()),
            "res_model": "sale.order",
            "res_id": quotation.id
        }
        return vals

    @http.route(["/my/quotes/new"], methods=["POST"], type="http", website=True, auth="user", csrf=False)
    def post_quotation(self, access_token=None, *args, **kwargs):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        header = {"Content-type": "application/json"}
        response_values = {"errors": "", "task_url": ""}
        quotation = False
        try:
            data = {k: v for (k, v) in request.params.items() if k != "attachment"}

            errors = self.validation_data_quotation(data)

            if errors:
                response_values.update({"errors": errors})
            else:
                quotation = request.env["sale.order"].sudo().create(self._prepare_quotation(data))
                quotation.sudo().action_confirm()

                # add attachments for quotation
                attachment_vals = []
                for attachment in request.httprequest.files.getlist("attachment"):
                    attachment_vals.append(self._prepare_attachment_quotation(attachment, quotation))

                if attachment_vals:
                    request.env["ir.attachment"].sudo().create(attachment_vals)

                    for attachment_val in attachment_vals:
                        attachment_val.update({"res_model": "project.task"})

                    if quotation.tasks_ids:
                        for task in quotation.tasks_ids:
                            for attachment_val in attachment_vals:
                                attachment_val.update({"res_id": task.id})

                            request.env["ir.attachment"].sudo().create(attachment_vals)
                            response_values.update({"task_url": task.get_portal_url()})

        except Exception as e:
            traceback.print_exc()
            response_values.update({"errors": str(e)})

            if quotation:
                quotation.sudo().unlink()
        finally:
            return request.make_response(
                data=json.dumps(response_values),
                headers=header
            )

    @http.route(["/my/quotes/create/success"], type="http", auth="user", website=True)
    def portal_create_quotation_success(self, access_token=None, *args, **kwargs):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        return request.render("customize_flexo.portal_quotation_create_success")

    @http.route("/task/download/package", type="http", auth="user", website=True)
    def download_package_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task and not task.show_download_package_vendor():
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect("/my")

        documents_package = task.document_ids.filtered(lambda d: d.task_file_type == "package")
        if not documents_package:
            return request.not_found()

        document_package = documents_package[0]
        stream = request.env["ir.binary"].sudo()._get_stream_from(document_package.sudo().attachment_id)

        res = stream.get_response(**{"as_attachment": True, "max_age": None})
        res.headers["Content-Security-Policy"] = "default-src 'none'"

        # send notification first time
        document_folder = document_package.folder_id
        current_user = request.env.user
        parent_folder = document_folder.folder_id
        if not document_package.send_notification_first_time and document_folder and (
                document_folder.notification_first_time
                or (parent_folder and parent_folder.notification_first_time)):
            document_package.message_post(body=_("Download document by %s" % current_user.display_name),
                                          subject=_("Download Document"),
                                          subtype_xmlid="mail.mt_note")
            document_package.write({"send_notification_first_time": True})

            task.message_post(
                body=_("Download document %s by %s" % (document_package.display_name, current_user.display_name)),
                subject=_("Download Document"),
                subtype_xmlid="mail.mt_note")

            task.write({"state": "1_done", "package_download_pending": False})

        return res

    @http.route("/task/download/separation", type="http", auth="user", website=True)
    def download_separation_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect("/my")

        documents_separation = task.document_ids.filtered(lambda d: d.task_file_type == "separation")
        if not documents_separation:
            return request.not_found()

        document_separation = documents_separation[0]
        stream = request.env["ir.binary"].sudo()._get_stream_from(document_separation.sudo().attachment_id)

        res = stream.get_response(**{"as_attachment": False, "max_age": None})
        res.headers["Content-Security-Policy"] = "default-src 'none'"

        return res

    @http.route("/task/download/cromalin", type="http", auth="user", website=True)
    def download_cromalin_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect("/my")

        documents_cromalin = task.document_ids.filtered(lambda d: d.task_file_type == "cromalin")
        if not documents_cromalin:
            return request.not_found()

        documents_cromalin = documents_cromalin[0]
        stream = request.env["ir.binary"].sudo()._get_stream_from(documents_cromalin.sudo().attachment_id)

        res = stream.get_response(**{"as_attachment": False, "max_age": None})
        res.headers["Content-Security-Policy"] = "default-src 'none'"

        return res

    @http.route("/task/processed", type="http", auth="user", website=True)
    def processed_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task and not task.show_done_processing_vendor():
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect('/my')

        # Move task from processing to processed
        task.action_check_all()

        return request.redirect("/my/tasks")

    @http.route()
    def approve_task(self, token, **kwargs):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        return super().approve_task(token, **kwargs)

    @http.route()
    def reject_task(self, token, **post):
        if not request.env.user.orders_access:
            return request.redirect("/my")

        return super().reject_task(token, **post)

    @http.route("/my/account_statements", type="http", auth="user", methods=["GET", "POST"], website=True, csrf=False)
    def account_statements_report(self, **kw):
        if not request.env.user.account_statements_access:
            return request.redirect("/my")

        lang = request.env.user.lang or get_lang(request.env).code
        if request.httprequest.method == "GET":
            return request.env["ir.ui.view"].with_context(lang=lang)._render_template(
                "customize_flexo.account_statements_filter_report", {
                    "page_name": "Account Statements"
                })

        try:
            cids = request.httprequest.cookies.get("cids",
                                                   str(request.website.company_id.id or request.env.user.company_id.id))
            allowed_company_ids = [int(cid) for cid in cids.split(",")]

            account_partner_ledger_report = request.env.ref("account_reports.partner_ledger_report").with_user(
                request.session.uid).with_context(allowed_company_ids=allowed_company_ids).sudo()

            partner = request.env.user.partner_id
            if partner.customer_type == "employees":
                partner = partner.parent_id

            today = fields.Date.today()
            options = account_partner_ledger_report._get_options({
                "date": {
                    "filter": "custom",
                    "mode": "range",
                    "date_from": request.params.get("start_date") or today,
                    "date_to": request.params.get("end_date") or today
                },
                "partner_ids": [partner.id]
            })

            if request.params.get("print_type", "pdf") == "xlsx":
                report_data = account_partner_ledger_report.export_to_xlsx(options)
            else:
                report_data = account_partner_ledger_report.export_to_pdf(options)

            file_content = report_data["file_content"]
            file_type = report_data["file_type"]

            response_headers = [
                ("Content-Type", account_partner_ledger_report.get_export_mime_type(file_type)),
                ("Content-Disposition", content_disposition(report_data["file_name"])),
            ]

            if file_type == "xlsx":
                response = request.make_response(None, headers=response_headers)
                response.stream.write(file_content)
            else:
                response = request.make_response(file_content, headers=response_headers)

            return response
        except Exception as e:
            print("kkkk", e)
            se = serialize_exception(e)
            error = {
                "code": 200,
                "message": "Odoo Server Error",
                "data": se
            }
            res = request.make_response(html_escape(json.dumps(error)))
            raise werkzeug.exceptions.InternalServerError(response=res) from e
