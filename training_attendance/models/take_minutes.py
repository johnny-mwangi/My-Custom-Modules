from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class MinutesModel(models.Model):
    _name = "minutes"
    _description = 'Minutes Of The Meeting Model'
    _order = "id desc"
    _rec_name = 'title'

    members_present = fields.One2many('members.present', 'training_id', string='Members Present', readonly=True)
    mint_number = fields.Char(string='Minute Number', readonly=True)
    notorious = fields.Many2many('members.absent', string='Members Absent Without Apology',
                                 domain="[('connector', '=', id)]")
    absent_with_apology = fields.Many2many('training.sign', string='Members Absent With Apology',
                                           domain="[('signature', '=', False),"
                                                  "('signature_id', '=', main_model_id)]")
    agenda = fields.One2many('meeting.agenda', 'minutes_id', string='Agenda')
    venue = fields.Many2one('training.place', string='Venue', readonly=True)
    held_time = fields.Datetime(string='Time', readonly=True)
    main_model_id = fields.Many2one('training.attendance', string='Main Connection')
    title = fields.Char(string='Subject')
    prepared = fields.Many2one('hr.employee', string='Prepared By')
    prepared_on = fields.Date(string='Date', default=lambda self: fields.Date.today())
    prepare_sign = fields.Binary(string='Signature')
    reviewed_by = fields.Many2one('hr.employee', string='Reviewed By')
    reviewed_on = fields.Date(string='Date', readonly=True)
    reviewer_sign = fields.Binary(string='Signature', readonly=True)
    approved_by = fields.Many2one('hr.employee', string='Approved By')
    approved_on = fields.Date(string='Date', readonly=True)
    approve_sign = fields.Binary(string='Signature', readonly=True)
    state = fields.Selection([('new', 'New'), ('review', 'Pending Review'), ('approval', 'Pending Approval'),
                              ('approved', 'Approved')], string='State', default='new')
    status = fields.Selection([('new', 'New'), ('done', 'Done')], string='Deliberation State')
    review_remarks = fields.Text(string='Review Remarks', readonly=True)
    approval_remarks = fields.Text(string='Approval Remarks', readonly=True)

    def action_initiate_review(self):
        if self.approved_by and self.reviewed_by:
            token_number = self.main_model_id
            self.write({'state': 'review'})
            template = self.env.ref('training_attendance.mail_template_training')
            email_body = f'To {self.reviewed_by.name} ,<br>' \
                         f'kindly review minutes of {self.title} meeting <br>' \
                         f'Use  {token_number.random_number} token number to access the minutes,' \
                         f' item number is {token_number.training_number} <br>'
            template.write({'email_from': 'info@neiltd.com', 'email_to': self.reviewed_by.work_email,
                            'subject': f'Review Minutes Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            for each in self.agenda.deliberation_ids:
                each.deliberation_state = 'done'
        else:
            raise ValidationError('Please indicate who will be approving and reviewing')

    def action_initiate_approval(self):
        return {
            'name': 'Review Minutes',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'pop.sign',
            'view_id': self.env.ref('training_attendance.review_po_up').id,
            'target': 'new',
            'context': {
                'minutes_id': self.id,
            },
        }

    def approve(self):
        return {
            'name': 'Review Minutes',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'pop.sign',
            'view_id': self.env.ref('training_attendance.approve_pop_up').id,
            'target': 'new',
            'context': {
                'minutes_id': self.id,
            },
        }

    def review_effect(self):
        token_number = self.main_model_id
        template = self.env.ref('training_attendance.mail_template_training')
        email_body = f'To {self.approved_by.name} ,<br>' \
                     f'You are kindly requested to review and approve minutes of {self.title} meeting ' \
                     f'number {token_number.training_number} .<br>' \
                     f'use {token_number.random_number} to access the minutes of meeting'
        template.write({'email_from': 'info@neiltd.com', 'email_to': self.approved_by.work_email,
                        'subject': f'Review Minutes Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def reject_effect(self):
        template = self.env.ref('training_attendance.mail_template_training')
        email_body = f'To {self.prepared.name} ,<br>' \
                     f'Kindly note that  minutes of {self.title} meeting has been rejected by {self.reviewed_by.name}.<br>' \
                     f'Remarks: {self.review_remarks}. <br>'
        template.write({'email_from': 'info@neiltd.com', 'email_to': self.approved_by.work_email,
                        'subject': f'Minutes Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        for each in self.agenda.deliberation_ids:
            each.deliberation_state = 'new'

    def rejection_effect_approval(self):
        template = self.env.ref('training_attendance.mail_template_training')
        email_body = f'To {self.prepared.name} ,<br>' \
                     f'Kindly note that  minutes of {self.title} meeting has been rejected by {self.approved_by.name}.<br>' \
                     f'Remarks: {self.approval_remarks}. <br>'
        template.write({'email_from': 'info@neiltd.com', 'email_to': self.approved_by.work_email,
                        'subject': f'Minutes Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        for each in self.agenda.deliberation_ids:
            each.deliberation_state = 'new'

    @api.model
    def create(self, vals):
        if vals.get('mint_number') is None:
            vals['mint_number'] = self.env['ir.sequence'].next_by_code('minute.number')
        return super(MinutesModel, self).create(vals)

    def previous_meeting(self):
        return {
            'name': 'Minutes Of Meeting',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban',
            'res_model': 'training.attendance',
            'domain': [('type', '=', 'meeting')],
            'view_id': self.env.ref('training_attendance.training_attendance_kanban_view_for_minutes').id,
            'context': {
                'relation_id': self.id,
            },
        }

    def action_cant_add_deliberation(self):
        if any(state.status == 'new' for state in self.agenda):
            print('This is still open')
        else:
            self.status = 'done'


class MeetingAgendas(models.Model):
    _name = 'meeting.agenda'
    _description = 'Meeting Agenda'

    agenda = fields.Char(string='Agenda')
    previous = fields.Char(string='Prev', readonly=True)
    deliberation = fields.Text(string='Deliberation')
    action = fields.Text(string='Action Taken')
    responsible = fields.Many2many('hr.employee', string='Responsible')
    deadline = fields.Date(string='Deadline')
    state = fields.Selection([('open', 'Open'), ('in_progress', 'In Progress'), ('closed', 'Closed')], string='Status',
                             default='open')
    minutes_id = fields.Many2one('minutes', string='Meeting Id')
    deliberation_ids = fields.One2many('agenda.deliberation', 'deliberation_ids', string='Agenda Deliberations')
    status = fields.Selection([('new', 'New'), ('done', 'Done')], string='Deliberation State')
    parent_status = fields.Selection(
        related='minutes_id.state',
        string='Parent State',
        readonly=True
    )

    def check_a_done_agenda(self):
        self.write({'state': 'closed'})

    def add_deliberation(self):
        return {
            'name': 'Minutes Of Meeting',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'meeting.agenda',
            'view_id': self.env.ref('training_attendance.agenda_deliberation_form').id,
            'res_id': self.id,
            'target': 'new',
        }

    def action_confirm_deliberation(self):
        self.status = 'done'
        self.minutes_id.action_cant_add_deliberation()


class AngendaDeliberations(models.Model):
    _name = 'agenda.deliberation'
    _description = 'Agenda Deliberations'
    _rec_name = 'state'

    deliberation = fields.Text(string='Deliberation')
    action = fields.Text(string='Proposed Action')
    responsible = fields.Many2many('hr.employee', string='Responsible')
    deadline = fields.Date(string='Deadline')
    approval_remarks = fields.Text(string='Approval Comments')
    state = fields.Selection([('open', 'Open'), ('in_progress', 'In Progress'),
                              ('on_hold', 'On Hold'), ('closed', 'Closed')], string='Status',
                             default='open')
    deliberation_ids = fields.Many2one('meeting.agenda', string='Parent Agenda')
    deliberation_state = fields.Selection([('new', 'New'), ('done', 'Done')], default='new', sring='Deliberation state')

    def delete_the_record(self):
        for record in self:
            if record.deliberation_ids.previous:
                raise ValidationError('You can not delete an agenda deliberation from previous meeting')
        return super(AngendaDeliberations, self).unlink()
