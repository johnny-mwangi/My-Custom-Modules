from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ConfigureSettingForNKula(models.TransientModel):
    _inherit = 'res.config.settings'

    cost_per_meal = fields.Integer(string="Cost Per Meal")
    load_monthly = fields.Float(string="To Load Monthly Balance")
