# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Task(models.Model):
    _inherit = "project.task"

    current_checklist_id = fields.Many2one("project.checklist", string="Current CheckList", readonly=True, copy=False)
    available_check_all = fields.Boolean(related="current_checklist_id.available_check_all", readonly=True,
                                         string="Available to Check All", store=True)
    current_checklist_line_ids = fields.Many2many("project.task.checklist.line", string="Current Checklist Lines",
                                                  compute="_compute_current_checklist_line_ids")
    is_hold = fields.Boolean(string="Is Hold", readonly=True, copy=False, tracking=True)
    package_download_pending = fields.Boolean(
        string="Package Download Pending", readonly=True, copy=False,
        help="Set when a package document is uploaded and cleared when the customer downloads it.",
    )
    document_ids = fields.Many2many(
        "documents.document",
        string="Documents",
        compute="_compute_document_ids",
    )
    separation_document_ids = fields.One2many("project.task.separation.document", "task_id",
                                              string="Separation Documents", readonly=True)
    show_approve_reject_buttons = fields.Boolean(compute="_compute_show_approve_reject_buttons",
                                                 string="Show Approve/Reject Buttons")
    project_use_documents = fields.Boolean(
        compute="_compute_project_use_documents",
        string="Project Uses Documents",
    )

    @api.depends("project_id", "project_id.documents_folder_id")
    def _compute_project_use_documents(self):
        for task in self:
            task.project_use_documents = bool(task.project_id.documents_folder_id)

    def _compute_current_checklist_line_ids(self):
        task_checklist_line_obj = self.env["project.task.checklist.line"]
        for task in self:
            current_checklist_lines = False
            if task.current_checklist_id:
                current_checklist_lines = task_checklist_line_obj.search(
                    [("task_id", "=", task.id), ("checklist_id", "=", task.current_checklist_id.id)])

            task.current_checklist_line_ids = current_checklist_lines

    def _compute_show_approve_reject_buttons(self):
        for task in self:
            task.show_approve_reject_buttons = task.stage_id == task.project_id.waiting_approval_stage_id

    @api.depends("project_id")
    def _compute_document_ids(self):
        documents_by_task = {task_id: [] for task_id in self.ids}
        if self.ids:
            for document in self.env["documents.document"].search([
                ("res_model", "=", "project.task"),
                ("res_id", "in", self.ids),
            ]):
                documents_by_task[document.res_id].append(document.id)
        Document = self.env["documents.document"]
        for task in self:
            task.document_ids = Document.browse(documents_by_task.get(task.id, []))

    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        arch, view = super(Task, self)._get_view(view_id, view_type, **options)

        current_user = self.env.user
        if view_type == "kanban" and current_user.has_group("project_checklist.group_allow_drag_drop_kanban_tasks"):
            for node in arch.xpath("//field[@name='personal_stage_type_ids']"):
                node.set("readonly", "0")

        if view_type == "form" and current_user.has_group("project_checklist.group_allow_change_status_form_tasks"):
            for node in arch.xpath("//field[@name='stage_id']"):
                node.set("options", "{'clickable': '1', 'fold_field': 'fold'}")

            for node in arch.xpath("//field[@name='personal_stage_type_id']"):
                node.set("options", "{'clickable': '1', 'fold_field': 'fold'}")

        return arch, view

    @api.model
    def create(self, vals):
        res = super(Task, self).create(vals)

        res.action_generate_checklist()
        return res

    def _prepare_checklist_line(self, option, stage, checklist, next_checklists=False):
        vals = {
            "task_id": self.id,
            "checklist_id": checklist.id,
            "next_checklist_ids": [(6, 0, next_checklists and next_checklists.ids or [])],
            "option_id": option.id,
            "stage_id": stage.id,
            "sequence": option.sequence
        }
        return vals

    def action_generate_checklist(self):
        if not self.project_id:
            return

        task_checklist_line_obj = self.env["project.task.checklist.line"]
        # remove old checklist lines
        task_checklist_line_obj.search([("task_id", "=", self.id)]).unlink()

        project_checklist_lines = self.project_id.checklist_line_ids
        current_checklist_id = False
        if project_checklist_lines:
            project_checklist_line = project_checklist_lines.filtered(lambda l: l.first_checkist)
            current_checklist_id = project_checklist_line.current_checklist_id.id

            while project_checklist_line:
                next_project_checklist_line = project_checklist_lines.filtered(
                    lambda l: l.previous_checklist_id == project_checklist_line.current_checklist_id)

                if not next_project_checklist_line and not project_checklist_line.last_checkist:
                    next_project_checklist_line = project_checklist_lines.filtered(lambda l: l.last_checkist)

                for option in project_checklist_line.current_checklist_id.option_ids:
                    task_checklist_line_obj.create(
                        self._prepare_checklist_line(option, project_checklist_line.task_stage_id,
                                                     project_checklist_line.current_checklist_id,
                                                     next_project_checklist_line and next_project_checklist_line.mapped(
                                                         "current_checklist_id") or False))

                if len(next_project_checklist_line) > 1:
                    for other_next_project_checklist_line in next_project_checklist_line[1:]:
                        for option in other_next_project_checklist_line.current_checklist_id.option_ids:
                            task_checklist_line_obj.create(
                                self._prepare_checklist_line(option, other_next_project_checklist_line.task_stage_id,
                                                             other_next_project_checklist_line.current_checklist_id,
                                                             other_next_project_checklist_line.previous_checklist_id or False))

                    next_project_checklist_line = next_project_checklist_line[0]

                project_checklist_line = next_project_checklist_line

        return self.write({"current_checklist_id": current_checklist_id})

    def action_next_checklist(self):
        if not self.current_checklist_line_ids.filtered(lambda l: not l.is_checked):
            current_checklist_line = self.current_checklist_line_ids[0]

            vals = {"stage_id": current_checklist_line.stage_id.id}

            next_checklists = current_checklist_line.next_checklist_ids
            if next_checklists:
                next_checklist = next_checklists[0]
                vals.update({"current_checklist_id": next_checklist.id})

            self.write(vals)
        return True

    def action_upload_main_image(self):
        return {
            'type': 'ir.actions.act_window',
            "name": _("Upload Main Image"),
            "view_mode": 'form',
            "res_model": "documents.document",
            "context": {
                "default_task_file_type": "main",
                "default_res_model": "project.task",
                "default_res_id": self.id,
                "default_partner_id": self.partner_id.id,
                "default_folder_id": self.project_id.documents_folder_id.id,
                "default_tag_ids": [(6, 0, self.env["documents.tag"].search([("task_tag_type", "=", "main")]).ids)]
            },
            "view_id": self.env.ref("project_checklist.view_project_checklist_document_upload_main_form").id,
            "target": "new"
        }

    def action_upload_separation_document(self):
        return {
            'type': 'ir.actions.act_window',
            "name": _("Upload Separation"),
            "view_mode": 'form',
            "res_model": "documents.document",
            "context": {
                "default_task_file_type": "separation",
                "default_res_model": "project.task",
                "default_res_id": self.id,
                "default_partner_id": self.partner_id.id,
                "default_folder_id": self.project_id.documents_folder_id.id,
                "default_tag_ids": [
                    (6, 0, self.env["documents.tag"].search([("task_tag_type", "=", "separation")]).ids)]
            },
            "view_id": self.env.ref("project_checklist.view_project_checklist_document_upload_separation_form").id,
            "target": "new"
        }

    def action_upload_package_document(self):
        return {
            'type': 'ir.actions.act_window',
            "name": _("Upload Package"),
            "view_mode": 'form',
            "res_model": "documents.document",
            "context": {
                "default_task_file_type": "package",
                "default_res_model": "project.task",
                "default_res_id": self.id,
                "default_partner_id": self.partner_id.id,
                "default_folder_id": self.project_id.documents_folder_id.id,
                "default_tag_ids": [(6, 0, self.env["documents.tag"].search([("task_tag_type", "=", "package")]).ids)]
            },
            "view_id": self.env.ref("project_checklist.view_project_checklist_document_upload_package_form").id,
            "target": "new"
        }

    def check_credit_limit_client(self):
        sale_line = self.sale_line_id
        partner = sale_line.order_partner_id

        if sale_line and partner.use_partner_credit_limit:
            updated_credit = partner.credit + sale_line.order_id.amount_total
            if updated_credit > partner.credit_limit:
                return True

        return False

    def show_approve_reject_portal_buttons(self):
        if self.project_id.waiting_approval_stage_id != self.stage_id or self.check_credit_limit_client():
            return False

        return True

    def action_other_operations_after_approved(self):
        separation_document = self.separation_document_ids.filtered(lambda ud: ud.state == "draft")
        if separation_document:
            separation_document.sudo().write({"state": "approve"})

        return True

    def action_check_all(self):
        for current_checklist_line in self.current_checklist_line_ids.filtered(lambda l: not l.is_checked):
            current_checklist_line.action_checked()

    def action_approve(self):
        if not self.show_approve_reject_buttons:
            return

        project = self.project_id
        if not project.waiting_approval_stage_id or not project.approved_stage_id:
            raise ValidationError(project.missing_settings_message or "")

        if self.check_credit_limit_client():
            if project.credit_limit_stage_id:
                self.sudo().write({"stage_id": project.credit_limit_stage_id.id})

            return {"warning": {
                "title": _("Credit Limit"),
                "message": project.credit_limit_message
            }}
        else:
            self.action_other_operations_after_approved()

            if self.current_checklist_line_ids and self.current_checklist_line_ids[
                0].stage_id == project.approved_stage_id:
                for current_checklist_line in self.current_checklist_line_ids.filtered(lambda l: not l.is_checked):
                    current_checklist_line.action_checked()
            else:
                self.sudo().write({"stage_id": project.approved_stage_id.id})

        return True

    def action_reject(self):
        if not self.show_approve_reject_buttons:
            return

        action = self.sudo().env.ref("project_checklist.action_reject_reason_task_wizard")
        result = action.read()[0]

        return result


