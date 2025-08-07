from odoo.exceptions import ValidationError

from odoo import api, fields, models, http


class HrApprovalComments(models.TransientModel):
    _name = 'approval.comment'
    _description = 'HR Comments'

    comments = fields.Char(string='Comments')
    Requester = fields.Many2one('hr.employee', string='Requested by', required=True)

    def approve_booking(self):
        if self.env.user.name == "NEI HR":
            boardroom_id = self.env.context.get('boardroom_booking_id')
            booking = self.env['boardroom.booking'].browse(boardroom_id)

            template_id = self.env.ref('boardroom-booking.mail_template_approved')
            print("Sending Mail")
            template = self.env['mail.template'].browse(template_id)
            template_id.send_mail(self.id, force_send=True)
            booking.state = 'Approved'
            booking.comment = self.comments

            if booking.Projector == 'yes':
                template_id = self.env.ref('boardroom-booking.mail_template_it_notice')
                print("Sending Mail")
                template = self.env['mail.template'].browse(template_id)
                template_id.send_mail(self.id, force_send=True)

        else:
            raise ValidationError('You can not perform this action')

    def reject_booking(self):
        if self.env.user.name == "NEI HR":
            boardroom_id = self.env.context.get('boardroom_booking_id')
            booking = self.env['boardroom.booking'].browse(boardroom_id)

            template_id = self.env.ref('boardroom-booking.mail_template_Rejected')
            print("Sending Mail")
            # template = self.env['mail.template'].browse(template_id)
            template_id.send_mail(self.id, force_send=True)
            booking.state = 'Rejected'
            booking.comment = self.comments

        else:
            raise ValidationError('You can not perform this action')

    @api.model
    def default_get(self, fields):
        defaults = super(HrApprovalComments, self).default_get(fields)
        active = self.env['boardroom.booking'].browse(self._context.get('active_id'))

        if active:
            defaults.update({
                'id': active.id,
                'Requester': active.Requester.id,
            })
        return defaults
