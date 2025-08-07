from odoo import models, fields, api

class Order(models.Model):
    _name = 'company_x.order'
    _description = 'Customer Order Manager model'

    name = fields.Char(string="Order Reference", required=True, copy=False, readonly=True, default=lambda self: self.env['ir.sequence'].next_by_code('company_x.order'))
    customer_id = fields.Many2one('res.partner', string="Customer", required=True)
    order_date = fields.Datetime(string="Order Date", default=fields.Datetime.now)
    order_lines = fields.One2many('company_x.order.line', 'order_id', string="Order Lines")
    total_amount = fields.Float(string="Total Amount", compute="_compute_total", store=True)
    advance_payment = fields.Float(string="Advance Payment", compute="_compute_advance", store=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('delivered', 'Delivered'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ], string="Status", default='draft')

    @api.depends('order_lines')
    def _compute_total(self):
        for order in self:
            order.total_amount = sum(order.order_lines.mapped('subtotal'))

    @api.depends('total_amount')
    def _compute_advance(self):
        for order in self:
            order.advance_payment = order.total_amount * 0.40

    def cancel_order(self):
        """Handles order cancellation logic with 5% retention."""
        for order in self:
            if order.state == 'confirmed':
                refund_amount = order.advance_payment * 0.95
                # Refund logic here
                order.state = 'cancelled'

class OrderLine(models.Model):
    _name = 'company_x.order.line'
    _description = 'Order Line'

    order_id = fields.Many2one('company_x.order', string="Order")
    product_id = fields.Many2one('product.product', string="Product", required=True)
    quantity = fields.Float(string="Quantity", required=True, default=1)
    price_unit = fields.Float(string="Unit Price", required=True)
    subtotal = fields.Float(string="Subtotal", compute="_compute_subtotal", store=True)
    deadline = fields.Date(string="Delivery Deadline")
    delivered = fields.Boolean(string="Delivered", default=False)

    @api.depends('quantity', 'price_unit')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.price_unit



class ResPartner(models.Model):
    _inherit = 'res.partner'

    password = fields.Char(string="Password")