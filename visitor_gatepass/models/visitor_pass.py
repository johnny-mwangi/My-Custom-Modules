from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from odoo.exceptions import ValidationError


class VGatePass(models.Model):
    _name = "visitor.gatepass"
    _description = 'Visitor Gatepass'

    pass_number = fields.Char(string='Visitor Pass No.',
                              readonly=True)
    visitor_name = fields.Many2one('visitor.db', string='Visitor Name', required=True)
    visitor_id_number = fields.Char(string='Visitor ID No.')
    visitor_phone_number = fields.Char(string='Visitor Phone No.')
    visitor_company = fields.Char(string='Visitor Company')
    visiting_company = fields.Selection([('nei', 'Nationwide'), ('chairsrus', 'ChairsRus')], string='Visiting Company')
    person_to_see = fields.Many2one('hr.employee', string='Person to See', required=True)
    visitor_vehicle_number = fields.Char(string='Visitor Vehicle Number Plate')
    purpose = fields.Char(string='Purpose')
    status = fields.Selection([('in', 'In'), ('out', 'Out'), ('draft', 'Draft')], default='draft', string='Status')
    time_in = fields.Datetime('Time In', readonly=True)
    time_out = fields.Datetime('Time Out', readonly=True)
    agree = fields.Boolean(string='Agree To Terms')
    view_more = fields.Selection([('yes', 'Yes'), ('no', 'No')], default='no', string='See More')
    visitor_type = fields.Selection([
        ("customer", 'Customer'),
        ("staff", 'Staff'),
        ("contractor", 'Contractor'),
        ("interview", 'Interview'),
        ("transporter", 'Transporter'),
        ("other", 'Other')],
        readonly=False
    )
    visitor_stay_duration = fields.Char(string='Visitor Stay Duration', compute='_compute_visitor_stay_duration',
                                        store=True)

    @api.depends('time_in', 'time_out')
    def _compute_visitor_stay_duration(self):
        for record in self:
            if record.time_in and record.time_out:
                delta = record.time_out - record.time_in
                days = delta.days
                hours, remainder = divmod(delta.seconds, 3600)
                minutes, seconds = divmod(remainder, 60)
                duration_str = f"{days}d {hours}h {minutes}m"
                record.visitor_stay_duration = duration_str
            else:
                record.visitor_stay_duration = "N/A"

    def action_set_in(self):
        if self.agree:
            self.ensure_one()
            sequence = self.env['ir.sequence'].next_by_code('visitor.pass.number')
            self.pass_number = sequence
            self.status = 'in'
            self.time_in = fields.Datetime.now()
            self._send_check_in_email()
            return {
                'type': 'ir.actions.act_window',
                'name': 'Visitor Gatepass',
                'res_model': 'visitor.gatepass',
                'view_mode': 'kanban,tree,form',
                'context': {"search_default_currently_in": 1},
                'target': 'current',
            }
        else:
            raise ValidationError('Please make sure to agree with our terms before you proceed!!')

        # Post a message to the record
        # self.message_post(body=self._get_email_body(), subject='Visitor Check-In Notification')

    def _send_check_in_email(self):
        if self.visiting_company == 'chairsrus':
            email_to = 'info@chairsrus.co.ke'
        else:
            email_to = self.person_to_see.work_email
        template = self.env.ref('visitor_gatepass.mail_template_visitor_gatepass')
        if self.person_to_see.work_email:
            email_values = {
                'email_to': email_to,
                'subject': 'Visitor Gatepass Check-In Notification',
                'body_html': self._get_email_body(),
            }
            template.write({'email_to': email_values['email_to'], 'subject': email_values['subject'],
                            'body_html': email_values['body_html']})
            template.send_mail(self.id, force_send=True)

    def _get_email_body(self):
        return f"""
                 <p>Dear {self.person_to_see.name},</p>
                 <p>Visitor {self.visitor_name.visitor_name} has checked in.</p>
                 <p>Details:</p>
                 <ul>
                     <li><strong>Pass Number:</strong> {self.pass_number}</li>
                     <li><strong>Visitor Name:</strong> {self.visitor_name.visitor_name}</li>
                     <li><strong>ID Number:</strong> {self.visitor_id_number}</li>
                     <li><strong>Phone Number:</strong> {self.visitor_phone_number}</li>
                     <li><strong>Company:</strong> {self.visitor_company}</li>
                     <li><strong>Vehicle Number:</strong> {self.visitor_vehicle_number}</li>
                     <li><strong>Visiting Company:</strong> {self.visiting_company}</li>
                     <li><strong>Purpose:</strong> {self.purpose}</li>
                     <li><strong>Time In:</strong> {self.time_in + timedelta(minutes=180)}</li>
                 </ul>
             """

    def action_set_out(self):
        self.ensure_one()
        self.status = 'out'
        self.time_out = fields.Datetime.now()  # Optionally set the current time

    @api.onchange('visitor_name')
    def _onchange_visitor_name(self):
        if self.visitor_name:
            self.visitor_id_number = self.visitor_name.visitor_id_number
            self.visitor_phone_number = self.visitor_name.visitor_phone_number
            self.visitor_company = self.visitor_name.visitor_company
            self.visiting_company = self.visitor_name.visiting_company
            self.person_to_see = self.visitor_name.person_to_see
            self.visitor_vehicle_number = self.visitor_name.visitor_vehicle_number
            self.visitor_type = self.visitor_name.visitor_type

    # Def See more
    def see_more_details(self):
        self.view_more = 'yes'

    @api.onchange('agree')
    def confirm_have_read(self):
        self.view_more = 'no'
