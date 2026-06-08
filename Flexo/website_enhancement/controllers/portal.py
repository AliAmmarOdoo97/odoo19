# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.addons.base.models.ir_qweb import keep_query
from odoo.addons.customize_flexo.controllers.portal import PortalAccount
from odoo.addons.portal.controllers.portal import pager as portal_pager
from odoo.exceptions import AccessError, MissingError
from odoo.fields import Domain
from odoo.http import request


class WebsiteEnhancementPortal(PortalAccount):

    def _apply_portal_task_stage_domain(self, domain, stage):
        if stage is None:
            first_stage = request.env["project.task.stage"].search([], limit=1)
            if first_stage:
                stage = first_stage.key
        if stage:
            stage_cfg = request.env["project.task.stage"].sudo().search(
                [("key", "=", stage)], limit=1
            )
            if stage_cfg and stage_cfg.stage_ids:
                domain = Domain.AND(
                    [domain or [], [("stage_id", "in", stage_cfg.stage_ids.ids)]]
                )
        return domain, stage

    def _prepare_tasks_values(
        self,
        page,
        date_begin,
        date_end,
        sortby,
        search,
        search_in,
        groupby,
        url="/my/tasks",
        domain=None,
        su=False,
        project=False,
        stage=None,
    ):
        domain, stage = self._apply_portal_task_stage_domain(domain, stage)
        values = super()._prepare_tasks_values(
            page,
            date_begin,
            date_end,
            sortby,
            search,
            search_in,
            groupby,
            url=url,
            domain=domain,
            su=su,
        )
        values["stage"] = stage
        return values

    @http.route(["/my/tasks", "/my/tasks/page/<int:page>"], type="http", auth="user", website=True)
    def portal_my_tasks(
        self,
        page=1,
        date_begin=None,
        date_end=None,
        sortby=None,
        filterby=None,
        search=None,
        search_in="name",
        groupby=None,
        stage=None,
        **kw,
    ):
        searchbar_filters = self._get_my_tasks_searchbar_filters([("is_template", "=", False)])
        filterby = filterby or "all"
        domain = searchbar_filters.get(filterby, searchbar_filters.get("all"))["domain"]

        values = self._prepare_tasks_values(
            page,
            date_begin,
            date_end,
            sortby,
            search,
            search_in,
            groupby,
            domain=domain,
            stage=stage,
        )

        pager_vals = values["pager"]
        pager_vals["url_args"].update(filterby=filterby, stage=values.get("stage"))
        pager = portal_pager(**pager_vals)

        grouped_tasks = values["grouped_tasks"](pager["offset"])
        values.update(
            {
                "grouped_tasks": grouped_tasks,
                "show_project": True,
                "pager": pager,
                "searchbar_filters": searchbar_filters,
                "filterby": filterby,
                "stage": values.get("stage"),
            }
        )
        return request.render("project.portal_my_tasks", values)

    @http.route("/my/tasks/print_main", type="http", auth="user")
    def print_main_tasks(self, **kw):
        task_ids = request.session.get("my_tasks_history", [])
        if not task_ids:
            return request.redirect("/my/tasks/?%s" % keep_query("*"))

        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "image_in_pdf_report.action_print_pdf_with_image",
            res_ids=task_ids,
        )
        return request.make_response(
            pdf,
            headers=[
                ("Content-Type", "application/pdf"),
                ("Content-Length", len(pdf)),
            ],
        )

    @http.route("/my/task/print_main", type="http", auth="user", website=True)
    def print_main_task(self, token, **kwargs):
        task = request.env["project.task"].sudo().search(
            [("access_token", "=", token)], limit=1
        )
        if not task:
            return request.not_found()

        try:
            self._document_check_access("project.task", task.id)
        except (AccessError, MissingError):
            return request.redirect("/my")

        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "image_in_pdf_report.action_print_pdf_with_image",
            res_ids=task.ids,
        )
        return request.make_response(
            pdf,
            headers=[
                ("Content-Type", "application/pdf"),
                ("Content-Length", len(pdf)),
            ],
        )

    def _task_get_page_view_values(self, task, access_token, **kwargs):
        values = super()._task_get_page_view_values(task, access_token, **kwargs)
        values["task_link_section"].append(
            {
                "access_url": f"/my/task/print_main?token={task.access_token}",
                "title": _("Print"),
            }
        )
        return values
