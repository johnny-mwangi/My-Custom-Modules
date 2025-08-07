from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class ApprovalWizard(models.TransientModel):
    _name = "requisition.approval"
    _description = 'Requisition Departmental Approval'

    security_pin = fields.Char('Enter ID No')
    Approval_comments = fields.Text('Approval Comments')
    name = fields.Many2one('hr.employee', string='HOD Name')
    trust_pin = fields.Char(string='Pin', related='name.identification_id')
    cancel = fields.Text(string='Cancel Reason')

    def action_cancel(self):
        item_id = self.env.context.get('requisition_id')
        item = self.env['material.purchase.requisition'].browse(item_id)
        if self.cancel:
            item.cancel = self.cancel
            item.write({'state': 'cancel'})
        else:
            raise ValidationError('Please provide a clear reason for the cancellation')

    @api.model
    def default_get(self, fields):
        juan = super(ApprovalWizard, self).default_get(fields)
        if 'requisition_id' in self.env.context:
            main_id = self.env.context['requisition_id']
            main_record = self.env['material.purchase.requisition'].browse(main_id)
            juan['name'] = main_record.employee_id.parent_id.id
        return juan

    def department_approval_requisition(self):
        item_id = self.env.context.get('requisition_id')
        item = self.env['material.purchase.requisition'].browse(item_id)
        if item.service == 'product' or item.service == 'maintenance' or item.service == 'it' or item.service == 'powder':
            if self.name.name == item.employee_id.parent_id.name or self.env.user.login == 'topman@neiltd.com':
                if self.security_pin == self.trust_pin or self.env.user.login == 'topman@neiltd.com':
                    item.confirm_requisition_hdo()
                    item.send_email()
                    item.approval_comments = self.Approval_comments
                else:
                    raise ValidationError('ID Number does not match the employee')
            else:
                raise ValidationError('The employee that raised the request is not in your department')
        else:
            if self.name.name == item.employee_id.parent_id.name or self.env.user.login == 'topman@neiltd.com':
                if self.security_pin == self.trust_pin or self.env.user.login == 'topman@neiltd.com':
                    item.create_a_po_btn()
                    item.write({'state': 'pending_po'})
                else:
                    raise ValidationError('ID Number does not match the employee')
            else:
                raise ValidationError('The employee that raised the request is not in your department')

    def reject_requisition(self):
        item_id = self.env.context.get('requisition_id')
        item = self.env['material.purchase.requisition'].browse(item_id)
        if self.name.name == item.employee_id.parent_id.name:
            if self.security_pin == self.trust_pin:
                item.write({'state': 'cancel'})
                item.send_hod_reject_email()
            else:
                raise ValidationError('ID Number does not match the employee')
        else:
            raise ValidationError('The employee that raised the request is not in your department')

