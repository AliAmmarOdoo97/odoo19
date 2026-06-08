# -*- coding: utf-8 -*-

from odoo import fields, models


class RejectReasonTaskWizard(models.TransientModel):
    _name = "reject.reason.task"
    _description = "Reject Reason Task"

    reject_reason = fields.Html(string="Reject Reason", required=True)

    def action_reject(self):
        task = self.env["project.task"].browse(self._context.get("active_id", False))

        if not task.show_approve_reject_buttons:
            return

        project = task.project_id
        if not project.waiting_approval_stage_id or not project.rejected_stage_id:
            raise ValidationError(project.missing_settings_message or "")

        current_checklist_line = task.current_checklist_line_ids[0]
        next_checklists = current_checklist_line.next_checklist_ids

        vals = {"stage_id": project.rejected_stage_id.id}
        if len(next_checklists) > 1:
            next_checklist = next_checklists[1]
            vals.update({"current_checklist_id": next_checklist.id})

            old_reject_checklist_lines = self.env["project.task.checklist.line"].sudo().search(
                [("task_id", "=", task.id), ("checklist_id", "=", next_checklist.id), ("is_checked", "=", True)])
            if old_reject_checklist_lines:
                old_reject_checklist_lines.write({"is_checked": False})

        task.sudo().write(vals)

        separation_document = task.separation_document_ids.filtered(lambda ud: ud.state == "draft")
        if separation_document:
            separation_document.sudo().write({"state": "reject", "reject_reason": self.reject_reason})

        return True
