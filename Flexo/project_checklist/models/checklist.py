# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ProjectChecklistCategory(models.Model):
    _name = "project.checklist.category"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Project Checklist Category"
    _parent_store = True
    _rec_name = "complete_name"
    _order = "complete_name"

    name = fields.Char(string="Name", required=True, translate=True, index=True, tracking=True)
    complete_name = fields.Char("Complete Name", compute="_compute_complete_name", recursive=True, store=True)
    parent_id = fields.Many2one("project.checklist.category", "Parent", index=True, ondelete="cascade", tracking=True)
    parent_path = fields.Char(index=True, unaccent=False)

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for checklist_category in self:
            if checklist_category.parent_id:
                checklist_category.complete_name = "%s / %s" % (
                    checklist_category.parent_id.complete_name, checklist_category.name)
            else:
                checklist_category.complete_name = checklist_category.name


class ProjectChecklistOption(models.Model):
    _name = "project.checklist.option"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Project Checklist Option"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Name", required=True, translate=True, index=True, tracking=True)
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    code = fields.Char(string="Code", tracking=True)
    category_id = fields.Many2one("project.checklist.category", string="Category", required=True, tracking=True)
    description = fields.Html(string="Description")
    upload_file_type = fields.Selection([
        ("main", "Main"),
        ("separation", "Separation"),
        ("package", 'Package')], string="Upload File Type", tracking=True)
    available_checked = fields.Boolean(string="Available to Checked", default=True)


class ProjectChecklist(models.Model):
    _name = "project.checklist"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Project Checklist"
    _order = "sequence asc, id asc"

    name = fields.Char(string="Name", required=True, translate=True, index=True, tracking=True)
    option_ids = fields.Many2many("project.checklist.option", string="Options", required=True)
    description = fields.Html(string="Description")
    sequence = fields.Integer(string="Sequence", required=True, default=10)
    available_check_all = fields.Boolean(string="Available to Check All", default=True)
