from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class ProjectSubTasks(models.Model):
    _name = "project.sub.tasks"
    _description = 'Solar Project Sub Tasks'
    _rec_name = 'title'

    title = fields.Char(string='Task Title')
    assigned_to = fields.Many2many('hr.employee', string='Assign To')
    deadline = fields.Datetime(string='Deadline')
    time_met = fields.Datetime(string='Time Completed')
    start_time = fields.Datetime(string='Start Time')
    state = fields.Selection([('new', 'Draft'), ('open', 'Open'), ('closed', 'Closed')], default='new', string='Status')
    project_sub_task = fields.Many2one('project.task', string='Prent Project')

    def action_action_start_subtask(self):
        self.state = 'open'
        self.start_time = datetime.now()


    def action_mark_as_done(self):
        self.state = 'closed'
        self.time_met = datetime.now()


class ProjectTimeSheet(models.Model):
    _name = "project.time.sheet"
    _description = 'Solar Project Sub Tasks'

    project_task = fields.Many2one('project.sub.tasks', string='Title')
    employee = fields.Many2one('hr.employee', string='Employee')
    description = fields.Text(string='Task Description')
    start_time = fields.Datetime(string='Start Time')
    end_time = fields.Datetime(string='Finish Time')
    attachment = fields.Binary(string='Report Attachment')
    project_task_timesheet = fields.Many2one('project.task', string='Prent Project')




