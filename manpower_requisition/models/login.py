from odoo.exceptions import ValidationError,UserError
from datetime import datetime, timedelta
from odoo.tools.translate import _
from odoo import api, fields, models, http


class LoginManpowerRequisition(models.TransientModel):
    _name = "login.manpower"
    _description = 'Log into Manpower Requisition'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Name')
    security_pin = fields.Char(string='ID/Passport Number')
    trust_pin = fields.Char(string='Pin', related='employee_name.identification_id', readonly=True)

    def login_button(self):
        if self.employee_name.employee_role == 'supervisor':
            if self.employee_name:
                if self.security_pin == self.trust_pin:
                    self.ensure_one()
                    return {
                        'name': 'Manpower Requisition',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'manpower.requisition',
                        'domain': [('requestor.name', '=', self.employee_name.name)],
                        'context': {
                            'user_name': self.employee_name.name,
                        },
                    }
                else:
                    raise ValidationError('ID Number does not match the username')
            else:
                raise ValidationError('Please fill in the Login details')
        else:
            raise ValidationError('Sorry you are not allowed to raise manpower requisition. You can try an win the'
                                  ' HR with some freshly baked cakes!!!')


    def manager_log_in(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com' or self.env.user.login \
                == 'topman@neiltd.com' or self.env.user.login == 'rakhi@neiltd.com':
            self.ensure_one()
            return {
                'name': 'Manpower Requisition',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'manpower.requisition',
            }
        else:
            raise ValidationError('Sorry you are not in the management team. You can try an win the'
                                  ' HR with some freshly baked cakes!!!')


class IsEmployeeAllowedToRaise(models.Model):
    _inherit = 'hr.employee'

    employee_role = fields.Selection([('supervisor', 'Supervisor'), ('non_supervisor', 'Non-Supervisor')], string='Role')
