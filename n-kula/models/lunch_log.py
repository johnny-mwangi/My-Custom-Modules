from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class LunchLogs(models.Model):
    _name = "lunch.log"
    _description = 'N-Kula Lunch Daily Log'
    _order = "id desc"

    employee_name = fields.Char(string='Employee Name')
    day = fields.Date(string='Date')
    amount = fields.Integer(string='Amount Ded')
    balance = fields.Integer(string='Balance')
    company = fields.Char(string='Company')
    partner_id = fields.Many2one('res.partner', string='Supplier')
    connect = fields.One2many('dynamic.deduction', 'deduction_id', string='Connection')


class NKulaScanner(models.Model):
    _name = "employee.scanner"
    _description = 'This is the Scanning model'
    _rec_name = 'model_name'

    model_name = fields.Char(string='Barcode Scanned', default='Canteen')
    barcode_found = fields.Char(string='Barcode Scanned')
    image = fields.Binary(string='Image', attachment=True, store=True)
    counter = fields.Integer('Today List', compute='today_count')

    def today_count(self):
        for transfer in self:
            po_ids = self.env['lunch.log'].search([('day', '=', fields.Date.today())])
            if po_ids:
                transfer.counter = len(po_ids)
            else:
                transfer.counter = 0

    def compare_barcode(self):
        self.ensure_one()
        return {
            'name': 'Lunch Log',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree',
            'res_model': 'lunch.log',
            'domain': [('day', '=', fields.Date.today())],
        }

    def open_full_list(self):
        self.ensure_one()
        return {
            'name': 'Lunch Log',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree',
            'res_model': 'lunch.log',
        }


class LunchSubtraction(models.Model):
    _name = "dynamic.deduction"
    _description = 'Dynamic balance fields'
    _rec_name = 'search_by'

    per_meal = fields.Float(string='Charges Per Meal')
    monthly_balance = fields.Float(string='Monthly Balance')
    search_by = fields.Char(string='Search', readonly=True)
    allow_double_scan = fields.Boolean(string='Allow Multiple Scanning', default=False)
    partner = fields.Many2one('res.partner', string='Caterer ')
    deduction_id = fields.Many2one('lunch.log', string='Lunch Connect')
