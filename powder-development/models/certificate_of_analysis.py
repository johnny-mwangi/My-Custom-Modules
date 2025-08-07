from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class CertificateOfAnalysis(models.Model):
    _name = 'certificate.analysis'
    _description = 'Powder Sample Development Certificate Of Analysis'
    _rec_name = 'reference'
    _order = "id desc"

    product_name = fields.Char(string='Product Name', readonly=True)
    reference = fields.Char(string='Reference')
    date_developed = fields.Date(string='Date', default=lambda self: fields.Date.today())
    lot_number = fields.Char(string='Lot Number')
    chem = fields.Selection([('Pure Polyester', 'Pure Polyester'),
                                  ('Epoxy Polyester', 'Epoxy Polyester')], string='Chemistry')
    product_finish = fields.Selection([('Texture', 'Texture'), ('Matt', 'Matt'),
                                       ('semi_gloss', 'Semi Gloss'), ('Gloss', 'Gloss'),
                                      ('Fine Texture', 'Fine Texture'), ('Antique', 'Antique')], string='Powder Finish')
    parameters_id = fields.One2many('certificate.items', 'certificate_ids', string='Parameters')
    responsible_id = fields.One2many('in.charge', 'incharge_ids', string='In Charge')
    state = fields.Selection([('new', 'New'), ('verification', 'Verification'), ('done', 'Approved'),
                              ('rejected', 'Rejected')], string='Status',
                             default='new')
    powder_logo = fields.Binary(string='Powder Logo')

    def send_for_approval(self):
        sample = self.env['powder.sampling'].search([('reference', '=', self.reference)], limit=1)
        is_signed = self.responsible_id.search([('designation', '=', 'R&D IN CHARGE'),
                                                ('incharge_ids', '=', self.id)], limit=1)
        if is_signed.sign and sample:
            self.state = 'verification'
            is_signed.date_signed = fields.date.today()
            sample.request_coa_approval()
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'powder.sampling',
            }
        else:
            raise ValidationError('Please add a digital signature')

    def approve_coa(self):
        sample = self.env['powder.sampling'].search([('reference', '=', self.reference)], limit=1)
        is_signed = self.responsible_id.search([('designation', '=', 'QC IN CHARGE'),
                                                ('incharge_ids', '=', self.id)], limit=1)
        if is_signed.sign and sample:
            self.state = 'done'
            is_signed.date_signed = fields.date.today()
            if sample.output == 'powder_&_swatch':
                sample.state = 'manufacturing'
                sample.manufacturing_notification()
            else:
                sample.state = 'client_approval'
                sample.client_approval_request()
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'powder.sampling',
            }
        else:
            raise ValidationError('Please add a digital signature')

    def reject_coa(self):
        is_signed = self.responsible_id.search([('designation', '=', 'QC IN CHARGE'),
                                                ('incharge_ids', '=', self.id)], limit=1)
        if is_signed.sign:
            return {
                'name': 'Reject COA',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'start.development',
                'target': 'new',
                'view_id': self.env.ref('powder-development.coa_rejection_wizard').id,
                'context': {
                    'coa_id': self.id,
                },
            }
        else:
            raise ValidationError('Please add a digital signature')

    def reject_coa_effect(self):
        sample = self.env['powder.sampling'].search([('reference', '=', self.reference)], limit=1)
        is_signed = self.responsible_id.search([('designation', '=', 'QC IN CHARGE')])
        if sample:
            self.state = 'new'
            is_signed.date_signed = fields.date.today()
            sample.rejected_coa()


class CertificateParameters(models.Model):
    _name = 'certificate.items'
    _description = 'Powder Sample Development Certificate Of Analysis'

    parameter = fields.Text(string='Test Parameter')
    methods = fields.Text(string='Test Method/Specification')
    result = fields.Text(string='Result')
    certificate_ids = fields.Many2one('certificate.analysis', string='Parent product', required=True)


class InCharge(models.Model):
    _name = 'in.charge'
    _description = 'People In Charge'

    designation = fields.Char(string='Designation', readonly=True)
    name = fields.Char(string='Name', readonly=True)
    sign = fields.Binary(string='Sign')
    date_signed = fields.Date(string='Date', readonly=True)
    incharge_ids = fields.Many2one('certificate.analysis', string='In Charge', required=True)



