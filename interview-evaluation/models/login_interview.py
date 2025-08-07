from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class InterviewLogin(models.TransientModel):
    _name = "interview.login"
    _description = 'Log into leave request'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Name')
    security_pin = fields.Char(string='ID/Passport Number')
    trust_pin = fields.Char(string='Pin', related='employee_name.identification_id', readonly=True)

    def login_button_interviewer(self):
        if self.employee_name:
            if self.security_pin == self.trust_pin:
                self.ensure_one()
                return {
                    'name': 'Pending Interviews',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'interview.questions',
                    'domain': [('interviewer', '=', self.employee_name.name)],
                    'context': {
                        'user_name': self.employee_name.name,
                        'search_default_pending_evaluation': 1
                    },
                }
            else:
                raise ValidationError('ID Number does not match the username')
        else:
            raise ValidationError('Please fill in the Login details')

    def hod_login_button(self):
        if self.employee_name:
            job_positions = self.env['hr.job'].search([('department_id.manager_id.name', '=', self.employee_name.name)])
            if self.security_pin == self.trust_pin:
                if job_positions:
                    return {
                        'name': 'Applicant Reviews',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'kanban',
                        'res_model': 'hr.job',
                        'domain': [('id', 'in', job_positions.ids)],
                        'view_id': self.env.ref('hr_recruitment.view_hr_job_kanban').id,
                        'context': {
                            'user_name': self.employee_name.name,
                        },
                    }
                else:
                    raise ValidationError('No job positions found or maybe you are not a head of department')
            else:
                raise ValidationError('ID Number does not match the username')
        else:
            raise ValidationError('Please fill in the Login details')

    def hr_login_button(self):
        if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Applicant Reviews',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'hr.applicant',
                'domain': [('state', 'in', ['hr_feedback', 'background'])]
            }
        else:
            raise ValidationError('Access denied')

    def md_login_button(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Applicant Reviews',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'hr.applicant',
                'domain': [('hr_recommendation', '=', 'recommend'), ('state', '=', 'md')],
            }
        else:
            raise ValidationError('Access denied')
