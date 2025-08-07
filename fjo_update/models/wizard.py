from datetime import datetime

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ProductSelection(models.TransientModel):
    _name = "product.selection"
    _description = 'Allow user select the product they want to raise FJO for.'
    sub_fjo = fields.Char('Sub Fjo Number', default=lambda self: self.env['ir.sequence'].next_by_code('fjo.sub'),
                          readonly=True)

    # available_item_ids = fields.Many2one('sale.order.line', string='Available Products')
    available_item_ids = fields.Many2one('product.template', string='Available Products',
                                         domain="[('id', 'in', item_ids)]")
    item_ids = fields.Many2many('product.template', compute='compute_available_item_ids')
    # available_item_ids = fields.Many2one('product.log', string='Available Products'
    #                                      , domain=lambda self: [('fjo', '=', self.sale_order)])
    quantity = fields.Float(string='Quantity Requested', readonly=True)
    available_quantity = fields.Float(string='Available Quantity', readonly=True)
    forecast = fields.Float(string='Forecasted Qty', readonly=True)
    addons_id = fields.Many2one('parent.fjo', string='Parent')
    sale_order = fields.Char('product', related='addons_id.product')

    @api.depends('addons_id')
    def compute_available_item_ids(self):
        print('The program is running')
        print(self.sale_order)
        if not self.addons_id:
            product_itself = self.env['product.template'].search([('name', '=', self.sale_order)])
            print('This is the product it self')
            print(product_itself)
            if product_itself.bom_ids:
                order_lines = product_itself.bom_ids.bom_line_ids.mapped('product_id.product_tmpl_id')
                self.available_item_ids = order_lines
            else:
                self.available_item_ids = product_itself
        else:
            print('John you are in total mess')


