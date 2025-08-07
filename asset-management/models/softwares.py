from datetime import datetime, date, timedelta

from odoo import api, fields, models, tools


# ---------Software ----


class Software(models.Model):
    _name = "software"
    _description = 'Software Management'
    _rec_name = 'software_name'

    assets_installed = fields.Many2many('asset.item',  'software_ids', string='Asset Installed In',
                                       readonly=False)
    software_name = fields.Char('Software name')
    expiry_date = fields.Datetime('License Expiry Date')
    software_version = fields.Char('Software Version')
    software_description = fields.Text('Description')
    purchase_cost = fields.Char('Purchase Cost')
    renewal_cost = fields.Char('Renewal Cost')
    renewable = fields.Boolean('Renewable License')
    linked_ids = fields.Many2many('renewal.log', string='Linked Assets')
    counter = fields.Integer(string='Installations', compute='get_number_of_asset_with_the_software')
    counter2 = fields.Integer(string='Installations', compute='get_number_of_asset_with_the_software')

    def get_number_of_asset_with_the_software(self):
        for record in self:
            item = self.env['asset.item'].search([('software_ids.software_name', '=', self.software_name)])
            if item:
                record.counter = len(item)
            else:
                record.counter = 0

    # license Check
    def license_update(self):
        note = self.search([
            ('expiry_date', '<=', fields.Date.today() + timedelta(days=30))
        ])
        for license_key in note:
            print(license_key.software_name)
            template = self.env.ref('asset-management.mail_template_software')
            email_body = f'Dear IT Team ,<br>' \
                         f'Kindly note that ( {license_key.software_name} )' \
                         f'software will need to be renewed before {license_key.expiry_date}.<br> ' \
                         f'<br>Kind regards' \
                         f'<br> Nationwide IT'
            template.write({'email_from': 'info@neiltd.com', 'email_to': 'info@neiltd.com',
                            'subject': f'{license_key.software_name} Renewal  Notification',
                            'body_html': email_body})

            # Send the email
            template.send_mail(license_key.id, force_send=True)

    def renew_software(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Software Renewal',
            'res_model': 'renewal.log',
            'view_mode': 'form',
            'target': 'new',
            'view_id': self.env.ref('asset-management.software_renewal_form').id,
            'context': {
                'software_id': self.id,
            },
        }

    def view_installation(self):
        return {
            'name': 'Software Installed In',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'asset.item',
            'domain': [('software_ids.software_name', '=', self.software_name)],
        }


class RenewalLog(models.Model):
    _name = "renewal.log"
    _description = 'Software Renewal Log Model'

    renew_cost = fields.Float(string='Renewal Cost')
    software_version = fields.Char(string='Software Version')
    renewal_date = fields.Date(string='Renewal Date', required=True)
    duration = fields.Integer(string='Frequency(months)', required=True)
    parent_asset = fields.Many2many('software', 'linked_ids', string='Software Renewal',
                                    readonly=True)

    def renew_software(self):
        renewal_id = self.env.context.get('software_id')
        renew = self.env['software'].browse(renewal_id)
        item = self.env['software'].search([('software_name', '=', renew.software_name)])
        renew.expiry_date = (self.renewal_date + timedelta(days=(self.duration * 30))).strftime('%Y-%m-%d')
        for record in self:
            renewal = {
                'renew_cost': record.renew_cost,
                'software_version': record.software_version,
                'renewal_date': record.renewal_date,
                'duration': record.duration,
            }
            new = self.env['renewal.log'].create(renewal)
            item.linked_ids = [(4, new.id)]


class LinkedAssets(models.Model):
    _name = "linked.asset"
    _description = 'Linked Unit Asset'

    asset_category = fields.Char(string='Asset Category',
                                 domain="[('parent_id.name', '=', 'IT Assets')]")
    name = fields.Char('Asset Name')
    parent_asset = fields.One2many('asset.item', 'linked_ids', string='Linked To what Parent Asset',
                                   readonly=True)
    serial_no = fields.Char('Serial Number')
    status = fields.Selection([('open', 'Open'), ('closed', 'Closed')], default='open')


class NetworkIps(models.Model):
    _name = 'network.ips'
    _description = 'Network IPs List'
    _rec_name = 'asset_name'

    asset_name = fields.Char(string='Asset Name')
    ip = fields.Char(string='IP Address')
    additional_information = fields.Text(string='Additional Information')