class ProjectTaskSeparationDocument(models.Model):
    _name = "project.task.separation.document"
    _description = "Project Task Separation Document"
    _rec_name = "document_id"

    task_id = fields.Many2one("project.task", string="Task", ondelete="cascade", copy=False, required=True)
    document_id = fields.Many2one("documents.document", string="Document", ondelete="cascade", copy=False,
                                  required=True)
    state = fields.Selection([
        ("draft", "Draft"),
        ("approve", "Approve"),
        ("reject", "Reject")], string="Status", default="draft", index=True, required=True)
    reject_reason = fields.Html(string="Reject Reason")
    reject_reason_file = fields.Binary(string="Reject Reason File")
    reject_reason_file_name = fields.Char(string="Reject Reason File Name")


class ProjectTaskChecklistLine(models.Model):
    _name = "project.task.checklist.line"
    _description = "Project Task CheckList Line"
    _order = "sequence asc, id asc"

    task_id = fields.Many2one("project.task", string="Task", ondelete="cascade", copy=False, required=True)
    sequence = fields.Integer(string="Sequence", required=True)
    checklist_id = fields.Many2one("project.checklist", string="CheckList", readonly=True, required=True)
    next_checklist_ids = fields.Many2many("project.checklist", string="Next CheckLists", readonly=True)
    stage_id = fields.Many2one("project.task.type", string="Stage", readonly=True, required=True)
    option_id = fields.Many2one("project.checklist.option", string="Option", readonly=True, required=True)
    available_checked = fields.Boolean(related="option_id.available_checked", string="Available to Checked",
                                       readonly=True, store=True)
    is_checked = fields.Boolean(string="Checked", readonly=True)

    def action_checked(self):
        if self.is_checked:
            return

        upload_file_type = self.option_id.upload_file_type
        if upload_file_type == "main" and not self.task_id.document_ids.filtered(lambda d: d.task_file_type == "main"):
            raise ValidationError(_("Please make sure you upload main image"))
        elif upload_file_type == "separation" and not self.task_id.separation_document_ids.filtered(
                lambda ud: ud.state == "draft"):
            raise ValidationError(_("Please make sure you upload separation document"))
        elif upload_file_type == "package" and not self.task_id.document_ids.filtered(
                lambda d: d.task_file_type == "package"):
            raise ValidationError(_("Please make sure you upload package document"))

        self.write({"is_checked": True})

        self.task_id.action_next_checklist()
