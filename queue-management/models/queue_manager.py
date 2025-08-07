from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class QueueManagement(models.Model):
    _name = "queue.manager"
    _description = 'Queue Management System'
    _rec_name = 'ticket_number'

    customer_name = fields.Char(string='Customer Name')
    account_number = fields.Integer(string='Account Number')
    ticket_number = fields.Char(string='Ticket Number', readonly=True)
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Customer Gender')
    issue = fields.Selection([('pin_reset', 'Pin Reset'), ('account_creation', 'Create Account'),
                              ('withdrawal', 'Withdrawal Issues')], string='Case Type', required=True)
    attendant = fields.Char(string='Attendant Name', readonly=True)
    counter_number = fields.Char(string='Counter Number', readonly=True)
    state = fields.Selection([('new','New'), ('to', 'In Waiting'), ('progress', 'In progress'),
                              ('done', 'Closed')], string='Status', default='new')

    def action_submit(self):
        self.ticket_number = self.env['ir.sequence'].next_by_code('ticket.number')
        self.write({'state': 'to'})
        # can do an email here to attendant responsible for that

    def pick_request(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Attend To The Issue',
            'res_model': 'grap',
            'view_mode': 'form',
            'target': 'new',
            'view_id': self.env.ref('queue-management.assign_task').id,
            'context': {
                'ticket_number': self.id,
            },
        }

    def close_ticket(self):
        self.write({'state': 'done'})


class Attendants(models.Model):
    _name = "attendants"
    _description = 'Customer Service Attendant'

    attendant = fields.Many2one('hr.employee', string='Attendant Name', required=True)
    counter_number = fields.Char(string='Counter Number', required=True)
    issue = fields.Selection([('pin_reset', 'Pin Reset'), ('account_creation', 'Create Account'),
                              ('withdrawal', 'Withdrawal Issues')], string='Attend To')


class GrabProject(models.TransientModel):
    _name = 'grap'
    _description = 'Assign'

    name = fields.Many2one('attendants', string='Attendant Name')
    number = fields.Integer('Attendant Number')

    def assign(self):
        ticket_id = self.env.context.get('ticket_number')
        ticket = self.env['queue.manager'].browse(ticket_id)
        ticket.attendant = self.name.attendant.name
        ticket.counter_number = self.name.counter_number
        ticket.state = 'progress'


