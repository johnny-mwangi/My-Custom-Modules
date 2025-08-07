
import math
import re
from odoo import api, models, fields
import qrcode
import base64
import tempfile
import io


class EmployeeAutoBarcode(models.Model):
    _inherit = 'hr.employee'
    # barcode = fields.Char(string='Barcode')
    qr_code_file = fields.Binary(string="QR Code Image")
    lunch_balance = fields.Float(string='Lunch Balance')
    barcode_sate = fields.Char(string='Barcode State', readonly=False)
    allow_scan = fields.Boolean(string='Lock N-kula', default=False)

    def update_lunch_balance(self):
        employee = self.env['hr.employee'].search([('active', '=', True)])
        for each in employee:
            balance = self.env['dynamic.deduction'].search([('search_by', '=', 'N-Kula')])
            print(balance.monthly_balance)
            each.lunch_balance = balance.monthly_balance

    def generate_barcode(self):
        for employee in self:
            employee.barcode = generate_ean(str(employee.id))
            self.barcode_sate = 'Created'


    @api.model
    def create(self, vals):
        res = super(EmployeeAutoBarcode, self).create(vals)
        qr_data = f'Product ID: {res.id}, Name: {res.name}'  # Example data for QR code
        qr = qrcode.make(qr_data)

        # Save the QR code image to a BytesIO object
        qr_image_bytes_io = io.BytesIO()
        qr.save(qr_image_bytes_io, format='PNG')
        qr_image_bytes_io.seek(0)
        qr_image_data = qr_image_bytes_io.read()
        qr_image_bytes_io.close()

        # Encode the image data in base64
        qr_image_base64 = base64.b64encode(qr_image_data)

        # Assign the base64 encoded image data to the binary field
        res.qr_code_file = qr_image_base64

        return res


def ean_checksum(eancode):
    """returns the checksum of an ean string of length 13, returns -1 if
    the string has the wrong length"""
    if len(eancode) != 13:
        return -1
    oddsum = 0
    evensum = 0
    eanvalue = eancode
    reversevalue = eanvalue[::-1]
    finalean = reversevalue[1:]

    for i in range(len(finalean)):
        if i % 2 == 0:
            oddsum += int(finalean[i])
        else:
            evensum += int(finalean[i])
    total = (oddsum * 3) + evensum

    check = int(10 - math.ceil(total % 10.0)) % 10
    return check

def check_ean(eancode):
    """returns True if eancode is a valid ean13 string, or null"""
    if not eancode:
        return True
    if len(eancode) != 13:
        return False
    try:
        int(eancode)
    except:
        return False
    return ean_checksum(eancode)


def generate_ean(ean):
    """Creates and returns a valid ean13 from an invalid one"""
    if not ean:
        return "8991389137345"
    employee_identifier = '89913891373' + ean
    ean = employee_identifier[-11:]
    check_number = check_ean(ean + '00')
    return f'{ean}0{check_number}'