from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class ApprovalWizard(models.Model):
    _name = "location.rates"
    _description = 'Different location rates'
    _rec_name = 'name'

    name = fields.Char(string='Location Name')
    rates = fields.Float(string='Location Rate')
