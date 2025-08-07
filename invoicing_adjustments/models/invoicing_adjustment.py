from odoo import api, fields, models
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError


class AddSomeAdjustments(models.Model):
    _inherit = 'account.move'

    finance_approval = fields.Binary(string='Finance Signature')
    top_approval = fields.Binary(string='Finance Signature')
    approval_process = fields.Selection([('new', 'New'), ('top', 'Top Man'), ('finance', 'Finance'), ('done', 'Done')],
                                        default='new', string='Approval Process')

    def action_post(self):
        res = super(AddSomeAdjustments, self).action_post()
        if self.company_id.id == 1:
            self.approval_process = 'top'
            template = self.env.ref('invoicing_adjustments.mail_template_invoicing_notice_pro')
            email_body = f'Dear Mayur,<br>' \
                         f'Kindly note that NPSL invoice of number {self.name} ' \
                         f'has been sent to you for approval.<br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=account.move'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'mayur@neiltd.com',
                            'subject': f'Invoice Approval Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        else:
            pass

    def action_top_man_approval(self):
        if self.top_approval:
            return {
                'name': 'Invoice Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'invoice.approval',
                'target': 'new',
                'view_id': self.env.ref('invoicing_adjustments.invoice_approval_form_id').id,
                'context': {
                    'invoice_id': self.id,
                },
            }
        else:
            raise ValidationError('Please makesure to add an approval signature')

    def action_finance_approval(self):
        if self.finance_approval:
            return {
                'name': 'Invoice Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'invoice.approval',
                'target': 'new',
                'view_id': self.env.ref('invoicing_adjustments.invoice_approval_form_id').id,
                'context': {
                    'invoice_id': self.id,
                },
            }
        else:
            raise ValidationError('Please makesure to add an approval signature')


class ApprovalWizard(models.TransientModel):
    _name = 'invoice.approval'
    _description = 'Approval Wizard Model'

    approval_comments = fields.Text(string='Approval Comment')

    def action_approve_invoice(self):
        item_id = self.env.context.get('invoice_id')
        item = self.env['account.move'].browse(item_id)
        if item.approval_process == 'top':
            item.approval_process = 'finance'
            template = self.env.ref('invoicing_adjustments.mail_template_invoicing_notice')
            email_body = f'Dear Tilak,<br>' \
                         f'Kindly note that NPSL invoice of number {item.name} ' \
                         f'has been sent to you for approval.<br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={item.id}&amp;' \
                         f'view_type=form&amp;model=account.move'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'accounts02@neiltd.com',
                            'subject': f'Invoice Approval Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif item.approval_process == 'finance':
            item.approval_process = 'done'
            template = self.env.ref('invoicing_adjustments.mail_template_invoicing_notice')
            email_body = f'Dear Sales Person,<br>' \
                         f'Kindly note that NPSL invoice of number {item.name} ' \
                         f'has been approved by Finance department.<br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={item.id}&amp;' \
                         f'view_type=form&amp;model=account.move'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'npsladmin@neiltd.com',
                            'subject': f'Invoice Approved',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def action_decline_invoice(self):
        item_id = self.env.context.get('invoice_id')
        item = self.env['account.move'].browse(item_id)
        item.approval_process = 'new'
        item.button_draft()
        template = self.env.ref('invoicing_adjustments.mail_template_invoicing_notice')
        email_body = f'Dear Sales Person,<br>' \
                     f'Kindly note that invoice of number {item.name} has been rejected for the below reason:<br>' \
                     f'{self.approval_comments}. <br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={item.id}&amp;' \
                     f'view_type=form&amp;model=account.move'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'npsladmin@neiltd.com',
                        'subject': f'Invoice Rejection Notice',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
