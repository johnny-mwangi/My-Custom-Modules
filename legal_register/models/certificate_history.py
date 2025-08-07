from odoo import models, fields
from datetime import datetime, date, timedelta


class CertHistory(models.Model):
    _name = "legal.certificate.history"
    _description = "Certificate renewal history"

    certificate_name = fields.Many2one('legal.certificate', string="Certificate")
    renew_date = fields.Date("Date renewed", required=True, readonly=False, default=datetime.today())
    next_renew_date = fields.Date("Next Renew Date", required=True)
    renewal_cost = fields.Float(string='Renewal Cost', required=True)
    responsibility = fields.Many2one('hr.employee', string='Renewed By')
    attachment = fields.Binary(string="Attachment", attachment=True)
    att_filename = fields.Char('Name of File')
