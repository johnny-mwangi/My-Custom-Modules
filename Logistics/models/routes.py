from odoo import api, fields, models
class Routes(models.Model):
    _name = 'logistics.routes'
    _description = 'Logistics Routes'
    _rec_name = 'route'

    route = fields.Char(string='Route', required=True)