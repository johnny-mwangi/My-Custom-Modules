from odoo.exceptions import ValidationError,UserError
from datetime import datetime, timedelta
from odoo.tools.translate import _
from odoo import api, fields, models, http


class RequestLeave(models.Model):
    _inherit = 'account.move'

    location_ids = fields.Many2one('location.rates', string='Location')

    @api.depends('location_ids')
    @api.onchange('location_ids')
    def compute_price_as_per_location(self):
        if not self.invoice_line_ids and self.location_ids:
            self.location_ids = None
            raise ValidationError('Please add some Invoice Lines')
        for each in self.invoice_line_ids:
            price = self.location_ids.rates
            each.price_unit = price

            #


class SetProdCostAsPerUser(models.Model):
    _inherit = 'product.template'

    standard_price_pro = fields.Float(string='Cost', compute='update_price_per_user')

    # def update_price_per_user(self):
    #     for record in self:
    #         record.standard_price = record.standard_price * 2

