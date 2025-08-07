from odoo import api, fields, models, tools
import logging
from datetime import datetime, date, timedelta

_logger = logging.getLogger(__name__)


class visitordb(models.Model):
    _name = "visitor.db"
    _description = 'Visitor Database'
    _rec_name = 'visitor_name'

    visitor_name = fields.Char(string='Visitor Name', required=True)
    visitor_id_number = fields.Char(string='Visitor ID No.', required=True)
    visitor_phone_number = fields.Char(string='Visitor Phone No.', required=True)
    visitor_company = fields.Char(string='Visitor Company', required=True)
    visiting_company = fields.Selection([('nei', 'Nationwide'), ('chairsrus', 'ChairsRus')], required=True,
                                        string='Visiting Company')
    person_to_see = fields.Many2one('hr.employee', string='Person to See', required=True)
    visitor_vehicle_number = fields.Char(string='Visitor Vehicle Number Plate')
    visitor_type = fields.Selection([
        ("customer", 'Customer'),
        ("staff", 'Staff'),
        ("contractor", 'Contractor'),
        ("interview", 'Interview'),
        ("transporter", 'Transporter'),
        ("other", 'Other')],
        readonly=False, required=True
    )

    @api.model
    def name_get(self):
        result = []
        for record in self:
            name = record.visitor_name or ''
            id_number = record.visitor_id_number or ''
            display_name = f"{name} ({id_number})"
            _logger.info("Name Get Called: %s", display_name)  # Log the name
            result.append((record.id, display_name))
        return result
