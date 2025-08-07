from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, date, timedelta


class SaleOrder(models.Model):
    """ Inherit Sale Order Model"""
    _inherit = "sale.order"

    fjo_no = fields.Char('FJO Number', readonly=True)
    fjo_state = fields.Selection([('new', 'New'), ('created', 'Created')],
                                 string='FJO state', readonly=True, default='new')

    def create_mo_fjo_sub(self):
        sub = self.env['fjo.sub'].search([('sale_order', '=', self.name)])
        if sub:
            return {
                'name': 'FJO Requests',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'fjo.sub',
                'domain': [('sale_order', '=', self.name)],
            }
        else:
            raise ValidationError('Sorry something went wrong. looks like the raised FJO had an issue')


class FjoSublist(models.Model):
    _name = 'fjo.sub'
    _description = 'FJO Sub list'
    _rec_name = 'product'

    parent_fjo = fields.Char('FJO Number', readonly=True)
    sub_fjo = fields.Char('Su FJO Number', readonly=True)
    product = fields.Many2one('product.product', string='Product', readonly=False)
    quantity = fields.Float(string='Quantity', readonly=False)
    sale_order = fields.Char('Sales Order', readonly=True)
    sales_person = fields.Char(string='Raised By', readonly=True)
    attachment = fields.Binary(string='FJO Attachment')
    raise_date = fields.Datetime(string='Create Date', readonly=True)
    customers = fields.Many2one('res.partner', string='Customer', readonly=True)
    customer = fields.Char(string='Customer')
    state = fields.Selection([('sent', 'Requested'), ('done', 'Completed')], string='Status')
    fjo_product = fields.Many2many('product.template', string='Stock FJO Products', readonly=True)

    def raise_stork_fjo_function(self):
        kit = self.env['mrp.bom'].search([('product_tmpl_id.name', '=', self.product.name)], limit=1)
        if kit.type == 'normal':
            return {
                'name': 'Raise An FJO',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'product.log',
                'domain': [('parent_id', '=', self.id)],
                'target': 'new',
                'context': {
                    'parent_id': self.id,
                },
            }
        else:
            raise ValidationError('Please note this product is a kit. Kindly raise the fjo from a sales order.')


class StorkFjo(models.TransientModel):
    _name = 'product.log'
    _description = 'Raise Stork Requisition'

    quantity = fields.Float(string='Qty', readonly=True)
    product = fields.Char(string='Product', readonly=True)
    parent_fjo = fields.Char('Parent FJO', readonly=True)
    sequence = fields.Integer('Sequence', default=1)
    available_item_ids = fields.Many2one('product.template', string='Product')
    requests_qty = fields.Integer(string='Request Quantity')
    customer = fields.Char(string='Customer')
    attachment = fields.Binary(string='FJO Attachment')
    customers = fields.Many2one('res.partner', string='Customer', readonly=True)
    product_code = fields.Char(string='Product code')

    @api.model
    def default_get(self, fields):
        res = super(StorkFjo, self).default_get(fields)
        if 'parent_id' in self.env.context:
            main_id = self.env.context['parent_id']
            main_record = self.env['fjo.sub'].browse(main_id)
            res['product'] = main_record.product.name
            res['product_code'] = main_record.product.default_code
            res['quantity'] = main_record.quantity
            res['customers'] = main_record.customers.id
        return res

    def create_mo(self):
        if self.product:
            next_fjo_number = self.env['ir.sequence'].next_by_code('fjo.number')
            self.parent_fjo = next_fjo_number
            item_id = self.env.context.get('parent_id')
            item = self.env['fjo.sub'].browse(item_id)
            item.parent_fjo = next_fjo_number
            item.sales_person = self.env.user.name
            item.raise_date = datetime.now()
            item.state = 'sent'
            # item.customer = self.customer
        for record in self:
            product_to_manufacture = self.env['product.product'].search([('name', '=', self.product),
                                                                         ('default_code', '=', self.product_code)])
            if self.parent_fjo:
                part1, part2 = self.parent_fjo.split('-')
            # Creating MO
            item_id = self.env.context.get('parent_id')
            item = self.env['fjo.sub'].browse(item_id)
            item.customer = item.customers.name
            p_type_id = product_to_manufacture.bom_ids.picking_type_id.id
            mo = self.env['mrp.production'].create({
                'picking_type_id': int(p_type_id),
                'location_src_id': product_to_manufacture.bom_ids.picking_type_id.default_location_src_id.id,
                'location_dest_id': product_to_manufacture.bom_ids.picking_type_id.default_location_dest_id.id,
                'fjo_number': part2,
                'product_id': product_to_manufacture.id,
                'quantity_requested': record.quantity,
                'product_qty': record.quantity,
                'product_uom_id': product_to_manufacture.uom_id.id,
                'attachment': item.attachment,
                'sub_fjo': f'SUB/FJO-{self.sequence}',
            })
            if mo.picking_type_id.sequence_code == 'PP':
                five_percent = mo.product_qty * 0.05
                mo.product_qty = mo.product_qty + five_percent + 10
            item_id = self.env.context.get('parent_id')
            item = self.env['fjo.sub'].browse(item_id)
            item.sub_fjo = f'SUB/FJO-{self.sequence}'
            # p_req = self.env['product.template'].search([('name', '=', record.product.name)])
            # item.fjo_product = [(4, p_req.id)]
            # record.quantity_requested = 0.00
            self.sequence += 1


