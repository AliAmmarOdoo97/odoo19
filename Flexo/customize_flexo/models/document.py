# -*- coding: utf-8 -*-
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _


class DocumentTags(models.Model):
    _inherit = "documents.tag"

    task_tag_type = fields.Selection(selection_add=[("cromalin", "Cromalin")])


class Document(models.Model):
    _inherit = "documents.document"

    send_notification_first_time = fields.Boolean(string="Send Notification First Time", readonly=True,
                                                  help="Already done send notification first time download this document")
    task_file_type = fields.Selection(selection_add=[("cromalin", "Cromalin")])

    def rename_document_task(self, task):
        result = super().rename_document_task(task)

        if task.job_code and self.task_file_type == "cromalin":
            documents_count = len(task.document_ids.filtered(lambda d: d.task_file_type == "cromalin"))
            document_name = _("Cromalin %s (%s)" % (task.job_code, documents_count))

            self.write({"name": document_name})

        return result

    @api.model
    def create(self, vals):
        res = super(Document, self).create(vals)

        if res.task_file_type == "cromalin":
            task = self.sudo().env[res.res_model].browse(res.res_id)
            if task.exists():
                res.rename_document_task(task)

        return res

    def cron_remove_package_document_tasks(self, months=3):
        documents = self.search([("task_file_type", "=", "package"), (
            "create_date", "<",
            fields.Date.to_string(fields.Date.today() - relativedelta(months=months)) + " 00:00:00")])
        if documents:
            documents.unlink()
