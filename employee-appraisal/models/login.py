from odoo.exceptions import ValidationError

from odoo import api, fields, models, http


class LogIn(models.TransientModel):
    _name = "login"
    _description = 'Login Model'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Name', required=True)
    security_pin = fields.Char(string='ID/Passport Number', required=True)
    trust_pin = fields.Char(string='Pin', related='employee_name.identification_id', readonly=True)

    def login_button(self):
        if self.security_pin == self.trust_pin:
            self.ensure_one()
            print('opening')
            return {
                'name': 'Performance Appraisal',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'appraisal',
                'domain': [('supervisor', '=', self.employee_name.name)],
                'context': {
                    'default_name': self.employee_name.name,
                },
            }
        else:
            raise ValidationError('Invalid ID Number')