class ManufacturingOrder(models.Model):
    """ Inherit Sale Order Model"""
    _inherit = "mrp.production"

    quantity_requested = fields.Float(string='Quantity Requested', readonly=True)
    sub_fjo = fields.Char(string='Sub FJO', readonly=True)
    attachment = fields.Binary(string='FJO attachment')
    fjo_remarks = fields.Text(string='Remarks')
    stores_comments = fields.Text('Stores Comments')
    fjo_state = fields.Selection([('new', 'New'), ('p_stores', 'Pending Stores Approval'),
                                  ('p_md', 'Pending Md Approval'), ('done', 'Done')],
                                 string='FJO State')

    def submit_fjo(self):
        template = self.env.ref('fjo_update.mail_template')
        email_body = f'To Stores ,<br>' \
                     f'Kindly note that an MO (Manufacturing Order) has been sent to you for approval' \
                     f'.<br> ' \
                     f'Click the link below to view the request' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards'
        template.write({'email_to': 'info@neiltd.com', 'subject': f'Manufacturing Order Approval Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'MO Approval Request')


class OrderLineModel(models.Model):
    """ Inherit Sale Order Model"""
    _inherit = "sale.order.line"
    fjo_state = fields.Selection([('new', 'New'), ('created', 'Created')],
                                 string='FJO state', readonly=True, default='new')
    bom_product = fields.Char(string='BOM Product', readonly=True)
    bom_type = fields.Char(string='BOM Type')

    def is_a_bom(self):
        if self.product_id.bom_ids:
            self.bom_product = self.product_id.bom_ids.product_tmpl_id.name
        else:
            self.bom_product = 'None_bom'

    def raise_fjo_function(self):
        self.is_a_bom()
        if not self.product_id.bom_ids:
            raise ValidationError('Please note that the product has no BOM')
        for bom in self.product_id.bom_ids:
            if bom.type == 'phantom':
                self.bom_type = 'Kit'
                return {
                    'name': 'Raise An FJO',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'parent.fjo',
                    'domain': [('sale_order_id', '=', self.order_id.name)],
                    'target': 'new',
                    'context': {
                        'parent_id': self.id,
                    },
                }
            elif bom.type == 'normal':
                self.bom_type = 'Manufacturing'
                return {
                    'name': 'Raise An FJO',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'parent.fjo',
                    'domain': [('sale_order_id', '=', self.order_id.name)],
                    'target': 'new',
                    'context': {
                        'parent_id': self.id,
                    },
                }


class AddingToBom(models.Model):
    """ Inherit Bom Order Model"""
    _inherit = "mrp.bom.line"

    request_quantity = fields.Float(string='S.O Qty', readonly=True)
    quantity_requested = fields.Float(string='Request Qty', default=lambda self: self.request_quantity)
    quantity_on_hand = fields.Float(string='On Hand', readonly=True)
    forecasted_quantity = fields.Float(string='Forecasted Qty', readonly=True)


class AddingToProduct(models.Model):
    """ Inherit Product.Product Model"""
    _inherit = "product.product"

    request_quantity = fields.Integer(string='Requested Quantity')
