# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.addons.documents.controllers.documents import ShareRoute
from odoo.http import request


class FlexoShareRoute(ShareRoute):

    def _folder_notifications_enabled(self, folder):
        if not folder:
            return False
        parent_folder = folder.folder_id
        return folder.notification_first_time or (
            parent_folder and parent_folder.notification_first_time
        )

    def send_notification_first_time_document(self, documents):
        current_user = request.env.user
        documents = documents if hasattr(documents, "__iter__") else documents

        for document in documents.sudo():
            document_folder = document.folder_id
            if document.send_notification_first_time or not self._folder_notifications_enabled(document_folder):
                continue

            document.message_post(
                body=_("Download document by %s") % current_user.display_name,
                subject=_("Download Document"),
                subtype_xmlid="mail.mt_note",
            )
            document.write({"send_notification_first_time": True})

            if document.res_model == "project.task":
                task = request.env["project.task"].sudo().browse(document.res_id)
                if task.exists():
                    task.message_post(
                        body=_("Download document %s by %s") % (
                            document.display_name, current_user.display_name),
                        subject=_("Download Document"),
                        subtype_xmlid="mail.mt_note",
                    )
                    if document.task_file_type == "package":
                        task.write({"state": "1_done", "package_download_pending": False})
        return True

    @http.route()
    def documents_content(self, access_token, download=True):
        result = super().documents_content(access_token, download=download)
        document_sudo = self._from_access_token(access_token)
        if document_sudo:
            if document_sudo.type == "folder":
                self.send_notification_first_time_document(
                    self._get_folder_children(document_sudo)
                )
            elif document_sudo.type == "binary" and document_sudo.attachment_id:
                self.send_notification_first_time_document(document_sudo)
        return result
