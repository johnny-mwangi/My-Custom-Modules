from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError


class HrEmployeeInheritance(models.Model):
    _inherit = 'hr.employee'
    onboarding = fields.Selection([('new', 'New'), ('onboaded', 'Onborded'), ('offboarding', 'offboarding'),
                                   ('expired', 'Expired')], string='Boarding State', default='new')

    def action_open_onboarding(self):
        existing = self.env['employee.on_boarding'].search([('employee_id', '=', self.id)])
        if existing:
            return {
                'name': 'Employee Orientation & Induction Program',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'employee.on_boarding',
                'res_id': existing.id,
            }
        else:
            # Creating the main model
            main_record = self.env['employee.on_boarding'].create({
                'employee_id': self.id,
                'on_boarding_date': fields.Date.today(),
                'department': self.department_id.id,
                'designation': self.job_id.id,
                'id_number': self.identification_id,
                'job_title': self.job_title,
            })
            return {
                'name': 'Employee Orientation & Induction Program',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'employee.on_boarding',
                'res_id': main_record.id,
            }

    def onboarding_checklist(self):
        existing = self.env['onboarding.checklist'].search([('employee_id', '=', self.id)])
        if existing:
            print('does exist')
            return {
                'name': 'Employee Orientation & Induction Program',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'onboarding.checklist',
                'res_id': existing.id,
            }
        else:
            print('Does not exist')
            # Creating the main model
            main_record = self.env['onboarding.checklist'].create({
                'employee_id': self.id,
                'phone': self.work_phone,
                'department': self.department_id.id,
                'designation': self.job_id.id,
                'id_number': self.identification_id,
            })
            return {
                'name': 'Employee Orientation & Induction Program',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'onboarding.checklist',
                'res_id': main_record.id,
            }

    def offboarding_checklist(self):
        existing = self.env['offboarding.checklist'].search([('employee_id', '=', self.id)])
        if existing:
            return {
                'name': 'HR OFFBOARDING CHECKLIST',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'offboarding.checklist',
                'res_id': existing.id,
            }
        else:
            # Creating the main model
            main_record = self.env['offboarding.checklist'].create({
                'employee_id': self.id,
                'phone': self.work_phone,
                'department': self.department_id.id,
                'designation': self.job_id.id,
                'id_number': self.identification_id,
            })
            return {
                'name': 'HR OFFBOARDING CHECKLIST',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'offboarding.checklist',
                'res_id': main_record.id,
            }

    def action_start_off_boarding(self):
        existing = self.env['exit.form'].search([('employee_id', '=', self.id)])
        if existing:
            return {
                'name': 'Employee Offboarding',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'exit.form',
                'res_id': existing.id,
            }
        else:
            return {
                'name': 'Employee Offboarding',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'start.off_boarding',
                'target': 'new',
                'context': {
                    'employee_ids': self.id,
                },
            }

    def complete_off_boarding(self):
        existing = self.env['exit.form'].search([('employee_id', '=', self.id)])
        if existing.off_boarding_type == 'resignation':
            self.onboarding = 'expired'
            self.active = False
            # Get the survey record
            survey = self.env.ref('employee_on_off_boarding.exit_interview_survey')

            # Generate the URL to the survey
            survey_url = survey.get_start_url()

            # Prepare the email body with the link
            email_body = f'Dear {self.name},<br>' \
                         f'As part of our procedures in the employee life cycle, ' \
                         f'we conduct exit interviews for all employees who voluntarily exit the company for ' \
                         f'one reason or another.<br>' \
                         f'Please find below the exit interview form. Kindly give your feedback.<br>' \
                         f'The survey will only take a few minutes.<br>' \
                         f'<a href="{survey_url}">Open Interview Form</a>'

            # Find the template
            template = self.env.ref('employee_on_off_boarding.employee_off_boarding_mail_template')

            # Update the email content
            template.write({
                'email_to': self.private_email, #replace with private_email
                'email_cc': 'rakhi@neiltd.com, hr@neiltd.com, admin@neiltd.com',
                'subject': 'Employee Exit Interview',
                'body_html': email_body
            })

            # Send the email
            template.send_mail(self.id, force_send=True)

        else:
            self.onboarding = 'expired'
            self.active = False
