# -*- coding: utf-8 -*-

from odoo import http
from odoo.addons.account.controllers.portal import PortalAccount as AccountPortal
from odoo.exceptions import AccessError, MissingError
from odoo.http import request


class CustomizeFlexoAccountPortal(AccountPortal):

    def _redirect_if_no_invoice_access(self):
        user = request.env.user
        if user.has_group("base.group_portal") and (
            not user.invoices_access or user.show_tasks_as_vendor
        ):
            return request.redirect("/my")
        return None

    @http.route()
    def portal_my_invoices(self, page=1, date_begin=None, date_end=None, sortby=None, filterby=None, **kw):
        redirect = self._redirect_if_no_invoice_access()
        if redirect:
            return redirect
        return super().portal_my_invoices(page, date_begin, date_end, sortby, filterby, **kw)

    @http.route(["/my/invoices/<int:invoice_id>"], type="http", auth="public", website=True)
    def portal_my_invoice_detail(
        self, invoice_id, access_token=None, report_type=None, download=False, **kw
    ):
        redirect = self._redirect_if_no_invoice_access()
        if redirect:
            return redirect

        try:
            invoice_sudo = self._document_check_access("account.move", invoice_id, access_token)
        except (AccessError, MissingError):
            return request.redirect("/my")

        if report_type in ("html", "pdf", "text"):
            return self._show_report(
                model=invoice_sudo,
                report_type=report_type,
                report_ref="customize_flexo.action_report_job_invoice",
                download=download,
            )

        values = self._invoice_get_page_view_values(invoice_sudo, access_token, **kw)
        return request.render("account.portal_invoice_page", values)
