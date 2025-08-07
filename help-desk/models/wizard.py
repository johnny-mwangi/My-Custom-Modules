from odoo import models, fields, api
from odoo.exceptions import ValidationError

AVAILABLE_PRIORITIES = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 4),
    ('5', 5)
]



class HelpDeskWizard(models.TransientModel):
    _name = 'help.desk.wizard'
    _description = 'Help Desk Wizard'

    ticket_id = fields.Many2one('helpdesk.ticket', string='Ticket')

    assigned_to = fields.Many2one('hr.employee', string='Assigned To', domain=[('department_id.name', '=', 'IT & ERP')])
    rating = fields.Selection(AVAILABLE_PRIORITIES, "Rating", default='0')

    case_type = fields.Selection([
        ('Request', 'Request'),
        ('Question', 'Question'),
        ('Problem', 'Problem'),
        ('Update', 'Update'),
        ('Other', 'Other')
    ], string="Ticket Type")

    expected_deadline = fields.Datetime(string='Deadline')
    root_cause = fields.Text('Root Cause Action')
    immediate_action = fields.Text('Immediate Action')
    corrective_action = fields.Text('Corrective Action')
    pending_user = fields.Text('Comments')
    hod_verification = fields.Text('Hod Comments')
    corrective_analysis = fields.Text('Corrective Analysis')
    start_time = fields.Datetime(string='Start Time')
    ticket_time = fields.Datetime(string='Ticket Time')
    pin = fields.Char(string='ID No')
    outsource = fields.Boolean(string='Outsource Service')
    it_priority = fields.Selection([
        ('Not Urgent', 'Not Urgent'),
        ('Normal', 'Normal'),
        ('Urgent', 'Urgent'),
    ], string="Priority", required=False)

    def action_assign(self):
        print(self.assigned_to.identification_id)
        if self.pin == self.assigned_to.identification_id:
            item_id = self.env.context.get('help_desk')
            item = self.env['helpdesk.ticket'].browse(item_id)
            item.state = 'assigned'
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Assigned')])
            item.stage_id = stages_id.id
            item.Ticket_type = self.case_type
            item.assigned_to = self.assigned_to
            item.it_priority = self.it_priority
            # do a deadline generation and an email to user
            item.set_deadline()
            item.adjustment_user_email()
        else:
            raise ValidationError('Check your details')

        # item.action_assign = self.action_assign

    def action_submit_root_cause(self):
        item_id = self.env.context.get('help_desk')
        item = self.env['helpdesk.ticket'].browse(item_id)
        if self.pin == item.assigned_to.identification_id or self.env.user.login == 'info@neiltd.com':
            if self.outsource and self.expected_deadline:
                item_id = self.env.context.get('help_desk')
                item = self.env['helpdesk.ticket'].browse(item_id)
                item.state = 'corrective'
                stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Corrective Analysis')])
                item.stage_id = stages_id.id
                item.root_cause = self.root_cause
                item.immediate_action = self.immediate_action
                item.deadline = self.expected_deadline
                # an email of outsource notification
                item.adjustment_user_email_out_source()
            elif not self.outsource:
                item_id = self.env.context.get('help_desk')
                item = self.env['helpdesk.ticket'].browse(item_id)
                item.state = 'corrective'
                stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Corrective Analysis')])
                item.stage_id = stages_id.id
                item.root_cause = self.root_cause
                item.immediate_action = self.immediate_action
        else:
            raise ValidationError('This ticket is not assigned to you')

    def action_hod_decline(self):
        it_hod = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
        hod = it_hod.manager_id
        if self.pin == hod.identification_id:
            item_id = self.env.context.get('help_desk')
            item = self.env['helpdesk.ticket'].browse(item_id)
            item.state = 'corrective'
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Corrective Analysis')])
            item.stage_id = stages_id.id
            item.hod_reject = self.hod_verification
            item.send_hod_rejection_notification()
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }
        else:
            raise ValidationError('Please check your ID Number and make sure you are the IT HOD')

    def action_corrective_action(self):
        item_id = self.env.context.get('help_desk')
        item = self.env['helpdesk.ticket'].browse(item_id)
        if self.pin == item.assigned_to.identification_id or self.env.user.login == 'info@neiltd.com':
            item.state = 'pending_user'
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Pending User Approval')])
            item.stage_id = stages_id.id
            item.send_user_approval_request()
            item.corrective_action = self.corrective_action
            item.corrective_action_time = fields.Datetime.now()
            item.compute_time_taken()
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }
        else:
            raise ValidationError('This task is not assigned to you')

    def action_pending_user(self):
        item_id = self.env.context.get('help_desk')
        item = self.env['helpdesk.ticket'].browse(item_id)
        if self.pin == item.requester.identification_id:
            item.state = 'hod_verification'
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Pending HOD Verification')])
            item.stage_id = stages_id.id
            item.send_hod_verification_request()
            item.user_approval_time = fields.Datetime.now()
            item.user_comments = self.pending_user
            item.rating = self.rating
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }
            # patch the star rating to the integer field you created
        else:
            raise ValidationError('Are you sure you raised the IT Helpdesk or is your ID incorrect?')

    def decline_solution(self):
        item_id = self.env.context.get('help_desk')
        item = self.env['helpdesk.ticket'].browse(item_id)
        if self.pin == item.requester.identification_id:
            item.state = 'corrective'
            item.user_reject = self.pending_user
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Corrective Analysis')])
            item.stage_id = stages_id.id
            item.send_user_rejection_notification()
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }
        else:
            raise ValidationError('Incorrect ID Number')

    def action_hod_verification(self):
        it_hod = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
        hod = it_hod.manager_id
        if self.pin == hod.identification_id:
            item_id = self.env.context.get('help_desk')
            item = self.env['helpdesk.ticket'].browse(item_id)
            item.state = 'closed'
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Closed')])
            item.stage_id = stages_id.id
            item.hod_verification = self.hod_verification
            item.hdo_approval_time = fields.Datetime.now()
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }
        else:
            raise ValidationError('Please confirm your ID Number if you are the IT HOD')

    def action_ask_for_assistance(self):
        item_id = self.env.context.get('help_desk')
        item = self.env['helpdesk.ticket'].browse(item_id)
        item.assigned_to = self.assigned_to
        item.request_for_a_hand()
        return {
            'name': 'IT Helpdesk',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'helpdesk.ticket',
        }

    # def send_email_notification(self, template_name):
    #     template = self.env.ref('help_desk.' + template_name, raise_if_not_found=False)
    #     if template:
    #         template.with_context(object=self).send_mail(self.ticket_id.id, force_send=True)







