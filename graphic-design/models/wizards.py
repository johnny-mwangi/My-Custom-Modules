from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class ApprovalWizard(models.TransientModel):
    _name = "graphics.approvals"
    _description = 'Graphics Approval Wizards'

    approval_comments = fields.Text('Remarks')
    deadline_date = fields.Date(string='Set Deadline')
    assigned_to = fields.Many2one('hr.employee', string='Assigned To')
    priority = fields.Selection([('high', 'High Priority'), ('medium', 'Medium'),
                                 ('low', 'Low Priority')],
                                string='Project Priority')

    def action_assign(self):
        item_id = self.env.context.get('graphic_id')
        item = self.env['graphic.design'].browse(item_id)
        item.assigned_to = self.assigned_to
        item.set_deadline = self.deadline_date
        item.assigned_on = datetime.now()
        item.state = 'assigned'
        item.assign_email()
        item.priority = self.priority
        # assignment email

    def action_approve(self):
        item_id = self.env.context.get('graphic_id')
        item = self.env['graphic.design'].browse(item_id)
        if item.state == 'approval':
            item.hod_approval = self.approval_comments
            item.state = 'client_approval'
            item.client_approval_email()
        elif item.state == 'client_approval':
            item.client_approval = self.approval_comments
            item.state = 'done'
            item.client_approve()

    def action_decline(self):
        item_id = self.env.context.get('graphic_id')
        item = self.env['graphic.design'].browse(item_id)
        if item.state == 'approval':
            item.hod_approval = self.approval_comments
            item.state = 'in_progress'
            item.hod_decline()
        elif item.state == 'client_approval':
            item.client_approval = self.approval_comments
            item.state = 'in_progress'
            item.client_decline()
