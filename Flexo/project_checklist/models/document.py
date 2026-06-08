# -*- coding: utf-8 -*-

from odoo import models, api, fields, _


class DocumentTags(models.Model):
    _inherit = "documents.tag"

    task_tag_type = fields.Selection([
        ("main", "Main"),
        ("separation", "Separation"),
        ("package", 'Package')], string="Task Tag Type")


class Document(models.Model):
    _inherit = "documents.document"

    task_file_type = fields.Selection([
        ("main", "Main"),
        ("separation", "Separation"),
        ("package", 'Package')], string="Task File Type", readonly=True, copy=False)

    def _prepare_task_separation_document(self):
        vals = {
            "task_id": self.res_id,
            "document_id": self.id
        }
        return vals

    def rename_document_task(self, task):
        document_name = False
        if task.job_code:
            if self.task_file_type == "main":
                documents_count = len(task.document_ids.filtered(lambda d: d.task_file_type == "main"))
                document_name = _("Main Image %s (%s)" % (task.job_code, documents_count))
            elif self.task_file_type == "separation":
                documents_count = len(task.document_ids.filtered(lambda d: d.task_file_type == "separation"))
                document_name = _("Separation %s (%s)" % (task.job_code, documents_count))
            elif self.task_file_type == "package":
                documents_count = len(task.document_ids.filtered(lambda d: d.task_file_type == "package"))
                document_name = _("Package %s (%s)" % (task.job_code, documents_count))

        if document_name:
            self.write({"name": document_name})
        return True

    @api.model
    def create(self, vals):
        res = super(Document, self).create(vals)

        if res.task_file_type == "main":
            task = self.sudo().env[res.res_model].browse(res.res_id)
            if task.exists():
                # checked option upload file
                for current_checklist_line in task.current_checklist_line_ids.filtered(
                        lambda l: not l.is_checked and l.option_id.upload_file_type == "main"):
                    current_checklist_line.action_checked()

                res.rename_document_task(task)
        elif res.task_file_type == "separation":
            task = self.sudo().env[res.res_model].browse(res.res_id)
            if task.exists():
                separation_document = task.separation_document_ids.filtered(lambda ud: ud.state in ["draft", "approve"])
                if separation_document:
                    separation_document.write({"document_id": res.id})
                else:
                    self.env["project.task.separation.document"].create(res._prepare_task_separation_document())

                # checked option upload file
                for current_checklist_line in task.current_checklist_line_ids.filtered(
                        lambda l: not l.is_checked and l.option_id.upload_file_type == "separation"):
                    current_checklist_line.action_checked()

                res.rename_document_task(task)
        elif res.task_file_type == "package":
            task = self.sudo().env[res.res_model].browse(res.res_id)
            if task.exists():
                # checked option upload file
                for current_checklist_line in task.current_checklist_line_ids.filtered(
                        lambda l: not l.is_checked and l.option_id.upload_file_type == "package"):
                    current_checklist_line.action_checked()

                task.write({"state": "04_waiting_normal", "package_download_pending": True})
                res.rename_document_task(task)
        if res.res_model == "project.task" and res.res_id:
            self.env["project.task"].browse(res.res_id).invalidate_recordset(["document_ids"])
        return res
