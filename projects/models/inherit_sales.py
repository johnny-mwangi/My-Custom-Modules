from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class SalesAddOns(models.Model):
    _inherit = 'sale.order'

    project_number = fields.Many2one('project.task', string='Project Number')
    npsl_logo = fields.Binary(string='Logo')


class ParentForReviewProduct(models.Model):
    _name = 'guidelines'

    parent_board = fields.Many2one('npsl.bom.products', string='Parent Board', readonly=True)
    production_ids = fields.One2many('production.stages.slave', 'board_ids', string='Production Operations Guide')

