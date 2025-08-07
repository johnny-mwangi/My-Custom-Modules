from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError

#Below Can be named in any order
class DepotLocation(models.Model):
    _name = "depot.locations"
    _description = 'Add KPC Tariffs'
    _rec_name = 'name'

    name = fields.Char(string='Depot Location Name')
    rates = fields.Float(string='Depot Location Rate')