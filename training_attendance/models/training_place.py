from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class TrainingPlaces(models.Model):
    _name = "training.place"
    _description = 'Training Venue Model'
    _order = "id desc"
    _rec_name = 'place'

    place = fields.Char(string='Place Of Training')
    capacity = fields.Char(string='Carrying Capacity')


class MembersPresent(models.Model):
    _name = "members.present"
    _description = 'Members Present Model'
    _order = "id desc"

    member_name = fields.Char(string='Name')
    training_id = fields.Many2one('minutes', string='Minutes')


class MembersAbsentWithout(models.Model):
    _name = "members.absent"
    _description = 'Members Present Model'
    _order = "id desc"

    member_name = fields.Char(string='Name')
    absent_id = fields.Many2one('minutes', string='Minutes')
    connector = fields.Integer(string='Parent Minutes')

