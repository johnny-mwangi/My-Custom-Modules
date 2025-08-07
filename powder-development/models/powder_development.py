from odoo import models, fields, api, tools
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta
import base64
import os


class PowderSamplingDevelopment(models.Model):
    _name = 'powder.sampling'
    _description = 'Powder Sample Development Application'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = "id desc"

    state = fields.Selection([('new', 'New'), ('to_start', 'To Do'), ('in_progress', 'In Progress'),
                              ('create_coa', 'Create COA'), ('approve_coa', 'Approve COA'),
                              ('manufacturing', 'Sample Manufacturing'),
                              ('client_approval', 'Pending Client Approval'), ('done', 'Done'), ('cancel', 'Canceled')],
                             string='Status', default='new', tracking=True)
    reference = fields.Char(string='Reference Number', readonly=True)
    suggested_ref = fields.Char(string='Suggested Product Code')
    powder_finish = fields.Selection([('Texture', 'Texture'), ('Matt', 'Matt'), ('Gloss', 'Gloss'),
                                      ('semi_gloss', 'Semi Gloss'), ('Fine Texture', 'Fine Texture'),
                                      ('Antique', 'Antique')], string='Powder Finish', required=True)
    powder_use = fields.Selection([('interior', 'Interior'), ('exterior', 'Exterior')], string='Use', required=True)
    projected_qty = fields.Float(string='Projected Quantity', required=True)
    can_create_coa = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='COA Creation', default='no')
    source_reference = fields.Selection(
        [('ral', 'As Per RAL'), ('pantone', 'As Per Pantone'), ('sample', 'As Per Sample')],
        string='Reference', required=True)
    requestor = fields.Many2one('hr.employee', string='Requestor', required=True)
    request_date = fields.Date(string='Date Requested', readonly=True, default=lambda self: fields.Date.today())
    start_time = fields.Datetime(string='Start Time', readonly=True)
    end_time = fields.Datetime(string='Close Date', readonly=True)
    customer = fields.Many2one('res.partner', string='Customer', required=True)
    coa_attachment = fields.Binary(string='COA Attachment', readonly=True)
    product_name = fields.Char(string='Product Name', tracking=True)
    product_reference = fields.Char(string='Product Code', tracking=True)
    elimination_reason = fields.Text(string='Elimination Reason', tracking=True)
    client_comments = fields.Text(string='Client Remarks', tracking=True)
    sample_attachment = fields.Binary(string='Sample Attachment')
    counter = fields.Integer(compute='get_vendor_complaints')
    bom_counter = fields.Integer(compute='get_boms')
    mo_counter = fields.Integer(compute='get_mos')
    total_time = fields.Float(string='Time Taken')
    uom_id = fields.Many2one('uom.uom', string='Unit Of Measure', required=False)
    unit_of_measure = fields.Char(default='Kg', readonly=True)
    client_suggestion = fields.Char(string='Client Reference Number', required=True)
    coa_reason = fields.Text(string='Rejection Reason')
    item_ids = fields.One2many('raw.material.lines', 'certificate_ids', string='Parameters')
    powder_logo = fields.Binary(string='Powder Logo')
    client_approval_date = fields.Datetime(string='Client Approval Date', readonly=True)
    previous_code = fields.Char(string='Previous Reference')
    producing_quantity = fields.Float(string='Production Quantity')
    output = fields.Selection([('powder_&_swatch', 'Powder & Swatch'), ('swatch', 'Swatch Only')],
                              string='Output Requirement')
    # attachment = fields.Many2many('ir.attachment', string='Attachments')

    @api.model
    def set_powder_logo(self):
        module_path = os.path.dirname(__file__)
        img_path = os.path.join(module_path, 'static', 'img', 'powder_logo.png')
        with open(img_path, 'rb') as image_file:
            encoded_image = base64.b64encode(image_file.read())
            self.powder_logo = encoded_image

        return True

    def get_vendor_complaints(self):
        for vc in self:
            vcs = self.env['sampling.attempts'].search([('reference', '=', self.reference)])
            vc.counter = len(vcs)

    def get_boms(self):
        for vc in self:
            vcs = self.env['mrp.bom'].search([('product_tmpl_id.name', '=', self.product_name), ('active', '=', True),
                                              ('deprecated', '=', False)])
            vc.bom_counter = len(vcs)

    def get_mos(self):
        for mo in self:
            mos = self.env['mrp.production'].search([('sample_id', '=', self.id)])
            mo.mo_counter = len(mos)

    def submit_sampling_request(self):
        if self.projected_qty > 1:
            self.reference = self.env['ir.sequence'].next_by_code('sample.development')
            self.state = 'to_start'
            self.set_powder_logo()
            template = self.env.ref('powder-development.mail_template_main_powder')
            email_body = f'Powder Production Team,<br>' \
                         f'Kindly note that{self.requestor.name} has raised  a powder sample development ' \
                         f'request of number {self.reference}. <br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=powder.sampling'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'pc2@neiltd.com,powderprod@neiltd.com',
                            'subject': f'Sample Development Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'powder.sampling',
            }
        else:
            raise ValidationError('Projected quantity must be greater than zero')

    def action_send_reject_email(self):
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'Powder Production Team,<br>' \
                     f'Kindly note that{self.requestor.name} has rejected the powder sample ' \
                     f'request of number {self.reference} on behalf of the client.<br> ' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'pc2@neiltd.com,powderprod@neiltd.com',
                        'subject': f'Powder Sample Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_start_sample_development(self):
        if self.env.user.login == 'pc2@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            if self.product_name:
                self.start_time = datetime.now()
                self.state = 'in_progress'
            else:
                return {
                    'name': 'Start Sample Development',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'start.development',
                    'target': 'new',
                    'view_id': self.env.ref('powder-development.start_sample_development').id,
                    'context': {
                        'sample_id': self.id,
                    },
                }
        else:
            raise ValidationError('This activity can only be carried out by powder development team')

    # What happens if the sample request is to start
    def action_start_effect(self):
        self.state = 'in_progress'
        self.start_time = datetime.now()
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'To ERP System Admin,<br>' \
                     f'Please create a product of the following details:<br>' \
                     f'Product Name: <b>{self.product_name}</b><br>' \
                     f'Suggested Reference Number: <b>{self.reference}</b><br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'accounts02@neiltd.com, itadmin@neiltd.com',
                        'subject': f'Product Creation Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_eliminate_effect(self):
        self.state = 'cancel'
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'To {self.requestor.name},<br>' \
                     f'Please that your powder sampling request has been eliminated by the development team.' \
                     f'Elimination comments: <br>' \
                     f'{self.elimination_reason}' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.requestor.work_email,
                        'subject': f'Product Creation Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_finish_sample(self):
        transfer = self.env['stock.picking'].search([('origin', '=', self.reference)])
        if transfer:
            if self.env.user.login == 'pc2@neiltd.com' or self.env.user.login == 'info@neiltd.com':
                return {
                    'name': 'Mark As Done',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'start.development',
                    'target': 'new',
                    'view_id': self.env.ref('powder-development.product_reference_form_id').id,
                    'context': {
                        'sample_id': self.id,
                    },
                }
            else:
                raise ValidationError('Only the Powder Production Team can mark as done')
        else:
            raise ValidationError('Please make sure you have recorded and have transferred raw material used')

    def email_to_adjust_code(self):
        attempts = self.env['sampling.attempts'].search([('reference', '=', self.reference)])
        product = self.env['product.template'].search([('name', '=', self.product_name),
                                                       ('default_code', '=', self.reference)], limit=1)
        if product:
            template = self.env.ref('powder-development.mail_template_main_powder')
            email_body = f'To ERP System Admin,<br>' \
                         f'Please note that {self.product_name} product internal reference has been  updated.<br>' \
                         f'New internal reference is: <b>{self.product_reference}</b><br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=powder.sampling'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'accounts02@neiltd.com, itadmin@neiltd.com',
                            'subject': f'Product Creation Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            self.mark_as_done_effect()
        elif len(attempts) >= 1:
            product = self.env['product.template'].search([('name', '=', self.product_name),
                                                           ('default_code', '=', self.previous_code)], limit=1)
            product.default_code = self.product_reference
            template = self.env.ref('powder-development.mail_template_main_powder')
            email_body = f'To ERP System Admin,<br>' \
                         f'Please note that {self.product_name} product internal reference has been  updated.<br>' \
                         f'New internal reference is: <b>{self.product_reference}</b><br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=powder.sampling'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'accounts02@neiltd.com, itadmin@neiltd.com',
                            'subject': f'Product Creation Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            self.state = 'create_coa'
        else:
            self.state = 'create_coa'
            template = self.env.ref('powder-development.mail_template_main_powder')
            email_body = f'To ERP System Admin,<br>' \
                         f'Please create a product of the following details:<br>' \
                         f'Product Name: <b>{self.product_name}</b><br>' \
                         f'Internal Reference: <b>{self.product_reference}</b><br>' \
                         f'Click the link below for more details <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=powder.sampling'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'accounts02@neiltd.com, itadmin@neiltd.com',
                            'subject': f'Product Creation Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def mark_as_done_effect(self):

        if self.state == 'in_progress':
            product = self.env['product.template'].search([('name', '=', self.product_name),
                                                           ('default_code', '=', self.reference)])
            if product:
                if not product.bom_ids and self.bom_counter < 1:
                    self.total_time = (self.end_time - self.start_time).total_seconds() / 3600.0
                    routing = self.env['stock.picking.type'].search([('name', '=', 'Powder Making Production'),
                                                                     ('sequence_code', '=', 'PP')])
                    self.state = 'create_coa'
                    product.default_code = self.product_reference
                    self.env['mrp.bom'].create({
                        'product_tmpl_id': product.id,
                        'code': product.default_code,
                        'product_uom_id': product.uom_id.id,
                        'type': 'normal',
                        'product_qty': 1,
                        'ready_to_produce': 'asap',
                        'consumption': 'warning',
                        'picking_type_id': routing.id,
                        'active': False,
                        'deprecated': False
                    })
        else:
            product = self.env['product.template'].search([('name', '=', self.product_name),
                                                           ('default_code', '=', self.product_reference)])
            if product:
                self.state = 'create_coa'
                product.default_code = self.product_reference
                if not product.bom_ids and self.bom_counter < 1:
                    self.total_time = (self.end_time - self.start_time).total_seconds() / 3600.0
                    routing = self.env['stock.picking.type'].search([('name', '=', 'Powder Making Production'),
                                                                     ('sequence_code', '=', 'PP')])
                    self.env['mrp.bom'].create({
                        'product_tmpl_id': product.id,
                        'code': product.default_code,
                        'product_uom_id': product.uom_id.id,
                        'type': 'normal',
                        'product_qty': 1,
                        'ready_to_produce': 'asap',
                        'consumption': 'warning',
                        'picking_type_id': routing.id,
                        'active': False,
                        'deprecated': False
                    })
                    print(self.product_reference)
                    self.action_approval_effect()

            else:
                raise ValidationError('Looks like the ERP Admin did not create the product as '
                                      'requested or might have used a different name or reference')

    def action_approval_effect(self):
        product = self.env['product.template'].search([('name', '=', self.product_name),
                                                       ('default_code', '=', self.product_reference)])
        bom_id = self.env['mrp.bom'].search([('product_tmpl_id.name', '=', self.product_name), ('active', '=', False),
                                             ('deprecated', '=', False)], limit=1)
        bom_id.active = True
        product.bom_ids = [(4, bom_id.id)]

    def view_all_boms(self):
        return {
            'name': 'Sample Development BOMs',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'mrp.bom',
            'domain': [('product_tmpl_id.name', '=', self.product_name), ('active', '=', True),
                       ('deprecated', '=', False)],
        }

    def action_client_approval(self):
        return {
            'name': 'Approve Sample Development',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'start.development',
            'target': 'new',
            'view_id': self.env.ref('powder-development.client_approval_comments').id,
            'context': {
                'sample_id': self.id,
            },
        }

    # Function To Log The Rejections
    def logging_rejection(self):
        # for item in self.item_ids:
        #     item.unlink()
        self.previous_code = self.product_reference
        bom_id = self.env['mrp.bom'].search(
            [('product_tmpl_id.name', '=', self.product_name), ('active', '=', False),
             ('deprecated', '=', False)], limit=1)
        bom_id.deprecated = True
        time_taken = (self.end_time - self.start_time).total_seconds() / 3600.0
        if self.state == 'done':
            status = 'Approved'
        else:
            status = 'Declined'
        for record in self:
            log = {
                'reference': record.reference,
                'start_time': record.start_time,
                'end_time': record.end_time,
                'sample_attachment': record.sample_attachment,
                'action_time': datetime.now(),
                'time_taken': time_taken,
                'client_comments': record.client_comments,
                'state': status,
            }
            self.env['sampling.attempts'].create(log)

    def view_attempts_log(self):
        return {
            'name': 'Sample Development Attempts',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'sampling.attempts',
            'domain': [('reference', '=', self.reference)],
        }

    def create_a_coa(self):
        if self.env.user.login == 'pc2@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            self.mark_as_done_effect()
            self.can_create_coa = 'no'
            self.set_powder_logo()
            for record in self:
                main_record = self.env['certificate.analysis'].create({
                    'product_name': record.product_name,
                    'product_finish': record.powder_finish,
                    'reference': record.reference,
                    'lot_number': record.product_reference,
                    'powder_logo': record.powder_logo,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Appearance',
                    'methods': 'Visually the prepared panel should be free from pinholes, blisters and orange peels.',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Finish',
                    'methods': 'ASTM D1729.',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Spectrophotometer \nl (Color Comparison',
                    'methods': 'ASTM Test Method D2805 \nl'
                               'Δ∑ <= 1',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Specific gravity',
                    'methods': 'ASTM D-153(Range 1.2-1.7)',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Dry Film Thickness (DFT)',
                    'methods': 'ASTM D-7091',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Gloss @60°C \nl'
                                 'MAtt(<10+/-5G. U) \nl'
                                 'Semi-Gloss(10-70+/-5G. U)\nl'
                                 'High-Gloss(>70)',
                    'methods': 'ASTM D-523',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Adhesion',
                    'methods': 'ASTMD-3359 in 10x10 square lattice(1mmx1mm)',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Impact Resistance',
                    'methods': 'ASTMD 2794-69 Direct/Indirect impact test (1000gm wight to drop from a height of 60cm)',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Conical Mandrel',
                    'methods': 'ASTMD-522 1/78 to 1.5 inches, 3.2mm38.1mm(Bend Uniformly at 180°)',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Curing parameters',
                    'methods': '180°C-200°C at 13-18 minutes',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Solvent resistance rub test',
                    'methods': 'ASTM D4752 Acetone Test(MEK(methyl ethyl ketone) >= 3 rubs',
                    'certificate_ids': main_record.id,
                })
                self.env['certificate.items'].create({
                    'parameter': 'Pencil hardness test',
                    'methods': '1ISO15184- 98/mitsubishi std',
                    'certificate_ids': main_record.id,
                })
                # in charge
                self.env['in.charge'].create({
                    'designation': 'R&D IN CHARGE',
                    'name': 'Nancy Njuguna',
                    'incharge_ids': main_record.id,
                })
                self.env['in.charge'].create({
                    'designation': 'QC IN CHARGE',
                    'name': 'Rebecca Mukami',
                    'incharge_ids': main_record.id,
                })
                return {
                    'name': 'Certificate Of Analysis',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'certificate.analysis',
                    'res_id': main_record.id,
                }
        else:
            raise ValidationError('Only Powder production team can create a COA')

    def open_certificates(self):
        return {
            'name': 'Certificate Of Analysis',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'certificate.analysis',
            'domain': [('reference', '=', self.reference)],
        }

    def approve_coa(self):
        coa = self.env['certificate.analysis'].search([('reference', '=', self.reference),
                                                       ('state', '=', 'verification')])
        return {
            'name': 'Certificate Of Analysis',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'certificate.analysis',
            'res_id': coa.id,
        }

    def request_coa_approval(self):
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'To QC,<br>' \
                     f'Please note that a COA for powder sample development has ' \
                     f'been sent to you for approval.<br>' \
                     f'Click the link below to approve or reject <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'ims@neiltd.com',
                        'subject': f'Product Creation Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.state = 'approve_coa'

    def client_approval_request(self):
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'To {self.requestor.name},<br>' \
                     f'Please note that your powder sample development of number {self.reference},' \
                     f' has been completed.<br>' \
                     f'Click the link below to approve or reject the sample.<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.requestor.work_email,
                        'subject': f'Sample Development Completed',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.state = 'client_approval'

    def manufacturing_notification(self):
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'To Powder Production Team,<br>' \
                     f'Please note that COA for powder sample development of number {self.reference},' \
                     f' has been Approved.<br> ' \
                     f'You can now create a manufacturing order for the powder sample. <br>' \
                     f'Click the link below to create MO.<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'pc2@neiltd.com,powderprod@neiltd.com',
                        'subject': f'{self.reference} COA Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def rejected_coa(self):
        template = self.env.ref('powder-development.mail_template_main_powder')
        email_body = f'Powder Production Team,<br>' \
                     f'Kindly note that COA you sent for approval has been rejected by the QC.<br>' \
                     f'The reason stated is: {self.coa_reason}<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=powder.sampling'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'pc2@neiltd.com,powderprod@neiltd.com',
                        'subject': f'Sample Development Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def edit_product_details(self):
        if self.env.user.login == 'pc2@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Edit Product Details',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'start.development',
                'target': 'new',
                'view_id': self.env.ref('powder-development.adjust_product_details').id,
                'context': {
                    'sample_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to edit this details')

    def raise_requisition(self):
        if self.item_ids:
            picking = self.env['stock.picking.type'].search([('name', '=', 'Sampling Raw Materials'),
                                                             ('sequence_code', '=', 'PSRM/IN')])
            from_location = self.env['stock.location'].search([('name', '=', 'Sample Powder Raw Material Stock')])
            to_location = self.env['stock.location'].search([('name', '=', 'Sample Powder Development'),
                                                             ('usage', '=', 'internal')]
                                                            , limit=1)
            for requisition_pro in self:
                stock_picking = self.env['stock.picking'].create({
                    'picking_type_id': picking.id,
                    'location_id': from_location.id,
                    'location_dest_id': to_location.id,
                    'origin': requisition_pro.reference,
                })
                for line in requisition_pro.item_ids:
                    self.env['stock.move'].create({
                        'name': line.product_id.name,
                        'product_id': line.product_id.id,
                        'product_uom_qty': line.quantity,
                        'picking_id': stock_picking.id,
                        'product_uom': line.product_id.uom_id.id,
                        'location_id': from_location.id,
                        'location_dest_id': to_location.id,
                    })
                stock_picking.action_confirm()
                for each in requisition_pro.item_ids:
                    each.unlink()
                return {
                    'name': 'Raw Material Used',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'stock.picking',
                    'domain': [('origin', '=', self.reference)],
                }
        else:
            raise ValidationError('Please add some products')

    def check_requisition(self):
        return {
            'name': 'Raw Material Used',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'stock.picking',
            'domain': [('origin', '=', self.reference)],
        }

    # -----------------------------------------------------------------------------------------------------------
    # ---------------------------Creating A Manufacturing Order ------------------------------------------
    # -------------------------------------------------------------------------------------------------------------
    def create_sample_development_manufacturing_order(self):
        print('This is a big deal')
        return {
            'name': 'Manufacturing Quantity',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'start.development',
            'target': 'new',
            'view_id': self.env.ref('powder-development.manufacturing_quantity_form').id,
            'context': {
                'sample_id': self.id,
            },
        }

    def action_skip_mo_creation(self):
        self.state = 'client_approval'

    def create_bom(self):
        if self.state == 'in_progress':
            product = self.env['product.template'].search([('name', '=', self.product_name),
                                                           ('default_code', '=', self.reference)])
            if product:
                routing = self.env['stock.picking.type'].search([('name', '=', 'Powder Making Production'),
                                                                 ('sequence_code', '=', 'PP')])
                self.env['mrp.bom'].create({
                    'product_tmpl_id': product.id,
                    'code': product.default_code,
                    'type': 'normal',
                    'product_qty': 1,
                    'ready_to_produce': 'asap',
                    'consumption': 'warning',
                    'picking_type_id': routing.id,
                    'active': False,
                    'deprecated': False
                })
                self.action_approval_effect()
            else:
                raise ValidationError('Product is not created yet')
        else:
            product = self.env['product.template'].search([('name', '=', self.product_name),
                                                           ('default_code', '=', self.product_reference)])
            if product:
                routing = self.env['stock.picking.type'].search([('name', '=', 'Powder Making Production'),
                                                                 ('sequence_code', '=', 'PP')])
                self.env['mrp.bom'].create({
                    'product_tmpl_id': product.id,
                    'code': product.default_code,
                    'product_uom_id': product.uom_id.id,
                    'type': 'normal',
                    'product_qty': 1,
                    'ready_to_produce': 'asap',
                    'consumption': 'warning',
                    'picking_type_id': routing.id,
                    'active': False,
                    'deprecated': False
                })
                print(self.product_reference)
                self.action_approval_effect()
            else:
                raise ValidationError('Product is not created yet')


    def action_deactivate_bom(self):
        bom = self.env['mrp.bom'].search([('product_tmpl_id.name', '=', self.product_name), ('active', '=', True)
                                          ], limit=1)
        bom.active = False

    def view_sample_powder_production(self):
        return {
            'name': 'Manufacturing Orders',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'mrp.production',
            'domain': [('sample_id', '=', self.id)],
        }


class RawMaterialLineIds(models.Model):
    _name = 'raw.material.lines'
    _description = 'Powder Sample Development Raw Materials Lines'

    product_id = fields.Many2one('product.product', string='Product')
    product_forecast = fields.Float(string='Forecasted Quantity', related='product_id.virtual_available')
    quantity = fields.Float(string='Quantity')
    available_qty = fields.Float(string='Available Quantity', related='product_id.free_qty')
    uom = fields.Char(string='Unit Of Measure', related='product_id.uom_id.name')
    certificate_ids = fields.Many2one('powder.sampling', string='Parent product', required=True)


class MrpProductionConnection(models.Model):
    _inherit = 'mrp.production'

    sample_id = fields.Many2one('powder.sampling', string='Powder Sample ids')

