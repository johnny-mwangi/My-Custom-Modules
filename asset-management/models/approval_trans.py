from datetime import timedelta

from odoo.exceptions import ValidationError

from odoo import api, fields, models, http
from odoo.tools.safe_eval import datetime


class SecurityPin(models.TransientModel):
    _name = 'hod.approval'
    _description = 'Preventive Maintenance Approval Transient Model'
    asset_final = fields.Selection([('good', 'Good condition'), ('non_critical', 'Non Critical'),
                                    ('critical', 'Critical'), ('damaged', 'Damaged')], string='Asset Final Condition')
    hod_comments = fields.Text('Approval Remarks')


    def approve_maintenance(self):
        preventive_id = self.env.context.get('preventive_id')
        prev_id = self.env['preventive.maintenance'].browse(preventive_id)
        prev_id.state = 'seven'
        prev_id.asset_final = self.asset_final
        prev_id.hod_comments = self.hod_comments
        template = prev_id.env.ref('asset-management.mail_template')
        email_body = f'To IT Assistant ,<br>' \
                     f'Kindly note that Asset preventive maintenance for {prev_id.name}' \
                     f' has been approved by IT HOD <br>' \
                     f'Click the link below to view the report' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={prev_id.id}&amp;' \
                     f'view_type=form&amp;model=preventive.maintenance' \
                     f'<br>Kind regards'
        template.write({'email_to': 'info@neiltd.cocm', 'subject': f'Preventive Maintenance Approved',
                        'body_html': email_body})

        # Send the email
        template.send_mail(prev_id.id, force_send=True)
        bag = self.env['asset.item'].search([('serial_number', '=', prev_id.serial_number)])
        if self.asset_final == 'good':
            bag.asset_maintenance_good()

        elif self.asset_final == 'critical' or self.asset_final == 'non_critical':
            bag.asset_maintenance_critical()

        elif self.asset_final == 'damaged':
            bag.state = 'bad'

    def reject_maintenance(self):
        preventive_id = self.env.context.get('preventive_id')
        prev_id = self.env['preventive.maintenance'].browse(preventive_id)
        prev_id.state = 'eight'
        prev_id.asset_final = self.asset_final
        prev_id.hod_comments = self.hod_comments
        bag = self.env['asset.item'].search([('serial_number', '=', prev_id.serial_number)])
        bag.call_from_transient()
        bag.maintenance_status = 'working'
        template = prev_id.env.ref('asset-management.mail_template')
        email_body = f'To IT Assistant ,<br>' \
                     f'Kindly note that Asset preventive maintenance for {prev_id.name}' \
                     f' has been rejected by IT HOD reason being {self.hod_comments}<br>' \
                     f'The preventive maintenance should be redone within the next three days <br>' \
                     f'Click the link below to view the report' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={prev_id.id}&amp;' \
                     f'view_type=form&amp;model=preventive.maintenance' \
                     f'<br>Kind regards'
        template.write({'email_to': 'info@neiltd.cocm', 'subject': f'Preventive Maintenance Rejected',
                        'body_html': email_body})

        # Send the email
        template.send_mail(prev_id.id, force_send=True)