class ParentSourceFjo(models.Model):
    _name = 'parent.fjo'

    parent_fjo = fields.Char('Parent FJO', readonly=True)
    fjo_addons = fields.One2many('product.selection', 'addons_id', string='FJO Addons')
    product_ids = fields.Many2many('mrp.bom', string='Available Products')
    sequence = fields.Integer('Sequence', default=1)
    sale_order_id = fields.Char(string='Sale Order Number', readonly=True)
    product = fields.Char(string='Product', readonly=True)
    attachment = fields.Binary(string='FJO attachment')
    fjo_remarks = fields.Text(string='Remarks')
    bom_type = fields.Char(string='BOM Type')
    available_item_ids = fields.Many2many('mrp.bom.line', string='Available Products',
                                          domain="[('bom_id.product_tmpl_id.name', '=', product),"
                                                 "('bom_id.product_tmpl_id.active', '=', True)]")
    non_bom = fields.Many2many('product.template', string='Available Products',
                               domain="[('name', '=', context.get('product'))]")
    manufactured_product = fields.Many2many('product.product', string='Available Products',
                                            domain="[('name', '=', product),"
                                                   "('active', '=', True)]")
    bom_product = fields.Char(string='BOM Product?', readonly=True)

    @api.depends('available_item_ids')
    @api.onchange('available_item_ids')
    def get_quantity(self):
        for each in self.available_item_ids:
            item_id = self.env.context.get('parent_id')
            item = self.env['sale.order.line'].browse(item_id)
            # Set the requested quantity
            each.request_quantity = item.product_uom_qty * each.product_qty
            # set the Quantity on Hand
            product_itself = self.env['product.template'].search([('name', '=', each.product_id.name),
                                                                  ('default_code', '=', each.product_id.default_code)])
            each.quantity_on_hand = product_itself.qty_available
            # Set the forecasted quantity
            each.forecasted_quantity = product_itself.virtual_available

    # Auto set quantity requested
    def get_quantity_pro(self):
        for each in self.available_item_ids:
            item_id = self.env.context.get('parent_id')
            item = self.env['sale.order.line'].browse(item_id)
            each.quantity_requested = item.product_uom_qty * each.product_qty

    @api.model
    def default_get(self, fields):
        res = super(ParentSourceFjo, self).default_get(fields)
        if 'parent_id' in self.env.context:
            main_id = self.env.context['parent_id']
            main_record = self.env['sale.order.line'].browse(main_id)
            res['bom_product'] = main_record.bom_product
            res['sale_order_id'] = main_record.order_id.name
            res['product'] = main_record.product_id.name
            res['bom_type'] = main_record.bom_type
        return res

    # @api.model
    def update_fjo_create(self, vals):
        if vals.get('parent_fjo') is None:
            vals['parent_fjo'] = self.env['ir.sequence'].next_by_code('fjo.number')
        return super(ParentSourceFjo, self).create(vals)

    @api.model
    def _compute_available_item_ids(self):
        item_id = self.env.context.get('parent_id')
        item = self.env['sale.order'].browse(item_id)
        if item:
            available_products = item.order_line.mapped('product_id')
            self.product_ids = [(6, 0, available_products.ids)]

    def create_mo(self):
        if self.available_item_ids:
            home = self.env['sale.order'].search([('name', '=', self.sale_order_id)])
            sub_items = self.env['fjo.sub'].search([('sale_order', '=', self.sale_order_id)])
            p_fjo = self.env['fjo.sub'].search([('sale_order', '=', self.sale_order_id)], limit=1)
            if sub_items:
                max_sequence = float('-inf')
                for each in sub_items:
                    a_part, b_part = each.sub_fjo.split('-')
                    sequence = int(b_part)
                    if sequence > max_sequence:
                        max_sequence = sequence
                self.sequence = max_sequence + 1
                self.parent_fjo = p_fjo.parent_fjo
            else:
                self.sequence = 1
                next_fjo_number = self.env['ir.sequence'].next_by_code('fjo.number')
                self.parent_fjo = next_fjo_number
            for record in self.available_item_ids:
                self.get_quantity()
                part1, part2 = self.parent_fjo.split('-')
                master = self.env['fjo.sub'].create({
                    'parent_fjo': self.parent_fjo,
                    'product': record.product_id.id,
                    'quantity': record.quantity_requested,
                    'sub_fjo': f'SUB/FJO-{self.sequence}',
                    'sale_order': self.sale_order_id,
                    'sales_person': self.env.user.name,
                    'customer': home.partner_id.name,
                    'raise_date': datetime.now(),
                    'state': 'sent',
                })
                # Creating MO
                p_type_id = record.product_id.bom_ids.picking_type_id.id
                mo = self.env['mrp.production'].create({
                    'picking_type_id': int(p_type_id),
                    'location_src_id': record.product_id.bom_ids.picking_type_id.default_location_src_id.id,
                    'location_dest_id': record.product_id.bom_ids.picking_type_id.default_location_dest_id.id,
                    'fjo_number': part2,
                    'product_id': record.product_id.id,
                    'quantity_requested': record.quantity_requested,
                    'product_qty': record.quantity_requested,
                    'product_uom_id': record.product_id.uom_id.id,
                    'sub_fjo': f'SUB/FJO-{self.sequence}',
                    'fjo_state': 'new',
                    # 'customer': home.partner_id.name,
                    'attachment': self.attachment,
                    'fjo_remarks': self.fjo_remarks,
                    })
                if mo.picking_type_id.sequence_code == 'MO':
                    five_percent = mo.porduct_qty * 0.05
                    mo.porduct_qty = mo.porduct_qty + five_percent + 10
                home.fjo_state = 'created'
                self.sequence += 1
                record.quantity_requested = 0.00
            home.fjo_state = 'created'
            home.fjo_no = self.parent_fjo
            item_id = self.env.context.get('parent_id')
            item = self.env['sale.order.line'].browse(item_id)
            item.fjo_state = 'created'
            return {
                'name': 'Sales Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'sale.order',
                'res_id': home.id,
            }
        elif self.manufactured_product:
            home = self.env['sale.order'].search([('name', '=', self.sale_order_id)])
            sub_items = self.env['fjo.sub'].search([('sale_order', '=', self.sale_order_id)])
            p_fjo = self.env['fjo.sub'].search([('sale_order', '=', self.sale_order_id)], limit=1)
            if sub_items:
                max_sequence = float('-inf')
                for each in sub_items:
                    a_part, b_part = each.sub_fjo.split('-')
                    sequence = int(b_part)
                    if sequence > max_sequence:
                        max_sequence = sequence
                self.sequence = max_sequence + 1
                self.parent_fjo = p_fjo.parent_fjo
            else:
                self.sequence = 1
                next_fjo_number = self.env['ir.sequence'].next_by_code('fjo.number')
                self.parent_fjo = next_fjo_number
            for record in self:
                part1, part2 = self.parent_fjo.split('-')
                master = self.env['fjo.sub'].create({
                    'parent_fjo': self.parent_fjo,
                    'product': record.manufactured_product.id,
                    'quantity': record.manufactured_product.request_quantity,
                    'sub_fjo': f'SUB/FJO-{self.sequence}',
                    'sale_order': record.sale_order_id,
                    'sales_person': self.env.user.name,
                    'customer': home.partner_id.name,
                    'raise_date': datetime.now(),
                    'state': 'sent',
                })
                # Creating MO
                p_type_id = record.manufactured_product.bom_ids.picking_type_id.id
                mo = self.env['mrp.production'].create({
                    'picking_type_id': int(p_type_id),
                    'location_src_id': record.manufactured_product.bom_ids.picking_type_id.default_location_src_id.id,
                    'location_dest_id': record.manufactured_product.bom_ids.picking_type_id.default_location_dest_id.id,
                    'fjo_number': part2,
                    'product_id': record.manufactured_product.id,
                    'quantity_requested': record.manufactured_product.request_quantity,
                    'product_qty': record.manufactured_product.request_quantity,
                    'product_uom_id': record.manufactured_product.uom_id.id,
                    'sub_fjo': f'SUB/FJO-{self.sequence}',
                    'fjo_state': 'new',
                    # 'customer': home.partner_id.name,
                    'attachment': self.attachment,
                    'fjo_remarks': self.fjo_remarks,
                })
                if mo.picking_type_id.sequence_code == 'PP':
                    five_percent = mo.product_qty * 0.05
                    mo.product_qty = mo.product_qty + five_percent + 10
                home.fjo_state = 'created'
                self.sequence += 1
                record.manufactured_product.request_quantity = 0.00
            home.fjo_state = 'created'
            home.fjo_no = self.parent_fjo
            item_id = self.env.context.get('parent_id')
            item = self.env['sale.order.line'].browse(item_id)
            item.fjo_state = 'created'
            return {
                'name': 'Sales Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'sale.order',
                'res_id': home.id,
            }



class MoApprovalModel(models.TransientModel):
    _name = "mo.approval"
    _description = 'FJO stores approval'

    comments = fields.Text('Stores Approval Comments')

    def approve(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.approval_state = 'p_approval'
        item.fjo_state = 'done'
        item.stores_comments = self.comments
        # item.mo_approval_request_email()

    def rejected_mo(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.fjo_state = 'new'
        item.stores_comments = self.comments

