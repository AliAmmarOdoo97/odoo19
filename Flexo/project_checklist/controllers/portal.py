# -*- coding: utf-8 -*-

import base64
from odoo import http
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.exceptions import AccessError, MissingError
from odoo.http import request
from odoo.tools.misc import get_lang


class TaskCustomerPortal(CustomerPortal):
    @http.route("/tasks/approve", type="http", auth="user", website=True)
    def get_approve_tasks(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect('/my')

        project = task.project_id
        return self.portal_my_tasks(filterby=str(project.id),
                                    search=project.waiting_approval_stage_id and project.waiting_approval_stage_id.name or None,
                                    search_in='stage')

    @http.route("/task/approve", type="http", auth="user", website=True)
    def approve_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])

        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect('/my')

        project = task.project_id
        message = ""
        if project:
            if not project.waiting_approval_stage_id or not project.approved_stage_id:
                message = project.missing_settings_message
            elif project.approved_stage_id == task.stage_id or project.rejected_stage_id == task.stage_id:
                message = project.again_approve_reject_message
            elif project.waiting_approval_stage_id != task.stage_id:
                message = project.no_available_approve_reject_message
            else:
                if task.check_credit_limit_client():
                    if not project.credit_limit_stage_id:
                        message = project.missing_settings_message
                    else:
                        task.sudo().write({"stage_id": project.credit_limit_stage_id.id})
                        message = project.credit_limit_message
                else:
                    task.action_other_operations_after_approved()

                    if task.current_checklist_line_ids and task.current_checklist_line_ids[
                        0].stage_id == project.approved_stage_id:
                        for current_checklist_line in task.current_checklist_line_ids.filtered(
                                lambda l: not l.is_checked):
                            current_checklist_line.action_checked()
                    else:
                        task.sudo().write({"stage_id": project.approved_stage_id.id})

                    return request.redirect("/my/tasks")

        lang = task.partner_id.lang or get_lang(request.env).code
        return request.env["ir.ui.view"].with_context(lang=lang)._render_template(
            "project_checklist.customer_approve_reject_task", {
                "web_base_url": task.get_base_url() + "/my/tasks",
                "message": message,
            })

    @http.route("/task/reject", type="http", auth="user", methods=["GET", "POST"], website=True)
    def reject_task(self, token, **post):
        task = request.env["project.task"].sudo().search([("access_token", "=", token)])
        print("aaaaaaaaaatt", task)
        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect('/my')

        lang = task.partner_id.lang or get_lang(request.env).code
        if request.httprequest.method == "GET":
            return request.env["ir.ui.view"].with_context(lang=lang)._render_template(
                "project_checklist.customer_reject_task_form")

        project = task.project_id
        message = ""
        if project:
            if not project.waiting_approval_stage_id or not project.rejected_stage_id:
                message = project.missing_settings_message
            elif project.approved_stage_id == task.stage_id or project.rejected_stage_id == task.stage_id:
                message = project.again_approve_reject_message
            elif project.waiting_approval_stage_id != task.stage_id:
                message = project.no_available_approve_reject_message
            else:
                vals = {"stage_id": project.rejected_stage_id.id}
                current_checklist_line = task.current_checklist_line_ids[0]
                next_checklists = current_checklist_line.next_checklist_ids
                if len(next_checklists) > 1:
                    next_checklist = next_checklists[1]
                    vals.update({"current_checklist_id": next_checklist.id})

                task.sudo().write(vals)
                message = project.reject_message

                separation_document = task.separation_document_ids.filtered(lambda ud: ud.state == "draft")
                if separation_document:
                    vals = {
                        "state": "reject",
                        "reject_reason": request.params.get("reject_reason", "")
                    }
                    reject_reason_file = request.httprequest.files.getlist("reject_reason_file")
                    reject_reason_file = reject_reason_file and reject_reason_file[0] or False

                    if reject_reason_file:
                        vals.update({
                            "reject_reason_file": base64.b64encode(reject_reason_file.read()),
                            "reject_reason_file_name": reject_reason_file.filename
                        })

                    separation_document.sudo().write(vals)

                old_reject_checklist_lines = request.env["project.task.checklist.line"].sudo().search(
                    [("task_id", "=", task.id), ("checklist_id", "=", next_checklist.id), ("is_checked", "=", True)])
                if old_reject_checklist_lines:
                    old_reject_checklist_lines.write({"is_checked": False})

        return request.env["ir.ui.view"].with_context(lang=lang)._render_template(
            "project_checklist.customer_approve_reject_task", {
                "web_base_url": task.get_base_url() + "/my/tasks",
                "message": message,
            })
