from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class PowderSamplingAttemptLogs(models.Model):
    _name = 'sampling.attempts'
    _description = 'Powder Sample Development Attempts Logs'
    _rec_name = 'reference'
    _order = "id desc"

    reference = fields.Char(string='Reference Number', readonly=True)
    time_taken = fields.Float(string='Time Taken', readonly=True)
    start_time = fields.Datetime(string='Start Time', readonly=True)
    end_time = fields.Datetime(string='Stop Time', readonly=True)
    client_comments = fields.Text('Client Comments', readonly=True)
    action_time = fields.Datetime(string='Approve/Decline Time', readonly=True)
    sample_attachment = fields.Binary(string='Approval Attachment', readonly=True)
    state = fields.Char(string='Status', readonly=True)


class BomDeprecatedField(models.Model):
    _inherit = "mrp.bom"

    deprecated = fields.Boolean(string='Deprecated')

