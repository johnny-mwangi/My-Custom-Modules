from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from odoo.exceptions import ValidationError

AVAILABLE_PRIORITIES = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 4),
    ('5', 5)
]


class AssignProject(models.TransientModel):
    _name = "assign"
    _description = 'Assigning A Project'

    assigned_to = fields.Many2one('hr.employee', string='Assign To',
                                  domain="[('department_id.name', '=', 'IT & ERP')]")
    deadline = fields.Datetime('Set A Deadline')
    start_date = fields.Datetime(string='Start Date')
    priority = fields.Selection([('high', 'High Priority'), ('medium', 'Medium'),
                                 ('low', 'Low Priority')], string='Project Priority')

    def assign(self):
        item_id = self.env.context.get('project_id')
        item = self.env['it.project'].browse(item_id)
        item.assigned_to = self.assigned_to
        item.release_date = self.deadline
        item.start_date = self.start_date
        item.priority = self.priority
        item.stages = 'assigned'
        pro_id = self.env['it.project.stage'].search([('sequence', '=', 2)])
        item.stage_id = pro_id.id
        item.assign_email()

        # send email to employee.


class ClientApprovalRating(models.TransientModel):
    _name = "approve.project"
    _description = 'Approve & Rate A Project'

    client_comment = fields.Text('Client Feedback')
    client_pin = fields.Char('Your ID Number')
    hod_comments = fields.Text('Approval Comments')
    project_rating = fields.Selection(AVAILABLE_PRIORITIES, "Rate Project", default='0')

    def approve_project(self):
        item_id = self.env.context.get('project_id')
        item = self.env['it.project'].browse(item_id)
        if self.client_pin == item.process_owner.identification_id:
            item.project_rating = self.project_rating
            item.client_approval = self.client_comment
            item.client_approval_date = datetime.now()
            item.rating_email()
            item.stages = 'done'
            pro_id = self.env['it.project.stage'].search([('sequence', '=', 7)])
            item.stage_id = pro_id.id
        else:
            raise ValidationError('Sorry this is not yor decision to make')

    def not_satisfied(self):
        item_id = self.env.context.get('project_id')
        item = self.env['it.project'].browse(item_id)
        if self.client_pin == item.process_owner.identification_id:
            item.client_approval = self.client_comment
            item.not_satisfied_email()
            item.stages = 'alpha'
            pro_id = self.env['it.project.stage'].search([('sequence', '=', 4)])
            item.stage_id = pro_id.id
        else:
            raise ValidationError('Sorry this is not yor decision to make')

    def approve_hod(self):
        item_id = self.env.context.get('project_id')
        item = self.env['it.project'].browse(item_id)
        if item.stages == 'alpha':
            item.hod_approval_alpha = self.hod_comments
            item.stages = 'better'
            pro_id = self.env['it.project.stage'].search([('sequence', '=', 5)])
            item.stage_id = pro_id.id
        else:
            item.hod_approval_beta = self.hod_comments
            item.stages = 'client'
            pro_id = self.env['it.project.stage'].search([('sequence', '=', 6)])
            item.stage_id = pro_id.id
            item.completion_date = datetime.now()
            item.email_client()

    def reject_hod(self):
        item_id = self.env.context.get('project_id')
        item = self.env['it.project'].browse(item_id)
        if item.stages == 'alpha':
            item.not_satisfied_hod()
            item.hod_approval_alpha = self.hod_comments
        else:
            item.not_satisfied_hod()
            item.hod_approval_beta = self.hod_comments
