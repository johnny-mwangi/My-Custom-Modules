from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
import random


class MainTrainingModel(models.Model):
    _name = "training.attendance"
    _description = 'Training Attendance Main Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "id desc"
    _rec_name = 'subject'

    trainer = fields.Many2one('hr.employee', string='Trainer Name', tracking=True)
    created_by = fields.Many2one('hr.employee', string='Created By', tracking=True, required=True)
    training_number = fields.Char(string='Training Number', readonly=True)
    external_trainer = fields.Char(string='Trainer Name', tracking=True)
    subject = fields.Char(string='Training/Meeting Subject')
    participants = fields.Many2many('hr.employee', string='Participants')
    place = fields.Many2one('training.place', string='Place Of Training/Meeting')
    start_time = fields.Datetime(string='Start Time', required=True)
    end_time = fields.Datetime(string='End Time', required=True)
    signed_trainee = fields.One2many('training.sign', 'signature_id', string='Signed Trainings', readonly=False)
    state = fields.Selection([('new', 'New'), ('open', 'Open'), ('closed', 'Closed'),
                              ('cancel', 'Cancelled')],
                             default='new', string='Training State', tracking=True)
    type = fields.Selection([('internal', 'Internal Training'), ('external', 'External Training'),
                             ('meeting', 'Meeting')], required=True, tracking=True)
    connector = fields.One2many('minutes', 'main_model_id', string='Minutes')
    trainer_signature = fields.Binary(string="Trainer Signature", readonly=True)
    hours = fields.Float(string='Time Taken')
    random_number = fields.Integer(string='Security Number', readonly=True)
    token_state = fields.Char(string='state')

    @api.model
    def create(self, vals):
        if vals.get('training_number') is None:
            vals['training_number'] = self.env['ir.sequence'].next_by_code('attendance.training')
            vals['random_number'] = random.randint(10000, 99999)
        return super(MainTrainingModel, self).create(vals)

    def confirm_meeting(self):
        self.write({'token_state': 'Done'})
        token_email = self.env['token.number'].create({
            'created_by': self.created_by.id,
            'random_number': self.random_number,
        })
        token_email.confirm_meeting()
        self.invite_employees_to_training()

    def take_attendance(self):
        return {
            'name': 'Token Pop Up',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'pop.sign',
            'view_id': self.env.ref('training_attendance.take_signatures_attendance').id,
            'target': 'new',
            'context': {
                'meeting_id': self.id,
            },
        }

    def take_attendance_effect(self):
        print(self.id)
        self.ensure_one()

    # Calculate time taken
    @api.depends('start_time', 'end_time')
    @api.onchange('start_time', 'end_time')
    def time_taken(self):
        if self.start_time and self.end_time:
            time = (self.end_time - self.start_time).total_seconds() / 3600.0
            self.hours = time

    # Crating Meeting Minute

    def create_open_minutes(self):
        return {
            'name': 'Minutes Of Meeting',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'pop.sign',
            'view_id': self.env.ref('training_attendance.take_minutes_create_minutes').id,
            'target': 'new',
            'context': {
                'meeting_id': self.id,
            },
        }

    def create_open_minutes_effect(self):
        already = self.env['minutes'].search([('main_model_id', '=', self.id)])
        if already:
            return {
                'name': 'Minutes Of Meeting',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'minutes',
                'res_id': already.id,
            }
        else:
            minutes_generated = self.env['minutes'].create({
                'main_model_id': self.id,
                'held_time': self.start_time,
                'venue': self.place.id,
                'title': self.subject,
            })
            present = self.env['training.sign'].search([('signature_id', '=', self.id), ('signature', '!=', False)])
            for each in present:
                self.env['members.present'].create({
                    'member_name': each.name,
                    'training_id': minutes_generated.id,
                })
            absent = self.env['training.sign'].search([('signature_id', '=', self.id),
                                                       ('signature', '=', False)])
            for each in absent:
                print('Creating Absent')
                self.env['members.absent'].create({
                    'member_name': each.name,
                    'connector': minutes_generated.id,
                })
            return {
                'name': 'Minutes Of Meeting',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'minutes',
                'res_id': minutes_generated.id,
            }

    # Training Attendance Invitation email to each employee
    def invite_employees_to_training(self):
        if self.state == 'new':
            self.write({'state': 'open'})
        created = self.env['training.sign'].search([('signature_id', '=', self.id)])
        if created:
            pass
        else:
            for each in self.participants:
                if self.type == 'internal' or self.type == 'external':
                    template = self.env.ref('training_attendance.mail_template_training')
                    email_body = f'To {each.name} ,<br>' \
                                 f'You are kindly notified of a {self.subject} training ' \
                                 f'that is scheduled to take place as from {self.start_time + timedelta(minutes=180)}' \
                                 f' to {self.end_time + timedelta(minutes=180)}.<br>' \
                                 f'The training venue is {self.place.place}. <br>' \
                                 f'<br>Kind regards<br>' \
                                 f'{self.trainer.name}'
                    template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                                    'subject': f'Training Attendance Invite',
                                    'body_html': email_body})
                    template.send_mail(self.id, force_send=True)
                    self.env['training.sign'].create({
                        'subject': self.subject,
                        'name': each.name,
                        'place': self.place.place,
                        'training_date': self.start_time,
                        'training_by': self.trainer.id,
                        'designation': each.job_title,
                        'department': each.department_id.name,
                        'signature_id': self.id,
                    })
                else:
                    template = self.env.ref('training_attendance.mail_template_training')
                    email_body = f'To {each.name} ,<br>' \
                                 f'You are kindly notified of a {self.subject} meeting ' \
                                 f'that is scheduled to take place as from {self.start_time + timedelta(minutes=180)}' \
                                 f' to {self.end_time + timedelta(minutes=180)}.<br>' \
                                 f'The training venue is {self.place.place}. <br>' \
                                 f'<br>Kind regards<br>' \
                                 f'{self.trainer.name}'
                    template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                                    'subject': f'Meeting Attendance Invite',
                                    'body_html': email_body})
                    template.send_mail(self.id, force_send=True)
                    self.env['training.sign'].create({
                        'subject': self.subject,
                        'name': each.name,
                        'place': self.place.place,
                        'training_date': self.start_time,
                        'training_by': self.trainer.id,
                        'signature_id': self.id,
                    })

    def select_as_previous(self):
        item_id = self.env.context.get('relation_id')
        if item_id:
            item = self.env['minutes'].browse(item_id)
            print('Creating')
            agendas = self.env['minutes'].search([('main_model_id', '=', self.id)])
            for each in agendas.agenda:
                if each:
                    if any(agenda_state.state != 'closed' for agenda_state in each.deliberation_ids):
                        # this part will write the agenda
                        new_agenda = self.env['meeting.agenda'].create({
                            'agenda': each.agenda,
                            'minutes_id': item.id,
                            'previous': agendas.mint_number
                        })
                        for action_taken in each.deliberation_ids:
                            if action_taken.state != 'closed':
                                self.env['agenda.deliberation'].create({
                                    'deliberation': action_taken.deliberation,
                                    'action': action_taken.action,
                                    'responsible': action_taken.responsible,
                                    'deadline': action_taken.deadline,
                                    'state': action_taken.state,
                                    'deliberation_ids': new_agenda.id,

                                })
                            else:
                                print('This was closed')
                    else:
                        print('This agenda is closed')
                    
                else:
                    print('The agenda was done')
            return {
                'name': 'Minutes Of Meeting',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'minutes',
                'res_id': item.id,
            }
        else:
            raise ValidationError('Are you even serious about this??')

    def close_the_training(self):
        if self.type == 'meeting':
            return {
                'name': 'Trainer Signature',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'pop.sign',
                'view_id': self.env.ref('training_attendance.close_meeting_pop_up').id,
                'target': 'new',
                'context': {
                    'signature_id': self.id,
                },
            }
        else:
            return {
                'name': 'Trainer Signature',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'pop.sign',
                'view_id': self.env.ref('training_attendance.trainer_signature_pop_up').id,
                'target': 'new',
                'context': {
                    'signature_id': self.id,
                },
            }

    def closing_effect(self):
        self.write({'state': 'closed'})
        self.time_taken()
        for each in self.participants:
            if self.type == 'internal' or self.type == 'external':
                template = self.env.ref('training_attendance.mail_template_training')
                email_body = f'Dear {each.name} ,<br><br>' \
                             f'Kindly give us your feedback on {self.subject} training today' \
                             f' by clicking the link below:<br>' \
                             f'<a href="https://forms.office.com/pages/responsepage.aspx?id' \
                             f'=X8lpGTHSW02ma7kPoEIvOcCrdpBMCYdMg84IOR3XHjlUMk9UMUxXNDlRVzY2VzlYUFBRSlRVMDVRRC4u' \
                             f'">Link</a> '
                template.write({'email_from': 'info@neiltd.com', 'email_to': each.private_email,
                                'subject': f'Training Evaluation',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            else:
                print('I do not know what happens to a meeting')


class SendEmailWithToken(models.TransientModel):
    _name = 'token.number'
    _description = 'Sending the Email without the chatter'

    random_number = fields.Integer(string='Security Number', readonly=True)
    created_by = fields.Many2one('hr.employee', string='Created By')

    def confirm_meeting(self):
        template = self.env.ref('training_attendance.send_token_number')
        email_body = f'Dear {self.created_by.name} ,<br><br>' \
                     f'Kindly use this token number to access attendance or minutes of meeting: <br>' \
                     f'<b>{self.random_number}</b>'
        template.write({'email_from': 'info@neiltd.com', 'email_to': self.created_by.work_email,
                        'subject': f'Training/Meeting attendance Token Number',
                        'body_html': email_body})
        template.with_context(mail_no_chatter=True).send_mail(self.id, force_send=True)
