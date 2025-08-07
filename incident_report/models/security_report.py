from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class IncidentReportForm(models.Model):
    _name = "security.report"
    _description = 'Incident Report Report Form'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "id desc"
    _rec_name = 'incident_number'

    incident_number = fields.Char(string='Incident Number')
    incident_date = fields.Datetime(string='Incident Date', required=True)
    reporting_date = fields.Date(string='Date Incident Was Reported', default=lambda self: fields.Date.today())
    reported_by = fields.Many2one('hr.employee', string='Reported By', required=True)
    incident_description = fields.Text(string='Incident Description', required=True)
    action_taken = fields.Text(string='Action Taken', required=True)
    hr_comments = fields.Text(string='HR Comments', required=False, tracking=True)
    state = fields.Selection([('new', 'Draft'), ('verification', 'Verification'), ('approved', 'Approved')],
                             default='new', tracking=True)
    approval_deadline = fields.Datetime(string='Verification Deadline')
    verification_time = fields.Datetime(string='Verification Time')

    def action_submit_report(self):
        self.state = 'verification'
        self.approval_deadline = datetime.now() + timedelta(hours=24)
        self.incident_number = self.env['ir.sequence'].next_by_code('security_incident.sequence')
        template = self.env.ref('incident_report.mail_template_security_incident_report')
        if template:
            email_body = f"""
                            Dear HR,<br><br>
                            An incident occurred on {self.incident_date + timedelta(hours=3)}<br>
                            <b>Report:</b><br>
                            {self.incident_description}<br>
                            <b> Action Taken: </b><br>
                            {self.action_taken}<br>
                            Click the link below for more information:<br>
                            <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=security.report">
                            View Incident</a>
                            """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'hr@neiltd.com, admin@neiltd.com',
                            'email_cc': 'rakhi@neiltd.com',
                            'subject': 'Incident Report Submitted',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def action_verify_report(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com':
            return {
                'name': 'Verify Security Incident Report',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'incident.wizards',
                'view_id': self.env.ref('incident_report.security_incident_report_verification_form').id,
                'target': 'new',
                'context': {
                    'security_report_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to verify an incident report')
