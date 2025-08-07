from datetime import timedelta, datetime

from odoo import models, fields, api, SUPERUSER_ID
from odoo.exceptions import ValidationError

AVAILABLE_PRIORITIES = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 4),
    ('5', 5)
]


class HelpDeskTicket(models.Model):
    _name = 'helpdesk.ticket'
    _description = 'Help Desk Ticket'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ticket_number'
    _order = "id desc"

    title = fields.Char(string="Title", required=False, tracking=True)
    ticket_number = fields.Char(string='Ticket Number', readonly=True)
    requester = fields.Many2one('hr.employee', string="Requester", required=True)
    case_category = fields.Selection([
        ('hardware', 'Hardware'),
        ('software', 'Software'),
        ('internet_network', 'Internet and Network'),
        ('odoo', 'Odoo'),
        ('printing', 'Printing'),
        ('sharepoint', 'Sharepoint'),
        ('outlook', 'Outlook'),
        ('other', 'Other'),
    ], string="Case Category", required=True)
    case_sub_category = fields.Many2one('helpdesk.subcategory', string="Case Sub Category",
                                        domain="[('case_type', '=', case_category)]", required=True)
    priority = fields.Selection([
        ('Not Urgent', 'Not Urgent'),
        ('Normal', 'Normal'),
        ('Urgent', 'Urgent')
    ], string="Priority", required=True)
    description = fields.Text(string="Description", required=True)
    status = fields.Selection([
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ], string="Status", default='new')
    assigned_to = fields.Many2one('hr.employee', string='Assigned To', required=False)

    expected_deadline = fields.Datetime(string='Expected Deadline', readonly=True)
    # case_type = fields.Char(string='Case Type', readonly=True)
    root_cause = fields.Text(string="Root Cause")
    immediate_action = fields.Text(string="Immediate Action")
    corrective_action = fields.Text(string='Corrective Action')
    corrective_action_time = fields.Datetime(string='Corrective Action Time')
    user_approval_time = fields.Datetime(string='User Approval Time')
    user_comments = fields.Text(string='User Comments')
    hdo_approval_time = fields.Datetime(string='HOD Verification Time')
    hod_verification = fields.Text(string='HOD Approval Comments')
    ticket_time = fields.Datetime(string='Ticket Time')
    start_time = fields.Datetime(string='Start Time', readonly=True)
    Ticket_type = fields.Selection([
        ('Request', 'Request'),
        ('Question', 'Question'),
        ('Problem', 'Problem'),
        ('Update', 'Update'),
        ('Other', 'Other')
    ], string="Ticket Type", readonly=True)
    state = fields.Selection([
        ('new', 'New'),
        ('p_assign', 'Pending Assign'),
        ('assigned', 'Assigned'),
        ('root_cause', 'Root Cause Analysis'),
        ('corrective', 'Corrective Analysis'),
        ('pending_user', 'Pending User Approval'),
        ('hod_verification', 'HOD Verification'),
        ('closed', 'Closed')
    ], default='new', string='State')

    message_follower_ids = fields.Many2many('mail.followers', 'helpdesk_ticket_message_followers_rel',
                                            'ticket_id', 'follower_id', string='Followers')
    message_ids = fields.One2many('mail.message', 'res_id', domain=[('model', '=', 'helpdesk.ticket')])
    hod_id = fields.Many2one('res.users', string='HOD')
    rating = fields.Selection(AVAILABLE_PRIORITIES, string="Service Rating", readonly=True)
    corrective_analysis = fields.Text(string='Corrective Analysis', readonly=True)
    deadline = fields.Datetime(string='Deadline', readonly=True)
    it_priority = fields.Selection([
        ('Not Urgent', 'Not Urgent'),
        ('Normal', 'Normal'),
        ('Urgent', 'Urgent'),
    ], string="Priority", required=False)
    request_date = fields.Datetime(string='Requested At', readonly=True)
    to_assist = fields.Many2one('hr.employee', string='Assist')
    hod_reject = fields.Text(string='HOD REject')
    user_reject = fields.Text(string='User REject')
    time_taken = fields.Float(string='Time Taken', readonly=True)

    #
    def set_deadline(self):
        if self.Ticket_type == 'Not Urgent':
            self.deadline = self.request_date + timedelta(days=7)
        elif self.Ticket_type == 'Normal':
            self.deadline = self.request_date + timedelta(days=5)
            # To be reviewed
        else:
            self.deadline = self.request_date + timedelta(days=3)

    # Adjustment Notification
    def adjustment_user_email(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                               Dear {self.requester.name},<br><br>
                               Kindly note that your IT Helpdesk request has been assigned to {self.assigned_to.name}.
                               The IT Department has marked yor request's priority as {self.it_priority}.
                               Deadline for the ticket has been set to
                               {self.deadline + timedelta(minutes=180)}, Please be patient as
                                your issue is being sorted.
                               """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': self.requester.work_email, 'subject': 'IT Helpdesk Request Assigned',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def adjustment_user_email_out_source(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                               Dear {self.requester.name},<br><br>
                               Kindly note that {self.assigned_to.name}, assigned to your IT helpdesk request has 
                               identified that the service or product will be outsourced. Deadline has been adjusted to 
                               {self.deadline + timedelta(minutes=180)}. Please be patient as
                                your issue is being sorted.
                               """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': self.requester.work_email, 'subject': 'IT Helpdesk Request Assigned',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    @api.returns('self')
    def _default_stage(self):
        return self.env['helpdesk.stage'].search([], limit=1)

    # field itself
    stage_id = fields.Many2one('helpdesk.stage', string='Stage', ondelete='restrict', tracking=True,
                               group_expand='_read_group_stage_ids', default=_default_stage, copy=False)

    stage_id_view = fields.Char(string='Stages Name', related='stage_id.name')

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """ Read group customization in order to display all the stages in the
            kanban view, even if they are empty
        """
        stage_ids = stages._search([], order=order, access_rights_uid=SUPERUSER_ID)
        return stages.browse(stage_ids)

    def start_request(self):
        self.write({'state': 'root_cause'})
        self.start_time = fields.Datetime.now()
        stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Root Cause Analysis')])
        self.stage_id = stages_id.id

    def action_submit(self):
        self.request_date = datetime.now()
        self.ticket_number = self.env['ir.sequence'].next_by_code('helpdesk.number')
        pending_tickets = self.env['helpdesk.ticket'].search([
            ('requester', '=', self.requester.id),
            ('state', '=', 'pending_user')])
        if pending_tickets:
            raise ValidationError("You have a ticket that is pending your approval. Please approve the request before "
                                  "raising a new request.")
        else:
            self.write({'state': 'p_assign'})
            stages_id = self.env['helpdesk.stage'].search([('name', '=', 'Pending Assign')])
            self.stage_id = stages_id.id
            template = self.env.ref('help-desk.help_desk')
            if template:
                email_body = f"""
                   Dear IT Department,<br><br>
                   Kindly note that {self.requester.name} has submitted a help desk ticket.<br>
                   Details:
                   Case Category : {self.case_category}<br>
                   Case sub category: {self.case_sub_category.name}<br>
                   Priority : {self.priority}
                   <br>
                   Click the link below for more details:<br>
                   <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=helpdesk.ticket">Ticket Details</a><br><br>
                   Regards,<br>
                   {self.env.user.name}
                   """
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'itadmin@neiltd.com, info@neiltd.com',
                                'subject': 'IT Helpdesk Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                return {
                    'name': 'IT Helpdesk',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'kanban,tree,form',
                    'res_model': 'helpdesk.ticket',
                }

    def action_assign(self):
        return {
            'name': 'Assign Helpdesk',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.help_desk_wizard_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id
            }
        }

    def action_root_cause(self):
        return {
            'name': 'Root Cause Analysis',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.root_cause_action_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id

            }
        }

    def action_corrective_action(self):
        return {
            'name': 'corrective action',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.action_corrective_action_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id
            }
        }

    def action_pending_user(self):
        return {
            'name': 'pending user',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.action_pending_user_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id
            }
        }

    def action_hod_verification(self):
        return {
            'name': 'hod verification',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.hod_verification_action_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id
            }
        }

    def send_user_approval_request(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                                           Dear {self.requester.name},<br><br>
                                           Your helpdesk request solution has been sent to you for approval.<br>
                                           Please click on the link to approve or reject<br>.
                                           <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=helpdesk.ticket">
                       Ticket Details</a><br><br>
                                           Regards,<br>
                                           {self.env.user.name}
                                           """
            template.write({'email_to': self.requester.work_email,
                            'subject': 'Help Desk Ticket Solution Approval Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def send_hod_verification_request(self):
        template = self.env.ref('help-desk.help_desk')
        it_hod = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
        if template:
            email_body = f"""
                       Dear {it_hod.manager_id.name},<br><br>
                       Kindly note that {self.assigned_to.name} has resolved a helpdesk request of number 
                       {self.ticket_number} and has submitted it for your review.<br><br>
                       Click the link below to approve or reject the solution:<br>
                       <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=helpdesk.ticket">
                       Ticket Details</a><br><br>
                       Regards,<br>
                       """
            template.write({'email_to': it_hod.manager_id.work_email, 'subject': 'Help Desk Ticket Verification Required',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }

    def send_hod_approval_notification(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                       Dear {self.assigned_to.name},<br><br>
                       Your helpdesk solution of request number {self.ticket_number} has been approved by
                        the Head of Department.<br>
                       Regards,<br>
                       """
            template.write({'email_to': self.assigned_to.work_email, 'subject': 'Help Desk Ticket Approved',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }

    def send_hod_rejection_notification(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                       Dear {self.assigned_to.name},<br><br>
                       Your helpdesk solution of request number {self.ticket_number} has been rejected by
                        the Head of Department.<br>
                        Reason: {self.hod_reject}
                       Regards,<br>
                       """
            template.write({'email_to': self.assigned_to.work_email, 'subject': 'Help Desk Ticket Rejected',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }

    def send_user_rejection_notification(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                           Dear {self.assigned_to.name},<br><br>
                           Your helpdesk request solution has been rejected by the user.<br>
                           Reason: {self.user_reject} <br>
                           Please recheck the solution.
                           Regards,<br>
                           {self.env.user.name}
                           """
            template.write({'email_to': self.assigned_to.work_email, 'subject': 'Help Desk Ticket Solution Rejected',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'IT Helpdesk',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'helpdesk.ticket',
            }

    def action_corrective_analysis(self):
        return {
            'name': 'Corrective Analysis',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'help.desk.wizard',
            'view_id': self.env.ref('help-desk.corrective_analysis_action_form').id,
            'target': 'new',
            'context': {
                'help_desk': self.id
            }
        }

    def need_a_hand(self):
        if self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Request Assistance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'help.desk.wizard',
                'view_id': self.env.ref('help-desk.ask_for_a_hand').id,
                'target': 'new',
                'context': {
                    'help_desk': self.id
                }
            }

    def request_for_a_hand(self):
        template = self.env.ref('help-desk.help_desk')
        if template:
            email_body = f"""
                               Dear {self.assigned_to.name},<br><br>
                               Kindly note that IT Helpdesk of number {self.ticket_number} has been re-assigned to you.<br>
                               Click the link below for more details:<br>
                               <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=helpdesk.ticket">
                               Ticket Details</a><br><br>
                               Regards,<br>
                               {self.env.user.name}
                               """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': self.assigned_to.work_email, 'subject': 'Helpdesk Reassign',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def go_to_home(self):
        print(self.id)
        return {
            'name': 'IT Helpdesk',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'helpdesk.ticket',
        }
    # Computing time taken

    def compute_time_taken(self):
        if self.start_time:
            time_difference = (datetime.now() - self.start_time).total_seconds() / 3600.0
            self.time_taken = time_difference




class HelpdeskStatges(models.Model):
    _name = 'helpdesk.stage'
    _description = 'IT Helpdesk Stage'
    _order = 'sequence, id'

    name = fields.Char('Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=20)
    fold = fields.Boolean('Folded in Helpdesk Pipe')
    done = fields.Boolean('Request Done')


class CaseSubCategory(models.Model):
    _name = 'helpdesk.subcategory'
    _description = 'IT Helpdesk Case Subcategory'
    _order = 'id'
    _rec_name = 'name'

    name = fields.Char('Name', required=True)
    case_type = fields.Selection([
        ('hardware', 'Hardware'),
        ('software', 'Software'),
        ('internet_network', 'Internet and Network'),
        ('odoo', 'Odoo'),
        ('printing', 'Printing'),
        ('outlook', 'Outlook'),
        ('sharepoint', 'Sharepoint')
    ], string="Case Type", readonly=False)
