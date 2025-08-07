from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from datetime import timedelta
from odoo.exceptions import ValidationError


class Certificates(models.Model):
    _name = "legal.certificate"
    _description = "Certificate details"
    _rec_name = 'certificate_name'

    lang = fields.Char(string='English (US)')

    certificate_name = fields.Char('Certificate Name', required=True, help='Full certificate name')
    relevant_act = fields.Char('Act/law', required=True, help='Act/law requiring the certificate')
    authority_name = fields.Many2one('legal.authority', required=True, readonly=True)
    renewal_cost = fields.Float(string='Current Renewal Cost', required=True)
    last_renewal_date = fields.Date('Last Renewal Date', required=True, readonly=True)
    next_renewal_date = fields.Date('Next Renewal Date(Months)', compute='_next_date_calc', store=True)
    renewal_frequency = fields.Integer('Renewal frequency(Months)', required=True)
    certificate_status = fields.Selection([('P', 'Pending Renewal'), ('A', 'Active'), ('E', 'Expired'),
                                           ('D', 'Deprecated')], default='A', required=True, readonly=True)
    responsibility = fields.Many2one('hr.employee', string='Person Responsible')

    attachment = fields.Binary(string="Attachment", attachment=True, readonly=False)
    att_filename = fields.Char('Name of File', readonly=False)
    company_id = fields.Many2one('res.company', string="Company", readonly=True, required=True,
                                 default=lambda self: self.env.company)
    reqs_count = fields.Integer('Number of requirements', compute='view_requirement')
    currency_id = fields.Many2one('res.currency', string="Currency", related='company_id.currency_id', required=True)
    renewal_history_ids = fields.One2many('legal.certificate.history', 'certificate_name', string='Renewal History',
                                          visible=False)
    certificate_requirements_ids = fields.One2many('legal.certificate.requirements', 'certificate_name',
                                                   string='Certificate Requirements', visible=False)

    def requirements_total(self):
        for cert in self:
            cert.reqs_count = self.env['legal.certificate.requirements'].search_count(
                ['certificate_name', '=', cert.certificate_name])
            return cert.reqs_count

    @api.depends('renewal_frequency', 'last_renewal_date')
    def _next_date_calc(self):
        for n in self:
            if n.renewal_frequency > 0 and n.last_renewal_date:
                n.next_renewal_date = n.last_renewal_date + relativedelta(months=n.renewal_frequency)
            else:
                n.next_renewal_date = False

    def add_requirement(self):
        view = self.env.ref('legal_register.certificate_renew_wizard_form')
        return {
            'name': 'Renew Certificate',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'certificate.renew.wizard',
            'views': [(view.id, 'form')],
            'target': 'new',
            'context': {
                'default_certificate_id': self.id
            }
        }

    def action_send_email(self):
        template = self.env.ref('legal_register.certificate_expiry_reminder_template')
        for rec in self:
            responsible = [rec.responsibility.work_email for resp in rec.responsibility
                           if resp.name and resp.work_email]
            responsible_name = [rec.responsibility.name for resp in rec.responsibility
                                if resp.name and resp.name]
            if responsible:
                cert_name = rec.certificate_name
                to_mails = ', '.join(responsible)
                to_names = ', '.join(responsible_name)
                template.write({'email_to': to_mails,
                                'subject': f'{cert_name} is due for renewal',
                                'body_html': f'Dear {to_names}, <br/>'
                                             f'{cert_name} ({self.authority_name.authority_name}) is going to expire on or before '
                                             f'{self.next_renewal_date} and should be renewed<br>'
                                             f'Kind regards, <br/> {self.responsibility.name}'})
                # if rec.attachment:
                #     existing_att = self.env['ir.attachment'].search([('name', '=', rec.att_filename),
                #                                                      ('res_model', '=', 'legal.certificate'),
                #                                                      ('res_id', '=', rec.id)])
                #     if existing_att:
                #         template.attachment_ids = [(4, existing_att.id)]
                #     else:
                #         attch = self.env['ir.attachment'].create(
                #             {
                #                 'name': rec.att_filename,
                #                 'type': 'binary',
                #                 'datas': rec.attachment,
                #                 'store_fname': rec.att_filename,
                #                 'res_model': 'legal.certificate',
                #                 'res_id':rec.id
                #             }
                #         )
                #         template.attachment_ids = [(4, attch.id)]

            template.send_mail(rec.id, force_send=True)

    def send_email_activity(to, msg, tmp, sub):
        to_mails = ', '.join(to)
        if sub and to and msg:
            try:
                tmp.write({'email_to': to_mails,
                           'subject': sub,
                           'body_html': msg})
            except:
                raise ValidationError("email requires an address, subject and message")
        else:
            raise ValidationError("email requires an address, subject and message")

    def send_reminder_and_update(self):
        certificates_upcoming_renewal = self.search([
            ('next_renewal_date', '<=', fields.Date.today() + timedelta(days=30)),
            ('next_renewal_date', '>=', fields.Date.today()),
            ('certificate_status', 'in', ['A', 'P'])
        ])
        certificates_past_renewal = self.search([
            ('next_renewal_date', '<', fields.Date.today()),
            ('certificate_status', 'in', ['A', 'P'])
        ])
        self.action_send_email()
        for certificate in certificates_upcoming_renewal:
            try:
                certificate.certificate_status = 'P'
                for cert in self:
                    # responsible = [cert.responsibility.work_email for resp in cert.responsibility
                    #                if resp.name and resp.work_email]
                    # responsible_name = [cert.responsibility.name for resp in cert.responsibility
                    #                     if resp.name and resp.name]
                    # if responsible:
                    #     tmp = self.env.ref('legal_register.certificate_expiry_reminder_template')
                    #     cert_name = cert.certificate_name
                    #     to_mails = ', '.join(responsible)
                    #     to_names = ', '.join(responsible_name)
                    #     subject = f'{cert_name} is due for renewal'
                    #     to_body = f'Dear {to_names}, <br/>'
                    #     f'{cert_name} ({self.authority_name.authority_name}) is going to expire on or before '
                    #     f'{self.next_renewal_date} and should be renewed<br>'
                    #     f'Kind regards, <br/> {self.responsibility.name}'
                    #     self.send_email_activity(to = to_mails, msg=to_body, tmp=tmp, sub=subject)

                    reqs = self.env['legal.certificate.requirements'].search(
                        [('certificate_name', '=', cert.certificate_name)])
                    for x in reqs:
                        x.requirement_status = 'Y'
            except:
                print(f'Status update failed for {certificate.certificate_name}')
        for certificate in certificates_past_renewal:
            try:
                certificate.certificate_status = 'E'
                for cert in self:
                    # responsible = [cert.responsibility.work_email for resp in cert.responsibility
                    #                if resp.name and resp.work_email]
                    # responsible_name = [cert.responsibility.name for resp in cert.responsibility
                    #                     if resp.name and resp.name]
                    # if responsible:
                    #     tmp = self.env.ref('legal_register.certificate_expiry_reminder_template')
                    #     cert_name = cert.certificate_name
                    #     to_mails = ', '.join(responsible)
                    #     to_names = ', '.join(responsible_name)
                    #     subject = f'{cert_name} is due for renewal'
                    #     to_body = f'Dear {to_names}, <br/>'
                    #     f'{cert_name} ({self.authority_name.authority_name}) is going to expire on or before '
                    #     f'{self.next_renewal_date} and should be renewed<br>'
                    #     f'Kind regards, <br/> {self.responsibility.name}'
                    #     self.send_email_activity(to=to_mails, msg=to_body, tmp=tmp, sub=subject)
                    reqs = self.env['legal.certificate.requirements'].search(
                        [('certificate_name', '=', cert.certificate_name)])
                    for x in reqs:
                        x.requirement_status = 'F'
            except:
                print(f'Status update failed for {certificate.certificate_name}')

    @api.constrains('certificate_requirements_ids')
    def check_certificate_requirements(self):
        for cert in self:
            un_state = self.env['legal.certificate.requirements'].search(
                [('certificate_name', '=', cert.certificate_name)
                    , ('requirement_status', '=', 'F')])
            p_state = self.env['legal.certificate.requirements'].search(
                [('certificate_name', '=', cert.certificate_name)
                    , ('requirement_status', '=', 'Y')])
            if p_state | un_state:
                return True
            else:
                return False

    def real_munir_check(self):
        if self.check_certificate_requirements():
            raise ValidationError("cannot renew with un-achieved/pending requirements")
        else:
            myview = self.env.ref('legal_register.certificate_renew_wizard_form')
            return {
                'name': 'Renew Certificate',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'certificate.renew.wizard',
                'views': [(myview.id, 'form')],
                'target': 'new',
                'context': {
                    'certificate_name': self.id,
                    'renewal_date': fields.Date.today(),
                    'next_renewal_date': self.next_renewal_date,
                    'renewal_cost': self.renewal_cost,
                    'responsible_user_id': self.responsibility.id,
                    'certificate_requirements_ids': self.certificate_requirements_ids,
                    'att_filename': self.att_filename,
                    'attachment': self.attachment
                },
            }
