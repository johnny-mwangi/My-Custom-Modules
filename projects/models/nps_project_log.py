from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class ProjectAttemptLogs(models.Model):
    _name = "project.logs"
    _description = 'Project Attempt Logs'
    _rec_name = 'title'
    _order = "id desc"

    title = fields.Char(string='Project Name')
    project_id = fields.Many2one('project.task', string='Parent Project')
    date_log = fields.Datetime(string='Action Time')
    remarks = fields.Text(string='Remarks')
    attachment = fields.Binary(string='Related Attachment')
    stage = fields.Char(string='Stage')
    state = fields.Selection([('rejection', 'Rejected'), ('approval', 'Approved')], sting='Action')
