from odoo.exceptions import ValidationError

from odoo import api, fields, models, http


class PpeIssuance(models.Model):
    _name = "ppe.management"
    _description = 'PPE Issuance Record'
    _rec_name = 'sr_no'

    employee = fields.Many2one('hr.employee', string='Employee Name', required=True)
    department = fields.Many2one('hr.department', string='Department',
                                 readonly=True, related='employee.department_id')
    hr_comments = fields.Text('HR Comments')
    issued_by = fields.Many2one('hr.employee', string='Issued By')
    emp_no = fields.Char(string='Employee Number', required=False)
    designation = fields.Char(string='Designation', related='employee.job_title', readonly=True)
    ppe_items = fields.One2many('ppe.issued', 'owner_record_id', string='PPE Issued')
    connection_id = fields.Integer('connector ID')
    counter = fields.Integer(compute='_get_purchase_order_count')
    # transfer_initiated = fields.Boolean(default=False)
    sequence = fields.Char(string='Sequence', readonly=True, copy=False)
    sr_no = fields.Char(string='Sr No', required=True, copy=False, readonly=True, index=True,
                        default=lambda self: self.env['ir.sequence'].next_by_code('product.serial.number'))
    status = fields.Selection([('new', 'New'), ('hr', 'Pending HR Approval'),
                               ('p_issuance', 'Pending Issuance'), ('issued', 'Confirmed'), ('rejected', 'Rejected')],
                              default='new')
    # transfer fields
    source_location_id = fields.Many2one('stock.location', 'source',
                                         default=lambda self: self.warehouse_stock())
    # destination_location_id = 70
    destination = fields.Many2one('stock.location', 'source',
                                  default=lambda self: self.source_type())
    picking_type_id = fields.Many2one('stock.picking.type', 'Purchase Operation Type',
                                      default=lambda self: self._default_picking_type())
    transfer_initiated = fields.Boolean(default=False)

    @api.model
    def _default_picking_type(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.env.context.get('company_id') or self.env.user.company_id.id
        types = type_obj.search([('code', '=', 'internal'), ('sequence_code', '=', "PPE/OUT")])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
        return types[:1]

    @api.model
    def source_type(self):
        type_obj = self.env['stock.location']
        types = type_obj.search([('name', '=', 'Employees PPE'), ('usage', '=', 'internal')])
        return types[:1]


    @api.model
    def warehouse_stock(self):
        type_obj = self.env['stock.location']
        types = type_obj.search([('name', '=', 'Stock'), ('usage', '=', 'internal')])
        return types[:1]

    def request_ppe(self):
        self.status = 'hr'
        self.request_email()

    def hr_approval(self):
        if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            self.status = 'p_issuance'
            self.send_email_store()

    def reject(self):
        if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            self.status = 'rejected'
            self.reject_mail()

    def transfer(self):
        type_obj = self.env['ppe.admins']
        types = type_obj.search([('admin_name', '=', self.env.uid)])

        if types:
            created_pickings = self.env['stock.picking']

            for requisition in self:
                for line in requisition.ppe_items:
                    # Create a new stock picking (transfer) for each unique product and person
                    stock_picking = self.env['stock.picking'].create({
                        'picking_type_id': self.picking_type_id.id,
                        'location_id': 8,
                        'location_dest_id': self.destination.id,
                        'origin': self.sr_no,
                        'employee_name': line.issued_to.name,  # Use the first item's issued_to
                        'filter': self.id,
                    })

                    # Create stock moves for the items related to this product and person
                    stock_move = self.env['stock.move'].create({
                        'name': line.ppe_name.name,
                        'product_id': line.ppe_name.id,
                        'product_uom_qty': line.quantity,
                        'product_uom': line.uom_id.id,
                        'location_id': 8,
                        'location_dest_id': self.destination.id,
                        'picking_id': stock_picking.id,
                    })
                    line.write({
                        'transfer_id': stock_picking.id
                    })
                    stock_picking.action_confirm()
                created_pickings += stock_picking
            stock_picking.action_confirm()
            self.status = 'issued'
            return created_pickings
        else:
            raise ValidationError('You can not perform this action')

    def action_open_transfer(self):
        self.ensure_one()
        return {
            'name': 'PPE ISSUANCE',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form,kanban',
            'res_model': 'stock.picking',
            'domain': [('filter', '=', self.id)],
        }
        # domain = [('filter', '=', self.id)]
        # stock_picking_records = self.env['stock.picking'].search(domain)
        #
        # if stock_picking_records:
        #     action = self.env.ref('stock.action_picking_tree_all').read()[
        #         0]
        #     action['domain'] = [('id', 'in', stock_picking_records.ids)]
        #     return action

    def _get_purchase_order_count(self):
        for po in self:
            po_ids = self.env['stock.picking'].search([('filter', '=', po.id)])
            po.counter = len(po_ids)

    # Emails
    def request_email(self):
        template = self.env.ref('ppe-management.mail_template_ppe')
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'hr@neiltd.com, admin@neiltd.com',
                        'subject': f'PPE Request- {self.id}',
                        'body_html': f'Dear Dennis,<br>'
                                     f'Please note that {self.employee.name} '
                                     f'has raised a PPE request.'
                                     f'Please click the link below to approve or reject the request'
                                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=ppe.management'
                                     f'<br>Kind regards<br> {self.employee.name}'})
        template.send_mail(self.id, force_send=True)

    def reject_mail(self):
        template = self.env.ref('ppe-management.mail_template_ppe')
        template.write({'email_to': {self.employee.work_email},
                        'email_from': 'info@neiltd.com',
                        'subject': f'PPE Request- {self.id}',
                        'body_html': f'Dear {self.employee.name} ,<br>'
                                     f'Please note that your PPE request '
                                     f'has been rejected by HR.<br>'
                                     f'HR Comments: {self.hr_comments}<br>'
                                     f'Please click the link below to view the request'
                                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=ppe.management'
                                     f'<br>Kind regards<br> Nationwide HR'})
        template.send_mail(self.id, force_send=True)

    def send_email_store(self):
        template = self.env.ref('ppe-management.mail_template_ppe')
        template.write({'email_to': 'stores1@neiltd.com,stores@neiltd.com',
                        'email_from': 'info@neiltd.com',
                        'subject': f'PPE Request- {self.id}',
                        'body_html': f'Dear Kelvin,<br>'
                                     f'Please note that a PPE request  raised by {self.employee.name} '
                                     f'has been approved by HR.<br>'
                                     f'HR Comments: {self.hr_comments}<br>'
                                     f'Please click the link below to view the request'
                                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=ppe.management'
                                     f'<br>Kind regards<br> {self.employee.name}'})
        template.send_mail(self.id, force_send=True)

        # make Issued_By field required

    @api.constrains('status', 'issued_by')
    def _check_issued_by_required(self):
        for record in self:
            if record.status == 'issued' and not record.issued_by:
                raise ValidationError("Please input the Issued By field.")


# Request Model
class PpeRequest(models.Model):
    _name = "ppe.admins"
    _description = 'PPE Issuance Admins'

    admin_name = fields.Many2one('res.users', string='Name')
    granted_by = fields.Many2one('res.users', string='Access Granted By', default=lambda self: self.env.user,
                                 readonly=True)
    access_date = fields.Date('Added On', readonly=True, default=lambda self: fields.Date.today())
