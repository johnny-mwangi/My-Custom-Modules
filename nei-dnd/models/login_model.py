from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class DndLogin(models.TransientModel):
    _name = "dnd.login"
    _description = 'Log into DND Application'
    _rec_name = 'display_name'

    employee_name = fields.Many2one('hr.employee', string='Name')
    security_pin = fields.Char(string='ID/Passport Number')
    display_name = fields.Char(string='Resolve', default='D&D')

    def login_button(self):
        self.check_if_empty()
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        # Info and Top management log in
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':

            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
            }
        # DND Team
        elif self.employee_name.name == dnd_dep.manager_id.name and self.security_pin == self.employee_name.identification_id:
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    ('state', '!=', 'new')
                ],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        # Karis
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and 'DESIGN & DEVELOPMENT COORDINATOR' in self.employee_name.job_title:
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    ('state', '!=', 'new')
                ],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and 'DRAUGHTSMAN' in self.employee_name.job_title:
            print('This is not a HOD')
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    '|', '|',
                    ('state', 'in', ['3d_approval', 'assign_task']),
                    ('assigned_to.name', '=', self.employee_name.name),
                    ('drawing_state', 'in', ['upload', 'pending_assign'])
                ]
                ,

                'context': {
                    'user_name': self.employee_name.name,
                },
            }

        # CAD CAM Team
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and 'PROGRAMMER' in self.employee_name.job_title:
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    ('state', 'in',
                     ['cad_p_assign', 'cad_in', 'p_checklist', 'cad_approval', 'cad_mass_start', 'p_creation',
                      'p_inspection', 'cad_mass', 'p_client_approval', '3d_approval',
                      'cad_m_approval', 'closed', 'rejected', 'cad_mass_in', 'cad_assigned',
                      'verification', 'approve_verification', 'submitted', 'costing_approval', 'costing_approval2']),

                ],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        # QC Team
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and 'QC' in self.employee_name.job_title:
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    ('state', 'in',
                     ['p_inspection', 'cad_mass', 'cad_mass_in', 'p_client_approval',
                      'cad_m_approval', 'closed', 'rejected', 'verification', 'approve_verification',
                      'submitted', 'costing_approval', 'costing_approval2'])
                ],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        # Production Team
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and self.employee_name.job_title == 'PRODUCTION MANAGER':
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [
                    ('state', 'in',
                     ['cad_m_approval', 'closed', 'rejected', 'submitted', 'costing_approval', 'costing_approval2'])
                ],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        # sales team
        elif self.employee_name and self.security_pin == self.employee_name.identification_id and self.employee_name.department_id.name == 'SALES & MARKETING':
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [('raised_by', '=', self.env.user.id)],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        # All others
        elif self.employee_name and self.security_pin == self.employee_name.identification_id:
            print('All others')
            return {
                'name': 'D&D Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'dnd.main',
                'domain': [('employee_requesting', '=', self.employee_name.id)],
                'context': {
                    'user_name': self.employee_name.name,
                },
            }
        else:
            raise ValidationError('Sorry something went wrong, please try checking the login details.')

    def check_if_empty(self):
        if self.security_pin:
            pass
        elif self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman1@neiltd.com':
            pass
        elif not self.security_pin:
            raise ValidationError('Kindly enter some login details')
