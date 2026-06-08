# -*- coding: utf-8 -*-

from odoo import models


class MailMessage(models.Model):
    _inherit = "mail.message"

    def _portal_message_format(self, properties_names, options=None):
        vals_list = super()._portal_message_format(properties_names, options=options)
        if not self.env.user.share:
            return vals_list

        res_users = self.env["res.users"].sudo()
        for message, vals in zip(self, vals_list):
            if "author_id" in properties_names:
                author = vals.get("author_id")
                if not author or not isinstance(author, dict):
                    continue
                partner = message.author_id
                user = res_users.search([("partner_id", "=", partner.id)], limit=1)
                if user and partner.company_id:
                    company_partner = partner.company_id.partner_id
                    vals["author_id"] = {
                        "id": company_partner.id,
                        "name": partner.company_id.name,
                    }
            if "author_avatar_url" in properties_names and message.author_id:
                author_user = res_users.search(
                    [("partner_id", "=", message.author_id.id)], limit=1
                )
                if author_user and message.author_id.company_id:
                    company_partner = message.author_id.company_id.partner_id
                    vals["author_avatar_url"] = (
                        f"/web/image/res.partner/{company_partner.id}/avatar_128"
                    )
        return vals_list
