from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class NotificationModel(models.Model):
    _name = "employee.notifications"
    _description = 'Employee Notification Model'

    employee_id = fields.Many2one('hr.employee', string='Employee')
    state = fields.Selection([('active', 'Active'), ('inactive', 'Inactive')], default='active', string='State')
    notification = fields.Text(string='Notification')
    start = fields.Datetime(string='From')
    end = fields.Datetime(string='To')

