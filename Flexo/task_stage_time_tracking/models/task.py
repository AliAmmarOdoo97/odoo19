# -*- coding: utf-8 -*-

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models


class Task(models.Model):
    _inherit = "project.task"

    stage_time_tracking_ids = fields.One2many(
        "project.task.type.time.tracking",
        "task_id",
        string="Stage Time Tracking",
        copy=False,
        readonly=True,
    )

    def _prepare_stage_time_tracking(self, from_stage, start_date):
        return {
            "task_id": self.id,
            "from_stage_id": from_stage.id,
            "to_stage_id": self.stage_id.id,
            "start_date": start_date,
            "end_date": self.date_last_stage_update,
        }

    def action_stage_time_tracking(self, from_stage, start_date):
        self.env["project.task.type.time.tracking"].create(
            self._prepare_stage_time_tracking(from_stage, start_date)
        )
        return True

    def write(self, vals):
        from_stage_tasks = {}
        if "stage_id" in vals:
            for task in self.filtered(lambda t: t.stage_id.time_tracking):
                from_stage_tasks[task] = (task.stage_id, task.date_last_stage_update)

        res = super().write(vals)

        for task, (from_stage, start_date) in from_stage_tasks.items():
            task.action_stage_time_tracking(from_stage, start_date)

        return res


class ProjectTaskTypeTimeTracking(models.Model):
    _name = "project.task.type.time.tracking"
    _description = "Task Stage Time Tracking"

    task_id = fields.Many2one(
        "project.task",
        string="Task",
        ondelete="cascade",
        copy=False,
        required=True,
    )
    from_stage_id = fields.Many2one("project.task.type", string="From Stage", required=True)
    to_stage_id = fields.Many2one("project.task.type", string="To Stage", required=True)
    start_date = fields.Datetime(string="Start Date", required=True)
    end_date = fields.Datetime(string="End Date", required=True)
    duration_display = fields.Char(compute="_compute_duration", string="Duration")

    @api.depends("start_date", "end_date")
    def _compute_duration(self):
        for time_tracking in self:
            diff_date = relativedelta(time_tracking.end_date, time_tracking.start_date)
            if diff_date.years > 0:
                duration_display = (
                    _("%d Year", diff_date.years)
                    if diff_date.years == 1
                    else _("%d Years", diff_date.years)
                )
            elif diff_date.months > 0:
                duration_display = (
                    _("%d Month", diff_date.months)
                    if diff_date.months == 1
                    else _("%d Months", diff_date.months)
                )
            elif diff_date.days > 0:
                duration_display = (
                    _("%d Day", diff_date.days)
                    if diff_date.days == 1
                    else _("%d Days", diff_date.days)
                )
            elif diff_date.hours > 0:
                duration_display = (
                    _("%d Hour", diff_date.hours)
                    if diff_date.hours == 1
                    else _("%d Hours", diff_date.hours)
                )
            elif diff_date.minutes > 0:
                duration_display = (
                    _("%d Minute", diff_date.minutes)
                    if diff_date.minutes == 1
                    else _("%d Minutes", diff_date.minutes)
                )
            else:
                duration_display = (
                    _("%d Second", diff_date.seconds)
                    if diff_date.seconds == 1
                    else _("%d Seconds", diff_date.seconds)
                )

            time_tracking.duration_display = duration_display
