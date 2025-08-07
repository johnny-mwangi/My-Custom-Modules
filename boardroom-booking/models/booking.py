from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import datetime
import pytz


class BoardRoomBooking(models.Model):
    _name = "boardroom.booking"
    _description = 'Boardroom Booking'
    _rec_name = 'Requester'
    _default_timezone = 'Etc/GMT-3'

    Requester = fields.Many2one('hr.employee', string='Requested by', required=True)
    BookOn = fields.Date(string='Date', required=False, default=lambda self: fields.Date.today())
    From = fields.Datetime(string='From', required=True)
    To = fields.Datetime(string='To', required=True)
    NumberAttendees = fields.Char(string='No.Of Attendees')
    Organizer = fields.Many2one('res.users', string='Organizer name', required=False)
    Projector = fields.Selection([('yes', 'Yes'), ('No', 'No')], string='Projector use?')
    Agenda = fields.Text(string='Agenda')
    state = fields.Selection(
        [('new', 'New'), ('Pending', 'Pending Approval'),
         ('Approved', 'Approved'), ('closed', 'Closed'),
         ('Rejected', 'Rejected')], string="state", default='new')
    comment = fields.Char(string='Comments')

    def approve(self):
        if self.env.user.name == "NEI HR":
            test_view = self.env.ref('boardroom-booking.boardroom_approval_comments')
            return {
                'type': 'ir.actions.act_window',
                'name': 'HR comments',
                'res_model': 'approval.comment',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'boardroom_booking_id': self.id,  # Pass the current record's ID to the wizard
                },
            }
        else:
            raise ValidationError('You can not perform this action')

    def approval_request(self):
        start_datetime = self.From
        end_datetime = self.To
        bookings = self.search([
            ('state', 'in', ['Pending', 'Approved']),
            ('To', '>=', start_datetime),
            ('From', '<=', end_datetime),
        ])

        if bookings:
            raise ValidationError('Boardroom is already booked for this time slot')
        else:
            if self.From and self.To:
                now = datetime.now()
                if self.To < now:
                    raise ValidationError("Can not book boardroom for date past current date & time")
                elif self.From < now:
                    raise ValidationError("Can not book boardroom for date past current date & time")
                else:
                    if self.From and self.To and self.To <= self.From:
                        raise ValidationError("The 'To' date and time cannot be earlier than the 'From' date and time.")
                    else:
                        template_id = self.env.ref('boardroom-booking.mail_template_approval_request')
                        print("Sending Mail")
                        template = self.env['mail.template'].browse(template_id)
                        template_id.send_mail(self.id, force_send=True)
                        self.state = 'Pending'

    def check_and_update_booking_status(self):
        now = datetime.now()
        expired_bookings = self.search([
            ('state', '=', 'Approved'),
            ('To', '<', now),
        ])

        for booking in expired_bookings:
            booking.write({'state': 'closed'})

    @api.model
    def schedule_update_expired_bookings(self):
        self.check_and_update_booking_status()
