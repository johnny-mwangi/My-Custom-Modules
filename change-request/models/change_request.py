from odoo.exceptions import ValidationError
from datetime import datetime

from odoo import api, fields, models, http


class ChangeRequest(models.Model):
    _name = "change.request"
    _description = 'Change Request App'
    _rec_name = 'document_name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    document_name = fields.Char(string='Document Name', readonly=True, required=True)
    document_no = fields.Char(string='Document No', readonly=True, required=True)
    revision = fields.Char(string='Revision Status', readonly=True)
    details = fields.Text(string='Document Details', readonly=True)

    filter = fields.Char('Filter')

    # Requester details
    employee = fields.Many2one('hr.employee', string='Employee Name')
    manager_email = fields.Char('Manager', related='employee.parent_id.work_email')
    head_of_dep = fields.Many2one('res.users', string='To Approve')
    department = fields.Many2one('hr.department', string='Department',  related='employee.department_id')
    date = fields.Date('Date', readonly=True, default=lambda self: fields.Date.today())

    #Request Details
    request_rev_status = fields.Char(string='Requested revision Status')
    change_imp = fields.Selection([('online', 'Online'), ('manual', 'Manual')], string='Change Implementation')
    change_description = fields.Text(string='Description of Change',)
    justification = fields.Text(string='Justification of Request For Change')
    form_attachment = fields.Binary(string='Attachments(If form is not online)', readonly=True)

    hod_comments = fields.Text('HOD Comments', readonly=True, tracking=True)
    date_hod = fields.Date('HOD Approval Date', readonly=True)
    date_qms = fields.Date('QHSE Approval Date', readonly=True)
    qms_comments = fields.Text('QHSE Comments', readonly=True, tracking=True)
    link = fields.Char('Document_link', readonly=True)
    IT = fields.Text('IT Feedback', readonly=True, tracking=True)
    it_doc = fields.Binary('IT Attach', readonly=False)
    state = fields.Selection([('new', 'New'), ('hod', 'Pending HOD Approval'), ('IT', 'IT Approval'),
                              ('qc', 'Pending QHSE Approval'), ('approved', 'Approved'), ('reject', 'Terminated')],
                             default='new', tracking=True)
    # Emails

    def send_email_hod(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = self.manager_email,
        email_body = f'Dear {self.employee.parent_id.name},<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent to you for review.<br>' \
                     f'Please click the link below to Approve or Reject the request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.employee.name}'
        template.write({'email_to': self.manager_email, 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_hod_bak(self):
        print('Sending Mail')
        template = self.env.ref('change-request.mail_template')
        recipient_email = self.manager_email,
        email_body = f'Dear {self.employee.parent_id.name},<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent back to you for review. Kindly make changes as indicated in the comments<br> ' \
                     f'Comments: {self.hod_comments}.<br>' \
                     f'Please click the link below to Approve the updated request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.employee.name}'
        template.write({'email_to': self.manager_email, 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_hod_bak_qc(self):
        print('QC send Back')
        template = self.env.ref('change-request.mail_template')
        recipient_email = self.manager_email,
        email_body = f'Dear {self.employee.parent_id.name},<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent back to you for review. Kindly make changes<br> ' \
                     f'comments: {self.qms_comments}.<br>' \
                     f'Please click the link below to Approve the updated request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.employee.name}'
        template.write({'email_to': self.manager_email, 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_qms(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = 'ims@neiltd.com',
        email_body = f'Dear QHSE,<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent to you for review.<br>' \
                     f'Please click the link below to Approve or Reject the request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.head_of_dep.name}'
        template.write({'email_to': 'ims@neiltd.com', 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_it(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = 'info@neiltd.com',
        email_body = f'Dear IT Team,<br>' \
                     f'Kindly note that there is Change Request raised by {self.employee.name} ' \
                     f'The request has created a record in IT Project management App.<br>' \
                     f'Kindly assign the project and set the timeline<br>' \
                     f'Click the link below to Approve or Reject the request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.head_of_dep.name}'
        template.write({'email_to': 'info@neiltd.com,itadmin@neiltd.com', 'subject': f'Change Request Raisd- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_it_back(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = 'info@neiltd.com,marketing@neiltd.com',
        email_body = f'Dear IT Team,<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent back to you for review. Kindly make changes as noted in the comment<br> ' \
                     f'comments: {self.qms_comments}.<br>' \
                     f'Click the link below to Approve or Reject the request' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> {self.head_of_dep.name}'
        template.write({'email_to': 'info@neiltd.com,itadmin@neiltd.com', 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_qms_it(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = 'ims@neiltd.com',
        email_body = f'Dear QHSE,<br>' \
                     f'Kindly note that a Change Request raised by {self.employee.name} ' \
                     f'has been sent to you for review.<br>' \
                     f'The IT team has  posted the document link below.<br> ' \
                     f'{self.link} <br>' \
                     f'Click the link below to Approve or Reject.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards<br> Nationwide IT'
        template.write({'email_to': 'ims@neiltd.com', 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_reject(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = self.employee.work_email,
        email_body = f'Dear {self.employee.name} ,<br>' \
                     f'Kindly note that the Change Request you raised ' \
                     f'has been terminated.<br>' \
                     f'Click the link below for more details' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards'
        template.write({'email_to': self.employee.work_email, 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def send_email_fully_approved(self):
        template = self.env.ref('change-request.mail_template')
        recipient_email = self.employee.work_email,
        email_body = f'Dear {self.employee.name} ,<br>' \
                     f'Kindly note that the Change Request you raised ' \
                     f'has been fully approved.<br> The changes requested have been implemented.' \
                     f'Click the link below for more details' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=change.request' \
                     f'<br>Kind regards'
        template.write({'email_to': self.employee.work_email, 'subject': f'Change Request Raised- {self.id}',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'Change Request Raised- {self.id}')

    def submit_request(self):
        self.state = 'hod'
        self.send_email_hod()
        item = self.env['create.document'].search([('document_name', '=', self.document_name), ('state', '=', 'save')])
        if item:
            self.env['change.history'].create({
                'change_hist': item.id,
                'document_name': item.document_name,
                'document_no': item.document_no,
                'revision': item.revision,
                'date_requested': fields.Date.today(),
                'employee': self.employee.name,
                'department': self.department.name,
                'change_des': self.change_description,
                'just': self.justification,
                'document': self.form_attachment,
                'state': 'new',
            })
        else:
            raise ValidationError('The document needs to be added first')

    def approve_request(self):
        print(self.manager_email)
        type_obj = self.env['qms']
        types = type_obj.search([('user', '=', self.env.uid)])
        if types and self.state == 'qc':
            if self.change_imp == 'manual':
                test_view = self.env.ref('change-request.qc_approval_comments')
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'QC Comments',
                    'res_model': 'change.comments',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': test_view.id,
                    'context': {
                        'change_req_id': self.id,
                    },
                }
            else:
                test_view = self.env.ref('change-request.qc_approval_comments_one')
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'QHSE Comments',
                    'res_model': 'change.comments',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': test_view.id,
                    'context': {
                        'change_req_id': self.id,
                    },
                }
        elif self.env.user.name == self.head_of_dep.name and self.state == 'hod':
            test_view = self.env.ref('change-request.hod_approval_comments')
            return {
                'type': 'ir.actions.act_window',
                'name': 'HOD Comments',
                'res_model': 'change.comments',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'change_req_id': self.id,
                },
            }
        elif self.env.user.login == 'info@neiltd.com' and self.state == 'IT':
            test_view = self.env.ref('change-request.IT_team_feedback')
            return {
                'type': 'ir.actions.act_window',
                'name': 'IT Team Feedback',
                'res_model': 'change.comments',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'change_req_id': self.id,
                },
            }
        else:
            raise ValidationError('You can not perform this action.')

    # make fields required.from
    @api.constrains('state')
    def _check_fields_not_blank(self):
        for record in self:
            if record.state == 'hod' and not all(
                    [record.employee, record.head_of_dep, record.request_rev_status, record.change_imp,
                     record.change_description, record.justification]):
                raise ValidationError("Please fill in all required fields.")

    def create_project(self):
        for item in self:
            self.env['it.project'].create({
                'project_name': item.document_name,
                'process_owner': item.employee.id,
                'description': item.change_description,
            })


class CreateDocument(models.Model):
    _name = "create.document"
    _description = 'Create App Document'
    _rec_name = 'document_name'

    document_name = fields.Char(string='Document Name', required=True)
    document_no = fields.Char(string='Document No', required=True)
    revision = fields.Char(string='Revision Status', default='00')
    attachments = fields.Binary(string='Attachments', attachments=True, required=True)
    details = fields.Text('Document Details')
    created = fields.Many2one('hr.employee', string='Created By', required=True)
    change_history = fields.One2many('change.history', 'change_hist', string='Change History')
    state = fields.Selection([('new', 'New'), ('save', 'Save')], default='new')
    counter = fields.Integer(compute='_get_purchase_order_count', default=0)

    def increment_revision(self):
        current_revision = self.revision
        new_revision = int(current_revision) + 1
        self.revision = '{:02d}'.format(new_revision)
        return True

    def _get_purchase_order_count(self):
        for po in self:
            po_ids = self.env['change.history'].search([('document_name', '=', po.document_name),
                                                        ('state', '=', 'on_going')])
            po.counter = len(po_ids)

    def add_doc(self):
        type_obj = self.env['qms']
        types = type_obj.search([('user', '=', self.env.uid)])
        if self.env.user == types.user and self.created.name == types.employee.name:
            # self.state = 'save'
            self.write({'state': 'save'})
        else:
            raise ValidationError('Not allowed to add document')

    @api.depends('change_history.state')
    def add_document(self):
        for document in self:
            if any(item.state == 'new' or item.state == 'it' or item.state == 'qcy' for item in document.change_history):
                raise ValidationError('Please note that you can not raise a change '
                                      'request because there is an ongoing change')
            else:
                open = self.env['change.request'].search([('document_name', '=', self.document_name),
                                                          ('state', '=', 'new')], limit=1)
                if open:
                    self.ensure_one()
                    return {
                        'name': 'Change Request',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'change.request',
                        'res_id': open.id,
                        'target': 'new',

                    }
                else:
                    for doc_change in self:
                        doc_vals = {
                            'document_name': doc_change.document_name,
                            'document_no': doc_change.document_no,
                            'revision': doc_change.revision,
                            'details': doc_change.details,
                            'filter': doc_change.id,
                            'request_rev_status': doc_change.revision,
                        }
                        new_change_request = self.env['change.request'].create(doc_vals)
                        self.ensure_one()
                        return {
                            'name': 'Change Request',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'form',
                            'res_model': 'change.request',
                            'res_id': new_change_request.id,
                            'target': 'new',
                        }


# history View
class ChangeHistory(models.Model):
    _name = "change.history"
    _description = 'View Change History'
    _rec_name = 'document_name'

    document_name = fields.Char(string='Document Name')
    document_no = fields.Char(string='Document No')
    revision = fields.Char(string='Revision Status')
    date_requested = fields.Date(string='Requested Date')
    state = fields.Selection([('new', 'Pending HOD Approval'), ('hod', 'H.O.D Approval'), ('it', 'In IT Process'),
                              ('qcy', 'Pending QHSE'),
                              ('on_going', 'Approved'), ('rejected', 'Terminated')], default='new')
    employee = fields.Char(string='Employee Name')
    department = fields.Char(string='Department')
    change_des = fields.Text(string ='Description Of Change')
    just = fields.Text(string='Justification of Request')
    hod_comments = fields.Char(string='HOD Comments')
    qms_comments = fields.Char(string='QSHE Comments')
    document = fields.Binary('Attachments')
    change_hist = fields.Many2one('create.document', string='Change History')
    counter = fields.Integer(compute='_get_purchase_order_count')
    hod_date = fields.Date('HOD Approved On')
    qc_date = fields.Date('QHSE Approved On')
    link = fields.Char('Document_link')
    IT = fields.Text('IT Feedback')
    it_doc = fields.Binary('Attach Document',readonly=True)
    change_imp = fields.Selection([('online', 'Online'), ('manual', 'Manual')], string='Change Implementation')

    def _get_purchase_order_count(self):
        for po in self:
            po_ids = self.search([('document_name', '=', po.document_name)])
            po.counter = len(po_ids)

# Add QMS


class QmsAdmin(models.Model):
    _name = "qms"
    _description = 'QHSE Admin'

    user = fields.Many2one('res.users', String='User Account')
    employee = fields.Many2one('hr.employee', string='Employee name')
    dept = fields.Many2one('hr.department', string='Department',  related='employee.department_id', readonly=True)
