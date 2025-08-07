from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import timedelta, datetime


class VerificationForm(models.Model):
    _name = 'verification.form'
    _description = 'Product Verification Form'

    parent_dnd = fields.Char(string='Product Number', readonly=True)
    product_name = fields.Char(string='Product Name', readonly=True)
    verification_date = fields.Date(string='Verification Date', default=lambda self: fields.Date.today())
    revision_number = fields.Integer(string='Revision Number')
    status = fields.Selection([('verification', 'Verification'), ('approval', 'Approval'),
                               ('approved', 'Approved')],default='verification', string='Status')
    verification_id = fields.One2many('verification.details', 'verification_ids', string='Verification Details')

    @api.model
    def default_get(self, fields):
        res = super(VerificationForm, self).default_get(fields)
        if 'verification_id' in self.env.context:
            main_id = self.env.context['verification_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
            res['product_name'] = main_record.product_name
        return res

    def action_validate(self):
        self.write({'status': 'approval'})
        main_dnd = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        if main_dnd:
            main_dnd.state = 'approve_verification'
            main_dnd.top_man_verification_approval()
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': main_dnd.id,
            }

    def action_approved(self):
        self.write({'status': 'approved'})
        main_dnd = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        if main_dnd:
            main_dnd.state = 'p_client_approval'
            main_dnd.available_cad_cam_mass_task()
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': main_dnd.id,
            }

    def action_decline(self):
        return {
            'name': 'Point Of Failure',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'validation.point',
            'view_id': self.env.ref('nei-dnd.pont_of_failure_form').id,
            'target': 'new',
            'context': {
                'validation_id': self.id,
            },
        }


class VerificationDetails(models.Model):
    _name = 'verification.details'
    _description = 'Product Verification Details'

    requirement = fields.Char(string='Inputs Requirements')
    complies = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='Design Complies (Yes/No)', required=False)
    comments = fields.Text(string='Comments')
    verification_ids = fields.Many2one('verification.form', string='Verification IDs')


class VerificationPoint(models.Model):
    _name = 'validation.point'
    _description = 'Point of failure'

    comments = fields.Text(string='Verification Failure Comments')
    state = fields.Selection([('new', 'New Design'),
                              ('inputs', 'Design Changes'),
                              ('p_creation', 'Prototype Error'),
                              ('rejected', 'Terminated By Client')],
                             string="Rejection Reason")

    def confirm_point(self):
        if self.state and self.comments:
            item_id = self.env.context.get('validation_id')
            item = self.env['dnd.stages'].browse(item_id)
            main_dnd = self.env['dnd.main'].search([('dnd_no', '=', item.parent_dnd)], limit=1)
            if main_dnd:
                main_dnd.state = self.state
                main_dnd.comments = self.comments
                return {
                    'name': 'D&D Home',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.main',
                    'res_id': main_dnd.id,
                }
        else:
            raise ValidationError('Please indicate rejection reason')


class ValidationForm(models.Model):
    _name = 'validation.form'
    _description = 'Product Validation Form'

    parent_dnd = fields.Char(string='Product Number', readonly=True)
    product_name = fields.Char(string='Product Name', readonly=True)
    submission_date = fields.Date(string='Submission Date', default=lambda self: fields.Date.today())
    revision_number = fields.Integer(string='Revision Number')
    attachment = fields.Binary(string='Client Feedback Attachment')

    @api.model
    def default_get(self, fields):
        res = super(ValidationForm, self).default_get(fields)
        if 'validation_id' in self.env.context:
            main_id = self.env.context['validation_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
            res['product_name'] = main_record.product_name
        return res

    def action_validate(self):
        if self.attachment:
            main_dnd = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
            if main_dnd:
                main_dnd.state = 'cad_mass'
                main_dnd.available_cad_cam_mass_task()
                return {
                    'name': 'D&D Home',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.main',
                    'res_id': main_dnd.id,
                }
        else:
            raise ValidationError('Please note that an attachment is required to confirm validation')

    def action_decline(self):
        return {
            'name': 'Point Of Failure',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'validation.point',
            'view_id': self.env.ref('nei-dnd.pont_of_failure_form').id,
            'target': 'new',
            'context': {
                'validation_id': self.id,
            },
        }

    # validation_id = fields.One2many('verification.details', 'validation_ids', string='Validation Details')


# class ValidationDetails(models.Model):
#     _name = 'validation.details'
#     _description = 'Product Validation Details'
#
#     test_done = fields.Char(string='Test Done')
#     results = fields.Char(string='Results', required=True)
#     comments = fields.Text(string='Comments')
#     verification_ids = fields.Many2one('prototype', string='Verification IDs')

