from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import timedelta


class DndApprovalModel(models.TransientModel):
    _name = 'admin.code'
    _description = 'Admin Code Verification'
    _rec_name = 'for_rec'

    log_code = fields.Integer(string='Canteen Token')
    for_rec = fields.Char(string='For Rec', default='Canteen')

    def open_n_kula_app(self):
        if self.log_code == 2268336 or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Canteen',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'employee.scanner',
                'view_id': self.env.ref('n-kula.scan_the_barcode').id,
            }
        else:
            raise ValidationError("Don't you know that you are not allowed to enter the kitchen??")
