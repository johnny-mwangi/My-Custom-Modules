from odoo import api, fields, models


class LogisticsRequest(models.Model):
    _name = 'logistics.request'
    _description = 'Logistics Request'

    requestor = fields.Many2one('hr.employee', string='Requestor', required=True)
    reference_id = fields.Many2one('sale.order', string='Reference')
    item_name = fields.Many2one('product.template', string='Item Name', required=True)
    due_date = fields.Date(string='Due Date', required=True)
    req_scheduled_date = fields.Date(string='Scheduled Date')
    req_completion_date = fields.Date(string='Completion Date')
    package_size = fields.Selection([
        ('small', 'Small'),
        ('medium', 'Medium'),
        ('large', 'Large')
    ], string='Package Size')
    pick_delivery = fields.Selection([
        ('pick', 'Pick'),
        ('delivery', 'Delivery')
    ], string='Pickup/Delivery')
    req_remarks = fields.Char(string='Remarks')
    location_id = fields.Many2one('logistics.routes', string='Location')
    schedule_id = fields.Many2one('logistics.scheduling', string='Schedule Reference')
    status = fields.Selection([
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
        ('scheduled', 'Scheduled')
    ], string='Status', default='pending')

    def pending_status1(self):
        # self.status = 'pending'
        self.write({'status': 'pending'})
        self.req_scheduled_date = ''
        self.req_completion_date = ''
        self.send_cancelled_email_user()

    def send_cancelled_email_user(self):
        template = self.env.ref(
            'Logistics.email_template_scheduling_requestor')  # Replace with your email template's ID

        for scheduling in self:
            for request in self:
                if request.requestor and request.requestor.work_email:
                    recipient_email = request.requestor.work_email
                    requestor = request.requestor
                    item_name = request.item_name.name
                    pickup_delivery = request.pick_delivery
                    template.write({'email_to': recipient_email,
                                    'subject': f'{pickup_delivery} for {item_name} is unscheduled',
                                    'body_html': f'Dear {requestor.name}, <br/>{pickup_delivery} for {item_name} has been removed from schedule'})
                    template.send_mail(scheduling.id, force_send=True)
