from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from datetime import datetime


class CertificateRequirementWizard(models.TransientModel):
    _name = "certificate.requirement.wizard"
    _description = "Add certificate requirements"

    certificate_name = fields.Many2one('legal.certificate', required=True, string="Certificate", readonly=True)
    requirement = fields.Char("Requirement", required=True)
    requirement_details = fields.Char("Requirement Details", required=False)
    requirement_status = fields.Selection([('A', 'Achieved'), ('Y', 'Pending'), ('F', 'UnAchieved')], required=True,
                                          string="Requirement Status", default='Y')

    @api.model
    def default_get(self, fields):
        defaults = super(CertificateRequirementWizard, self).default_get(fields)
        active_certificate = self.env['legal.certificate'].browse(self._context.get('active_id'))

        if active_certificate:
            defaults.update({
                'certificate_name': active_certificate.id
            })
        return defaults

    def add_requirement(self):
        log_vals = {
            'certificate_name': self.certificate_name.id,
            'requirement': self.requirement,
            'requirement_details': self.requirement_details,
            'requirement_status': self.requirement_status
        }
        self.env['legal.certificate.requirements'].create(log_vals)
        return {'type': 'ir.actions.act_window_close'}


class CreateCertificateWizard(models.TransientModel):
    _name = 'certificate.add.wizard'
    _description = 'Add certificate wizard'

    certificate_name = fields.Char('Certificate Name', required=True, help='Full certificate name')
    relevant_act = fields.Char('Act/law', required=True, help='Act/law requiring the certificate')
    authority_name = fields.Many2one('legal.authority', required=True, readonly=True)
    renewal_cost = fields.Float(string='Current Renewal Cost', required=True)
    last_renewal_date = fields.Date('Last Renewal Date', required=True)
    next_renewal_date = fields.Date('Next Renewal Date(Months)', compute='_next_date_calc')
    renewal_frequency = fields.Integer('Renewal frequency(Months)', required=True)
    responsibility = fields.Many2one('hr.employee', string='Person Responsible', required=True)
    attachment = fields.Binary(string="Attachment", attachment=True)
    att_filename = fields.Char('Name of File')
    company_id = fields.Many2one('res.company', string="Company", readonly=True, required=True,
                                 default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', string="Currency", related='company_id.currency_id', required=True)

    @api.model
    def default_get(self, fields):
        defaults = super(CreateCertificateWizard, self).default_get(fields)
        active_authority = self.env['legal.authority'].browse(self._context.get('active_id'))

        if active_authority:
            defaults.update({
                'authority_name': active_authority.id
            })
        return defaults

    @api.depends('renewal_frequency', 'last_renewal_date')
    def _next_date_calc(self):
        for n in self:
            if n.renewal_frequency > 0 and n.last_renewal_date:
                n.next_renewal_date = n.last_renewal_date + relativedelta(months=n.renewal_frequency)
            else:
                n.next_renewal_date = False

    def add_certificate(self):
        log_vals = {
            'certificate_name': self.certificate_name,
            'relevant_act': self.relevant_act,
            'authority_name': self.authority_name.id,
            'renewal_cost': self.renewal_cost,
            'certificate_status': 'A',
            'last_renewal_date': self.last_renewal_date,
            'next_renewal_date': self.next_renewal_date,
            'renewal_frequency': self.renewal_frequency,
            'responsibility': self.responsibility.id,
            'attachment': self.attachment,
            'att_filename': self.att_filename,
            'company_id': self.company_id.id,
            'currency_id': self.currency_id.id
        }
        self.env['legal.certificate'].create(log_vals)
        return {'type': 'ir.actions.act_window_close'}


class CertificateRenewWizard(models.TransientModel):
    _name = "certificate.renew.wizard"
    _description = "Certificate Renewal Wizard"

    certificate_name = fields.Many2one('legal.certificate', string='Certificate', readonly=True)
    renewal_date = fields.Date(string='Renewal Date', default=datetime.today())
    next_renewal_date = fields.Date(string='Next Renewal Date', required=True, compute='_next_date_calc')
    renewal_cost = fields.Float(string='Current Renewal Cost', required=True)
    renewal_frequency = fields.Integer(visible=False)
    attachment = fields.Binary(string="Attachment", attachment=True)
    att_filename = fields.Char('Name of File')
    responsible_user_id = fields.Many2one('hr.employee', string='Person Responsible', required=True)
    certificate_requirements_ids = fields.One2many('legal.certificate.requirements', 'certificate_name',
                                                   string='Certificate Requirements', visible=False)

    @api.model
    def default_get(self, fields):
        defaults = super(CertificateRenewWizard, self).default_get(fields)
        active_certificate = self.env['legal.certificate'].browse(self._context.get('active_id'))

        if active_certificate:
            defaults.update({
                'certificate_name': active_certificate.id,
                'renewal_cost': active_certificate.renewal_cost,
                'responsible_user_id': active_certificate.responsibility,
                'renewal_frequency': active_certificate.renewal_frequency
            })
        return defaults

    @api.depends('renewal_frequency', 'renewal_date')
    def _next_date_calc(self):
        for n in self:
            if n.renewal_frequency and n.renewal_date:
                n.next_renewal_date = n.renewal_date + relativedelta(months=n.renewal_frequency)
            else:
                n.next_renewal_date = False

    def renew_certificate(self):
        self.ensure_one()
        # Update the certificate's fields based on wizard inputs
        self.certificate_name.write({
            'last_renewal_date': self.renewal_date,
            'next_renewal_date': self.next_renewal_date,
            'renewal_cost': self.renewal_cost,
            'certificate_status': 'A',

        })

        # Create a renewal log
        log_vals = {
            'certificate_name': self.certificate_name.id,
            'renew_date': self.renewal_date,
            'next_renew_date': self.next_renewal_date,
            'renewal_cost': self.renewal_cost,
            'responsibility': self.responsible_user_id.id,
            'attachment': self.attachment,
            'att_filename': self.att_filename
        }
        self.env['legal.certificate.history'].create(log_vals)

        return {'type': 'ir.actions.act_window_close'}


class CreateAuthorityWizard(models.TransientModel):
    _name = "legal.authority.wizard"
    _description = "add auth wizard"

    authority_name = fields.Char('Authority', required=True, help='Full authority name')
    authority_name_short_name = fields.Char('Authority Initials', default="Authority", required=True, help='Authority initials')
    authority_details = fields.Text('Authority Details', default="Acronym")
    authority_image = fields.Image(string="Image", widget='image')

    def add_authority(self):
        self.ensure_one()

        log_vals = {
            'authority_name': self.authority_name,
            'authority_name_short_name': self.authority_name_short_name,
            'authority_details': self.authority_details,
            'authority_image': self.authority_image
        }
        self.env['legal.authority'].create(log_vals)
        return {'type': 'ir.actions.act_window_close'}
