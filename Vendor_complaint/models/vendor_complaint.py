from odoo import models, fields, api


class VendorComplaint(models.Model):
    _name = 'vendor.complaint'
    _description = 'Vendor Complaint Form'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference_no'

    state = fields.Selection([('new', 'New'), ('done', 'Sent')], string='Status', default='new', tracking=True)
    employee_id = fields.Many2one('hr.employee', string='Employee Name', required=True)
    reference_no = fields.Char(string='Reference Number', readonly=True)
    vendor = fields.Many2one('res.partner', string='Vendor', readonly=True)
    parent_id = fields.Many2one('stock.picking', string='Parent')
    product_id = fields.Many2one('search.product', string='Product', domain="[('picking_id.id', '=', parent_id)]",
                                 required=True)
    quantity = fields.Float(string='Quantity', related='product_id.quantity')
    internal_reference = fields.Char(string='Internal Reference', related='product_id.internal_reference')
    reason = fields.Selection([('Incorrect Quantity Delivered', 'Incorrect Quantity Delivered'),
                               ('Not Meeting Quality Standards', 'Not Meeting Quality Standards'),
                               ('Wrong Item Delivered', 'Wrong Item Delivered')], string='Reason'
                              , required=True)
    product_type = fields.Selection([('consu', 'Consumable'), ('service', 'Service'), ('product', 'Storable Product')],
                                    string='Product Type', related='product_id.product_type')
    remarks = fields.Text(string='Remarks')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'record_id' in self.env.context:
            main_id = self.env.context['record_id']
            main_record = self.env['stock.picking'].browse(main_id)
            res['parent_id'] = main_record.id
            res['vendor'] = main_record.partner_id.id
        return res

    def submit_complaint(self):
        self.reference_no = self.env['ir.sequence'].next_by_code('vendor.comp')
        self.state = 'done'
        template = self.env.ref('Vendor_complaint.mail_template_vendor_complaint')
        email_body = f'Dear Procurement Manager ,<br>' \
                     f'Kindly note that {self.employee_id.name} has raised a vendor complaint request ' \
                     f'for {self.product_id.product_name} supplied by {self.vendor.name}. <br>' \
                     f'The stated reason is {self.reason}' \
                     f'<br>Kind regards<br>' \
                     f'{self.employee_id.name}'
        template.write({'email_from': 'info@neiltd.com', 'email_to': 'procurement@neiltd.com',
                        'email_cc': 'stores@neiltd.com',
                        'subject': f'Meeting Attendance Invite',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)


class RaiseVendorComplaint(models.Model):
    _inherit = 'stock.picking'
    product_state = fields.Selection([('not', 'Not'), ('created', 'Created')], string='Product_id',
                                     default='not')
    can_raise = fields.Boolean(related='picking_type_id.allow_raising_complaint', string='Can Raise')
    counter = fields.Integer(compute='get_vendor_complaints')

    def get_vendor_complaints(self):
        for vc in self:
            vcs = self.env['vendor.complaint'].search([('parent_id', '=', self.id)])
            vc.counter = len(vcs)

    def action_raise_vendor_complaint(self):
        if self.product_state == 'created':
            print('This is done')
        else:
            self.product_state = 'created'
            for each in self.move_ids_without_package:
                self.env['search.product'].create({
                    'product_name': each.product_id.name,
                    'product_id': each.product_id.id,
                    'picking_id': self.id,
                    'product_type': each.product_id.detailed_type,
                    'quantity': each.product_uom_qty,
                    'internal_reference': each.product_id.default_code,
                })
        return {
            'name': 'Raise A Vendor Complaint',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'vendor.complaint',
            'view_id': self.env.ref('Vendor_complaint.vendor_complaint_form_id').id,
            'context': {
                'record_id': self.id,
            }
        }

    def vendor_complaint_history(self):
        return {
            'name': 'Raise A Vendor Complaint',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'vendor.complaint',
            'domain': [('parent_id', '=', self.id)],
        }


class VendorComplaint(models.Model):
    _name = 'search.product'
    _description = 'Product Selector'
    _rec_name = 'product_name'

    product_name = fields.Char('product Name')
    product_id = fields.Integer('product_id')
    quantity = fields.Float('Quantity')
    internal_reference = fields.Char('Internal Reference')
    product_type = fields.Selection([('consu', 'Consumable'), ('service', 'Service'), ('product', 'Storable Product')],
                                    string='Product Type')
    picking_id = fields.Many2one('stock.picking', string='Source Transfer')

    def name_get(self):
        result = []
        for record in self:
            name = record.product_name or 'Unnamed Product'
            result.append((record.id, name))
        return result


class RaingComplaintModel(models.Model):
    _inherit = 'stock.picking.type'

    allow_raising_complaint = fields.Boolean('Allow Raising Vendor Complaint')


class VendorComplaintAnalysis(models.Model):
    _inherit = 'res.partner'

    counter = fields.Integer(compute='get_vendor_complaints')

    def get_vendor_complaints(self):
        for vc in self:
            vcs = self.env['vendor.complaint'].search([('vendor.name', '=', self.name)])
            vc.counter = len(vcs)

    def vendor_complaint_analysis(self):
        return {
            'name': 'Raise A Vendor Complaint',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'vendor.complaint',
            'domain': [('vendor.name', '=', self.name)],
        }

