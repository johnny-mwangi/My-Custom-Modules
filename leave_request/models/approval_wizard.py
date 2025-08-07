from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class ApprovalWizard(models.TransientModel):
    _name = "leave.approvals"
    _description = 'Leave Request Approvals'

    comments = fields.Text('Approval Remarks')

    def approve_request(self):
        item_id = self.env.context.get('leave_id')
        item = self.env['hr.leave'].browse(item_id)
        if item.state == 'confirm':
            item.hod_comments = self.comments
            item.hod_approval()

        elif item.state == 'validate1':
            item.hr_comments = self.comments
            item.action_validate()
            item.full_approval_email()
            item.take_over_email()
        else:
            pass

    def reject_request(self):
        item_id = self.env.context.get('leave_id')
        item = self.env['hr.leave'].browse(item_id)
        if item.state == 'confirm':
            item.action_refuse()
            item.hod_comments = self.comments
        elif item.state == 'validate1':
            item.state = 'refuse'
            item.hr_comments = self.comments
            item.rejection_final_email()
        else:
            pass
