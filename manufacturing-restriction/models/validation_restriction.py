from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from odoo.tools.float_utils import float_compare, float_is_zero, float_round

from odoo.exceptions import ValidationError, UserError


class ValidationRestriction(models.Model):
    _inherit = 'stock.picking'

    def button_validate(self):
        if self.picking_type_id.validation_true:
            if self.env.user.login == 'stores@neiltd.com' or self.env.user.login == 'stores1@neiltd.com':
                print(self.env.user.login)
                return super(ValidationRestriction, self).button_validate()
            else:
                raise ValidationError('You can not validate this transfer.')
        else:
            return super(ValidationRestriction, self).button_validate()



class PinSystem(models.TransientModel):
    _name = "pin.system"
    _description = 'Pin System Validation Restriction'

    employee_id = fields.Many2one('hr.employee', string='Stores Manager',
                                  default=lambda self: self.get_employee_detail())
    trust_pin = fields.Char(string='Pin', related='employee_id.identification_id')
    pin = fields.Char(string='ID Number')

    def validate_the_product(self):
        item_id = self.env.context.get('validation_id')
        item = self.env['stock.picking'].browse(item_id)
        if self.pin != self.trust_pin:
            raise ValidationError('Action not allowed!')

        return super(PinSystem, self).button_validate()

    def get_employee_detail(self):
        employee = self.env['hr.employee'].search([('job_title', '=', 'STORES MANAGER')])
        return employee[:1]


class ValidationRequired(models.Model):
    _inherit = 'stock.picking.type'

    validation_true = fields.Boolean('Validation Approval?')
