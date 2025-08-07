from odoo import http
from odoo.http import request
import json

class CustomerAPI(http.Controller):

    @http.route('/api/customer/login', type='json', auth="public", methods=['POST'])
    def login(self, **kwargs):
        """Authenticate customer."""
        email = kwargs.get('email')
        password = kwargs.get('password')
        print(f'{email} is the provided email')
        customer = request.env['res.partner'].sudo().search([('email', '=', email)], limit=1)

        if customer:
            return {'status': 'success', 'message': 'Login successful', 'customer_id': customer.id}
        else:
            return {'status': 'error', 'message': 'Invalid credentials Please check your details'}

    @http.route('/api/customer/logout', type='json', auth="public", methods=['POST'])
    def logout(self, **kwargs):
        """Logout customer."""
        return {'status': 'success', 'message': 'Logout successful'}

    @http.route('/api/order', type='json', auth="user", methods=['POST'])
    def create_order(self, **kwargs):
        """Create a new order."""
        customer_id = kwargs.get('customer_id')
        products = kwargs.get('products')  # [{'product_id': 1, 'quantity': 2, 'price_unit': 100.0, 'deadline': '2025-04-10'}, ...]

        customer = request.env['res.partner'].sudo().browse(customer_id)
        if not customer:
            return {'status': 'error', 'message': 'Customer not found'}

        order = request.env['company_x.order'].sudo().create({
            'customer_id': customer.id,
            'order_lines': [(0, 0, product) for product in products]
        })
        return {'status': 'success', 'order_id': order.id}

    @http.route('/api/order/<int:order_id>', type='json', auth="user", methods=['GET'])
    def get_order(self, order_id):
        """Fetch order details."""
        order = request.env['company_x.order'].sudo().browse(order_id)
        if not order:
            return {'status': 'error', 'message': 'Order not found'}

        return {
            'order_id': order.id,
            'customer': order.customer_id.name,
            'total_amount': order.total_amount,
            'advance_payment': order.advance_payment,
            'state': order.state,
            'order_lines': [{'product': line.product_id.name, 'quantity': line.quantity, 'price': line.price_unit, 'deadline': line.deadline} for line in order.order_lines]
        }

    @http.route('/api/order/<int:order_id>/payments', type='json', auth="user", methods=['GET'])
    def get_payments(self, order_id):
        """Fetch payments for a given order."""
        order = request.env['company_x.order'].sudo().browse(order_id)
        if not order:
            return {'status': 'error', 'message': 'Order not found'}

        payments = request.env['account.payment'].sudo().search([('partner_id', '=', order.customer_id.id)])
        return {
            'order_id': order.id,
            'payments': [{'amount': p.amount, 'date': p.payment_date, 'status': p.state} for p in payments]
        }
