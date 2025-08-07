from odoo import api, fields, models


class UpdateAccounting(models.Model):
    """ Inherit Accounting Model"""
    _inherit = "account.move"

    collected_by = fields.Char(string='Collected By')
    id_number = fields.Char(string='ID Number')

