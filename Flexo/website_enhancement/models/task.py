# -*- coding: utf-8 -*-

from odoo import api, models


class ProjectTask(models.Model):
    _name = "project.task"
    _inherit = ["project.task", "website.searchable.mixin", "website.published.mixin"]

    def _compute_website_url(self):
        super()._compute_website_url()
        for task in self:
            task.website_url = task.get_portal_url()

    def _default_is_published(self):
        return True

    @api.model
    def _search_get_detail(self, website, order, options):
        domain = [("project_id", "!=", False)]
        mapping = {
            "name": {"name": "name", "type": "text", "match": True},
            "website_url": {"name": "website_url", "type": "text", "truncate": False},
        }
        return {
            "model": "project.task",
            "base_domain": [domain],
            "search_fields": ["name"],
            "fetch_fields": ["id", "name", "website_url"],
            "mapping": mapping,
            "icon": "fa fa-pencil-square-o",
            "order": order,
        }
