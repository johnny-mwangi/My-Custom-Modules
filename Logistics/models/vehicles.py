from odoo import api, fields, models


class vehicles(models.Model):
    _name = 'logistics.vehicles'
    _description = 'Logistics Vehicles'
    _rec_name = 'vehicle'

    vehicle = fields.Char(string='Vehicle', required=True)
    plate_number = fields.Char(string='Plate Number', required=True)

    def name_get(self):
        vehicle_numberplate = []
        for rec in self:
            name = f'{rec.vehicle} - {rec.plate_number}'
            vehicle_numberplate.append((rec.id, name))
        return vehicle_numberplate
