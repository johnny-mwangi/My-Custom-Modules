from odoo.exceptions import ValidationError
# from .petty import send_email

from odoo import api, fields, models, http


class ApprovalComments(models.TransientModel):
    _name = 'change.comments'
    _description = 'Change Request Approval Comments Transient'

    qms = fields.Many2one('hr.employee', string="Name", create=False)
    hod_comments = fields.Text(string='HOD Comments')
    qc_comments = fields.Text(string='QHSE Comments')
    feedback = fields.Text(string='IT Feedback')
    link = fields.Char('Document Link')
    form_attachment = fields.Binary(string='Attachments(If form is not online)')
    it_doc = fields.Binary('Attach Document')

    def it_change_approve(self):
        print('IT')
        item_id = self.env.context.get('change_req_id')
        in_it = self.env['change.request'].browse(item_id)
        in_it.state = 'qc'
        in_it.link = self.link
        in_it.IT = self.feedback
        in_it.send_email_qms_it()
        in_it.it_doc = self.it_doc
        item_id = self.env.context.get('change_req_id')
        main = self.env['change.request'].browse(item_id)
        req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
        if req_change:
            item = self.env['change.history'].search(
                [('document_no', '=', req_change.document_no), ('state', '=', 'it')])
            item.IT = self.feedback
            item.state = 'qcy'
            item.it_doc = self.it_doc
            print(item.state)

    def hod_change_approve(self):
        item_id = self.env.context.get('change_req_id')
        req_change = self.env['change.request'].browse(item_id)

        if req_change.change_imp == 'online':
            req_change.state = 'IT'
            req_change.date_hod = fields.Date.today()
            req_change.hod_comments = self.hod_comments
            req_change.send_email_it()
            # req_change.create_project()
            item_id = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_id)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'new')])
                item.hod_comments = self.hod_comments
                item.hod_date = fields.Date.today()
                item.state = 'it'
        else:
            req_change.state = 'qc'
            req_change.send_email_qms()
            req_change.date_hod = fields.Date.today()
            req_change.hod_comments = self.hod_comments
            item_id = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_id)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'new')])
                item.hod_comments = self.hod_comments
                item.hod_date = fields.Date.today()
                item.state = 'qcy'

    def qc_approve(self):
        item_id = self.env.context.get('change_req_id')
        req_change = self.env['change.request'].browse(item_id)
        req_change.send_email_fully_approved()
        type_obj = self.env['qms']
        types = type_obj.search([('user', '=', self.env.uid)])
        if self.qms.name == types.employee.name:
            req_change.state = 'approved'
            req_change.form_attachment = self.form_attachment
            req_change.date_qms = fields.Date.today()
            req_change.qms_comments = self.qc_comments
            item_id = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_id)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                req_change.increment_revision()
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'qcy')])
                item.state = 'on_going'
                item.qms_comments = self.qc_comments
                item.qc_date = fields.Date.today()
                item.document = self.form_attachment
                print(item.state)
        else:
            raise ValidationError('Something went wrong')

    def more_update(self):
        item_id = self.env.context.get('change_req_id')
        req_change = self.env['change.request'].browse(item_id)
        type_obj = self.env['qms']
        types = type_obj.search([('user', '=', self.env.uid)])
        if req_change.state == 'IT' and self.env.user.login == 'info@neiltd.com':
            req_change.state = 'hod'
            req_change.send_email_hod_bak()
            req_change.IT = self.feedback
            item_idy = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_idy)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'it')])
                if item:
                    item.state = 'new'
                    item.IT = self.feedback
                    item.it_doc = self.it_doc
                    item.link = self.link
                else:
                    raise ValidationError('something went wrong')
        elif req_change.state == 'qc' and types.employee.name == self.qms.name:
            if req_change.change_imp == 'online':
                req_change.state = 'IT'
                req_change.send_email_it_back()
                req_change.date_qms = fields.Date.today()
                req_change.qms_comments = self.qc_comments
                item_idy = self.env.context.get('change_req_id')
                main = self.env['change.request'].browse(item_idy)
                req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
                if req_change:
                    item = self.env['change.history'].search(
                        [('document_no', '=', req_change.document_no), ('state', '=', 'qcy')])
                    if item:
                        item.state = 'it'
                        item.qc_date = fields.Date.today()
                        item.qms_comments = self.qc_comments
                    else:
                        raise ValidationError('Something went wrong')
            else:
                req_change.state = 'hod'
                req_change.date_qms = fields.Date.today()
                req_change.qms_comments = self.qc_comments
                req_change.send_email_hod_bak_qc()
                item_idy = self.env.context.get('change_req_id')
                main = self.env['change.request'].browse(item_idy)
                req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
                if req_change:
                    item = self.env['change.history'].search(
                        [('document_no', '=', req_change.document_no), ('state', '=', 'qcy')])
                    if item:
                        item.state = 'new'
                        item.qc_date = fields.Date.today()
                        item.qms_comments = self.qc_comments
                    else:
                        raise ValidationError('Something went wrong')
        else:
            raise ValidationError('Something Went Wrong')


    def reject(self):
        item_id = self.env.context.get('change_req_id')
        req_change = self.env['change.request'].browse(item_id)
        type_obj = self.env['qms']
        types = type_obj.search([('user', '=', self.env.uid)])
        if req_change.head_of_dep == self.env.user and req_change.state == 'hod':
            req_change.state = 'reject'
            req_change.send_email_reject()
            req_change.date_hod = fields.Date.today()
            req_change.hod_comments = self.hod_comments
            item_idy = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_idy)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'new')])
                if item:
                    item.state = 'rejected'
                    item.hod_date = fields.Date.today()
                    item.hod_comments = self.hod_comments
                else:
                    raise ValidationError('Something went wrong')
        elif req_change.state == 'qc' and types.employee.name == self.qms.name:
            req_change.state = 'reject'
            req_change.send_email_reject()
            req_change.date_qms = fields.Date.today()
            req_change.qms_comments = self.qc_comments
            item_idy = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_idy)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'qcy')])
                if item:
                    print(item.document_name)
                    item.state = 'rejected'
                    item.qc_date = fields.Date.today()
                    item.qms_comments = self.qc_comments
                else:
                    raise ValidationError('Something went wrong')
        elif req_change.state == 'IT' and self.env.user.login == 'info@neiltd.com':
            req_change.state = 'reject'
            req_change.send_email_reject()
            req_change.link = self.link
            # req_change.feedback = self.feedback
            item_idy = self.env.context.get('change_req_id')
            main = self.env['change.request'].browse(item_idy)
            req_change = self.env['create.document'].search([('document_no', '=', main.document_no)])
            if req_change:
                item = self.env['change.history'].search(
                    [('document_no', '=', req_change.document_no), ('state', '=', 'it')])
                item.state = 'rejected'

        else:
            raise ValidationError('Something went wrong')
