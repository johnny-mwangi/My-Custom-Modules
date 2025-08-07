from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class IncidentReportWizard(models.TransientModel):
    _name = "incident.wizards"
    _description = 'Incident Report Verification Model'

    comments = fields.Text(string='Remarks', readonly=False)

    # --------------------------HR Reaction -----------------------------------------------------------
    def action_approve_report(self):
        item_id = self.env.context.get('report_id')
        item = self.env['incident.report'].browse(item_id)
        item.hr_comments = self.comments
        item.verification_time = datetime.now()
        item.state = 'approved'

    def action_decline_report(self):
        item_id = self.env.context.get('report_id')
        item = self.env['incident.report'].browse(item_id)
        item.hr_comments = self.comments
        item.state = 'new'
        item.verification_time = datetime.now()
        item.send_rejection_email()

    def action_approve_security_report(self):
        item_id = self.env.context.get('security_report_id')
        item = self.env['security.report'].browse(item_id)
        item.hr_comments = self.comments
        item.state = 'approved'
        item.verification_time = datetime.now()
