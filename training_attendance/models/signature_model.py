from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class LunchLogs(models.Model):
    _name = "training.sign"
    _description = 'Training Attendance Signatures'
    _order = "id desc"
    _rec_name = 'subject'

    signature_id = fields.Many2one('training.attendance', string='Signature Link')
    subject = fields.Char(string='Training Subject')
    name = fields.Char(string='Name', readonly=True)
    place = fields.Char(string='Place Of Training', readonly=True)
    training_date = fields.Datetime(string='Date of Training', readonly=True)
    training_by = fields.Char(string='Trainer', readonly=True)
    signature = fields.Binary(string="Signature")
    training_id = fields.Many2one('minutes', string='Minutes', readonly=True)
    state = fields.Selection([('no', 'No Apology'), ('with', 'With Apology')], string='Sent Apology?')
    designation = fields.Char(string='Designation', readonly=True)
    department = fields.Char(string='Department', readonly=True)
    status = fields.Selection(
        related='signature_id.state',
        string='Parent State',
        readonly=True
    )

    def save_signature(self):
        print(self.signature)


class PopupTrainerSignature(models.TransientModel):
    _name = "pop.sign"
    _description = 'Trainer Signature Model'

    signature = fields.Binary(string="Signature")
    security = fields.Integer(string='Token Number')
    remarks = fields.Text(string='Remarks')

    def adopt_signature(self):
        if self.signature:
            item_id = self.env.context.get('signature_id')
            item = self.env['training.attendance'].browse(item_id)
            item.trainer_signature = self.signature
            if self.security == item.random_number:
                item.closing_effect()
            else:
                raise ValidationError('Please enter the correct code sent to your work email!!')
        else:
            raise ValidationError('Please add a digital signature')

    def close_meeting(self):
        item_id = self.env.context.get('signature_id')
        item = self.env['training.attendance'].browse(item_id)
        item.trainer_signature = self.signature
        if self.security == item.random_number:
            item.closing_effect()
        else:
            raise ValidationError('Please enter the correct code sent to your work email!!')

    # Training security code
    def take_attendance(self):
        item_id = self.env.context.get('meeting_id')
        item = self.env['training.attendance'].browse(item_id)
        if self.security == item.random_number:
            item.take_attendance_effect()
            return {
                'name': 'Training Attendance',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'training.sign',
                'domain': [('signature_id', '=', item.id)],
            }
        else:
            raise ValidationError('Please enter the correct code sent to your work email!!')

    def take_minutes(self):
        item_id = self.env.context.get('meeting_id')
        item = self.env['training.attendance'].browse(item_id)
        if self.security == item.random_number:
            already = self.env['minutes'].search([('main_model_id', '=', item.id)])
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
                    'main_model_id': item.id,
                    'held_time': item.start_time,
                    'venue': item.place.id,
                    'title': item.subject,
                })
                present = self.env['training.sign'].search([('signature_id', '=', item.id), ('signature', '!=', False)])
                print(item.training_number)
                for each in present:
                    self.env['members.present'].create({
                        'member_name': each.name,
                        'training_id': minutes_generated.id,
                    })
                absent = self.env['training.sign'].search([('signature_id', '=', item.id),
                                                           ('signature', '=', False)])
                print(item.training_number)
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
        else:
            raise ValidationError('Please enter the correct code sent to your work email!!')

    # Approve & Review minutes of meeting
    def review_minutes(self):
        if self.signature:
            item_id = self.env.context.get('minutes_id')
            item = self.env['minutes'].browse(item_id)
            item.reviewer_sign = self.signature
            item.state = 'approval'
            item.reviewed_on = fields.Date.today()
            item.review_remarks = self.remarks
            item.review_effect()
        else:
            raise ValidationError('You came here to sign. Why did you not sign')

    def approve_minutes(self):
        if self.signature:
            item_id = self.env.context.get('minutes_id')
            item = self.env['minutes'].browse(item_id)
            item.approve_sign = self.signature
            item.state = 'approved'
            item.approval_remarks = self.remarks
            item.approved_on = fields.Date.today()
        else:
            raise ValidationError('You came here to sign. Why did you not sign')
    # Decline functions

    def decline_minutes(self):
        item_id = self.env.context.get('minutes_id')
        item = self.env['minutes'].browse(item_id)
        item.approve_sign = self.signature
        item.state = 'new'
        item.approval_remarks = self.remarks
        item.approved_on = fields.Date.today()
        item.rejection_effect_approval()

    def decline_review(self):
        item_id = self.env.context.get('minutes_id')
        item = self.env['minutes'].browse(item_id)
        item.reviewer_sign = self.signature
        item.state = 'new'
        item.reviewed_on = fields.Date.today()
        item.review_remarks = self.remarks
        item.reject_effect()

