from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class GraphicDesign(models.Model):
    _name = "graphic.design"
    _description = 'Graphic Design Main Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'requestor'

    requestor = fields.Many2one('hr.employee', string='Requestor', required=True)
    request_details = fields.Text(string='Request Details')
    medium = fields.Selection([('fb', 'Facebook'), ('whatsapp', 'Whatsapp'), ('inst', 'Instagram'),
                               ('linked', 'LinkedIn'), ('website', 'Website'), ('others', 'Others')], string='Medium')
    describe = fields.Char(string='Describe Medium', tracking=True)
    proposed_deadline = fields.Date(string='Proposed Deadline')
    request_date = fields.Date('Request Date', default=lambda self: fields.Date.today(), readonly=True)
    assigned_to = fields.Many2one('hr.employee', string='Assigned To', readonly=True)
    assigned_on = fields.Datetime('Assigned on', readonly=True, tracking=True)
    set_deadline = fields.Date('Deadline', readonly=True)
    priority = fields.Selection([('high', 'High Priority'), ('medium', 'Medium'),
                                 ('low', 'Low Priority')],
                                string='Project Priority', readonly=True)
    state = fields.Selection([('new', 'New'), ('p_assign', 'Pending Assignment'), ('assigned', 'Assigned'),
                              ('in_progress', 'In Progress'), ('approval', 'Pending Approval'),
                              ('client_approval', 'Client Approval'), ('done', 'Done')]
                             , default='new', string='Status', tracking=True)
    hod_approval = fields.Text(string='HOD Comments', readonly=True)
    client_approval = fields.Text(string='Client Comments', readonly=True)
    sequence = fields.Char(string='Graphic No', readonly=True, copy=False)
    image = fields.Binary(string='Image', attachment=True, store=True)
    attachment = fields.Binary(string='Attachment')
    start_date = fields.Date(string='Start Date', readonly=True, tracking=True)
    completion_date = fields.Date(string='Completion Date', readonly=True)
    delay_time = fields.Float(string='Delay Time(Hrs)', compute='timer_check', readonly=True)

    # @api.model
    # def create(self, vals):
    #     if vals.get('sequence') is None:
    #         vals['sequence'] = self.env['ir.sequence'].next_by_code('graphic.main')
    #     return super(GraphicDesign, self).create(vals)

    @api.depends('set_deadline', 'completion_date')
    def timer_check(self):
        for record in self:
            if record.completion_date and record.set_deadline:
                time_difference = (record.completion_date - record.set_deadline).total_seconds() / 3600.0
                record.delay_time = time_difference
            else:
                record.delay_time = 0.0

    def action_start(self):
        self.state = 'in_progress'
        self.start_date = fields.Date.today()

    def assign_design(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'rakhi@neiltd.com':
            return {
                'name': 'Assign Task',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'graphics.approvals',
                'target': 'new',
                'view_id': self.env.ref('graphic-design.assigning_design_form').id,
                'context': {
                    'graphic_id': self.id,
                },
            }
        else:
            raise ValidationError('Not allowed')

    def approve_task(self):

        return {
            'name': 'Task Approval',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'graphics.approvals',
            'target': 'new',
            'view_id': self.env.ref('graphic-design.action_approve_task').id,
            'context': {
                'graphic_id': self.id,
            },
        }

    def approve_task_hod(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Task Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'graphics.approvals',
                'target': 'new',
                'view_id': self.env.ref('graphic-design.action_approve_task').id,
                'context': {
                    'graphic_id': self.id,
                },
            }
        else:
            raise ValidationError('Not allowed')

    def assign_email(self):
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.assigned_to.name},<br>' \
                     f'Kindly note that a graphic design task of number {self.sequence}, ' \
                     f'requested by {self.requestor.name}.<br>' \
                     f'Has been assigned to you<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>HOD'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'Graphic Design Task Assigned To You',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Task Assigned To You')

    def action_approval_request(self):
        self.state = 'approval'
        self.completion_date = fields.Date.today()
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.assigned_to.parent_id.name},<br>' \
                     f'Kindly note that a graphic design task of number {self.sequence}, ' \
                     f'requested by {self.requestor.name}.<br>' \
                     f'Has been sent to you for approval<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.assigned_to.name}'
        template.write({'email_to': self.assigned_to.parent_id.work_email,
                        'subject': f'Graphic Design Approval Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Approval Request')

    def action_submit(self):
        self.sequence = self.env['ir.sequence'].next_by_code('graphic.main')
        self.state = 'p_assign'
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear Team,<br>' \
                     f'Kindly note that a graphic design request of number {self.sequence}, ' \
                     f'has been requested by {self.requestor.name}.<br>' \
                     f'with a proposed deadline of {self.proposed_deadline}<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.requestor.name}'
        template.write({'email_to': 'graphicdesign.neiltd@outlook.com, rakhi@neiltd.com',
                        'subject': f'Graphic Design Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design  Request')

    def client_approval_email(self):
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.requestor.name},<br>' \
                     f'Kindly note that your graphic design task of number {self.sequence}, ' \
                     f'has been completed and has been sent to you for review.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.assigned_to.parent_id.name}'
        template.write({'email_to': self.requestor.work_email,
                        'subject': f'Graphic Design Review',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Review')

    def client_approve(self):
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.assigned_to.name},<br>' \
                     f'Kindly note that your graphic design task of number {self.sequence}, ' \
                     f'has been completed and has been reviewed by the client and is approved.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.requestor.name}'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'Graphic Design Review',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Review')

    def hod_decline(self):
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.assigned_to.name},<br>' \
                     f'Kindly note that your graphic design task of number {self.sequence}, ' \
                     f'has been completed and has been reviewed by HOD and is declined. ' \
                     f'Kindly make the stated adjustments.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.assigned_to.parent_id.name}'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'Graphic Design Review',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Review')

    def client_decline(self):
        template = self.env.ref('graphic-design.graphic_design_email_template')
        email_body = f'Dear {self.assigned_to.name},<br>' \
                     f'Kindly note that your graphic design task of number {self.sequence}, ' \
                     f'has been completed and has been reviewed by the client and is declined. ' \
                     f'Kindly make the stated adjustments.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}' \
                     f'&amp;view_type=form&amp;model=graphic.design <br>' \
                     f'<br>Regards,' \
                     f'<br>{self.requestor.parent_id.name}'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'Graphic Design Review',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Graphic Design Review')
