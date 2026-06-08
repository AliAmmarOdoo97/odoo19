# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Project(models.Model):
    _inherit = "project.project"

    checklist_line_ids = fields.One2many("project.checklist.line", "project_id", string="Checklist Lines", copy=False)
    hold_after_days = fields.Integer(string="Hold After Days", tracking=True)
    hold_current_stage_id = fields.Many2one("project.task.type", string="Hold Current Stage", tracking=True)

    waiting_approval_stage_id = fields.Many2one("project.task.type", string="Waiting Approval Stage", tracking=True)
    rejected_stage_id = fields.Many2one("project.task.type", string="Rejected Stage", tracking=True)
    approved_stage_id = fields.Many2one("project.task.type", string="Approved Stage", tracking=True)
    credit_limit_stage_id = fields.Many2one("project.task.type", string="Credit Limit Stage", tracking=True)

    approve_message = fields.Html(string="Approved Message")
    reject_message = fields.Html(string="Rejected Message")
    again_approve_reject_message = fields.Html(string="Again Approve / Reject")
    no_available_approve_reject_message = fields.Html(string="No available Approve / Reject")
    credit_limit_message = fields.Html(string="Credit Limit Message")
    missing_settings_message = fields.Html(string="Missing Settings Message")

    @api.constrains("checklist_line_ids")
    def _check_checklist(self):
        for project in self.filtered(lambda p: p.checklist_line_ids):
            if not project.checklist_line_ids.filtered(lambda cl: cl.first_checkist):
                raise ValidationError(_("You must add first checklist for project %s" % project.display_name))

            if not project.checklist_line_ids.filtered(lambda cl: cl.last_checkist):
                raise ValidationError(_("You must add last checklist for project %s" % project.display_name))

    def cron_hold_tasks(self):
        current_date = fields.Date.context_today(self)
        for project in self.search([("hold_current_stage_id", "!=", False), ("hold_after_days", ">", 0)]):
            for task in project.tasks.filtered(
                    lambda t: t.stage_id == project.hold_current_stage_id and not t.is_hold):
                if project.hold_after_days < (current_date - task.date_last_stage_update.date()).days:
                    task.write({"is_hold": True})


class ProjectChecklistLine(models.Model):
    _name = "project.checklist.line"
    _description = "Project CheckList Line"
    _order = "current_checklist_id asc, id asc"

    project_id = fields.Many2one("project.project", string="Project", ondelete="cascade", copy=False, required=True)
    name = fields.Char(string="Description", required=True, translate=True)
    current_checklist_id = fields.Many2one("project.checklist", string="Current CheckList", required=True)
    previous_checklist_id = fields.Many2one("project.checklist", string="Previous CheckList")
    task_stage_id = fields.Many2one("project.task.type", string="Task Stage", required=True)
    first_checkist = fields.Boolean(string="First Checklist", required=True)
    last_checkist = fields.Boolean(string="Last Checklist", required=True)

    @api.constrains("current_checklist_id", "previous_checklist_id", "task_stage_id")
    def _check_checklist(self):
        for checklist_line in self:
            if checklist_line.previous_checklist_id:
                if checklist_line.current_checklist_id == checklist_line.previous_checklist_id:
                    raise ValidationError(
                        _("You Must select previous checklist is not same current checklist %s" % checklist_line.name))

                # check there checklist line for previous checklist or exists
                if self.search_count([("project_id", "=", checklist_line.project_id.id),
                                      ("current_checklist_id", "=", checklist_line.previous_checklist_id.id)]) == 0:
                    raise ValidationError(
                        _("No found current checklist to %s" % checklist_line.previous_checklist_id.display_name))

                if self.search_count(
                        [("id", "!=", checklist_line.id), ("project_id", "=", checklist_line.project_id.id),
                         ("previous_checklist_id", "=", checklist_line.previous_checklist_id.id),
                         ("task_stage_id", "=", checklist_line.task_stage_id.id)]) != 0:
                    raise ValidationError(
                        _("You Can't duplicate previous checklist to %s" % checklist_line.previous_checklist_id.display_name))

            # check there current checklist exists
            if self.search_count(
                    [("id", "!=", checklist_line.id), ("project_id", "=", checklist_line.project_id.id),
                     ("current_checklist_id", "=", checklist_line.current_checklist_id.id)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate current checklist to %s" % checklist_line.current_checklist_id.display_name))

    @api.constrains("first_checkist")
    def _check_first_checkist(self):
        for checklist_line in self.filtered(lambda cl: cl.first_checkist):
            if self.search_count([("id", "!=", checklist_line.id), ("project_id", "=", checklist_line.project_id.id),
                                  ("first_checkist", "=", True)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate first checklist for project %s" % checklist_line.project_id.display_name))

    @api.constrains("last_checkist")
    def _check_last_checkist(self):
        for checklist_line in self.filtered(lambda cl: cl.last_checkist):
            if self.search_count([("id", "!=", checklist_line.id), ("project_id", "=", checklist_line.project_id.id),
                                  ("last_checkist", "=", True)]) != 0:
                raise ValidationError(
                    _("You Can't duplicate last checklist for project %s" % checklist_line.project_id.display_name))

    @api.onchange("first_checkist")
    def onchange_first_checkist(self):
        if self.first_checkist:
            if self.last_checkist:
                self.last_checkist = False

            if self.previous_checklist_id:
                self.previous_checklist_id = False

    @api.onchange("last_checkist")
    def onchange_last_checkist(self):
        if self.last_checkist:
            if self.first_checkist:
                self.first_checkist = False

            if self.previous_checklist_id:
                self.previous_checklist_id = False
