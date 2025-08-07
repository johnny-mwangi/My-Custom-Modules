from odoo import api, fields, models
from datetime import datetime
import base64


class Scheduling(models.Model):
    _name = 'logistics.scheduling'
    _description = 'Logistics Scheduling'

    # vehicles_id = fields.Many2one('logistics.vehicles', string='Vehicle', required=True)
    vehicles_id = fields.Many2one('fleet.vehicle', string='Vehicle', required=True)
    location_id = fields.Many2many('logistics.routes', string='Location', required=True)
    driver = fields.Many2many('hr.employee', string='Driver/Passengers', required=True)
    projected_date = fields.Datetime(string='Projected Date', required=True)
    dispatch_date = fields.Datetime(string='Dispatch Date')
    completion_date = fields.Datetime(string='Completion Date')
    status = fields.Selection([
        ('cancelled', 'Cancelled'),
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('in_transit', 'In Transit'),
        ('completed', 'Completed')

    ], string='Status', default='draft')
    logistics_requests_id = fields.Many2many('logistics.request', string='Logistics Requests', required=True)
    button_label = fields.Char(compute='_compute_button_label')

    # requests_status = fields.Char(compute='_onchange_status')

    def change_status(self):
        for scheduling in self:
            if scheduling.status == 'draft':
                scheduling.status = 'scheduled'
                scheduling.logistics_requests_id.write({'status': 'scheduled'})
                scheduling.logistics_requests_id.write({'req_scheduled_date': datetime.now()})
                scheduling.send_scheduled_email()
                return True
            if scheduling.status == 'scheduled':
                scheduling.status = 'in_transit'
                scheduling.logistics_requests_id.write({'status': 'assigned'})
                scheduling.logistics_requests_id.write({'schedule_id': self.id})
                self.write({'dispatch_date': datetime.now()})

            elif scheduling.status == 'in_transit':
                scheduling.status = 'completed'
                self.write({'completion_date': datetime.now()})
                scheduling.logistics_requests_id.write({'req_completion_date': datetime.now()})
                scheduling.logistics_requests_id.write({'status': 'completed'})
                scheduling.send_completed_email()

    def cancel_status(self):
        for scheduling in self:
            if scheduling.status != 'cancelled':
                scheduling.status = 'cancelled'
                scheduling.send_cancelled_email()
                scheduling.logistics_requests_id.write({'req_scheduled_date': ''})
                scheduling.logistics_requests_id.write({'req_completion_date': ''})
                scheduling.logistics_requests_id.write({'status': 'pending'})
                scheduling.send_cancelled_email()

            elif scheduling.status == 'in_transit':
                scheduling.status = 'completed'
                scheduling.logistics_requests_id.write({'status': 'completed'})

    def pending_status(self):
        self.logistics_requests_id.status = 'pending'
        self.logistics_requests_id = ''
        self.logistics_requests_id.req_completion_date = ''
        self.send_cancelled_email()
        self.unlink()

    @api.depends('status', 'logistics_requests_id')
    def _compute_button_label(self):
        for scheduling in self:
            if scheduling.status == 'scheduled':
                scheduling.button_label = 'In Transit'
            elif scheduling.status == 'in_transit':
                scheduling.button_label = 'Complete'
            else:
                scheduling.button_label = 'Change Status'

    def send_email_template(self):
        template = self.env.ref('Logistics.email_template_scheduling_report')
        for rec in self:
            template.send_mail(rec.id, force_send=True)

    @api.model
    def send_scheduling_report_email(self):
        scheduling_to_send = self.search([('status', '=', 'scheduled')])

        for scheduling in scheduling_to_send:
            scheduling.send_email_template()

    @api.depends('logistics_requests_id', 'logistics_requests_id.selected')
    def _compute_selected_requests(self):
        for record in self:
            selected_requests = record.logistics_requests_id.filtered(lambda r: r.selected)
            for request in record.logistics_requests_id - selected_requests:
                request.update_status_pending()

    def send_scheduled_email(self):
        template = self.env.ref(
            'Logistics.email_template_scheduling_requestor')  # Replace with your email template's ID

        for scheduling in self:
            for request in scheduling.logistics_requests_id:
                if request.requestor and request.requestor.work_email:
                    recipient_email = request.requestor.work_email
                    requestor = request.requestor
                    item_name = request.item_name.name
                    pickup_delivery = request.pick_delivery
                    template.write({'email_to': recipient_email,
                                    'subject': f'{item_name} has been Scheduled for {pickup_delivery}',
                                    'body_html': f'Dear {requestor.name}, <br/>{item_name} has been Scheduled for {pickup_delivery} on {self.projected_date}'})
                    template.send_mail(scheduling.id, force_send=True)

    def send_completed_email(self):
        template = self.env.ref(
            'Logistics.email_template_scheduling_requestor')  # Replace with your email template's ID

        for scheduling in self:
            for request in scheduling.logistics_requests_id:
                if request.requestor and request.requestor.work_email:
                    recipient_email = request.requestor.work_email
                    requestor = request.requestor
                    item_name = request.item_name.name
                    pickup_delivery = request.pick_delivery
                    template.write({'email_to': recipient_email,
                                    'subject': f'{pickup_delivery} for {item_name} is complete',
                                    'body_html': f'Dear {requestor.name}, <br/>{pickup_delivery} for {item_name} has been completed on {self.completion_date}'})
                    template.send_mail(scheduling.id, force_send=True)

    def send_cancelled_email(self):
        template = self.env.ref(
            'Logistics.email_template_scheduling_requestor')  # Replace with your email template's ID

        for scheduling in self:
            for request in scheduling.logistics_requests_id:
                if request.requestor and request.requestor.work_email:
                    recipient_email = request.requestor.work_email
                    requestor = request.requestor
                    item_name = request.item_name.name
                    pickup_delivery = request.pick_delivery
                    template.write({'email_to': recipient_email,
                                    'subject': f'{pickup_delivery} for {item_name} is unscheduled',
                                    'body_html': f'Dear {requestor.name}, <br/>{pickup_delivery} for {item_name} has been removed from schedule'})
                    template.send_mail(scheduling.id, force_send=True)
