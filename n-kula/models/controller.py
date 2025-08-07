from odoo import http
from odoo.http import request
from odoo import models, fields, api, exceptions, _
import json


class BarcodeScannerController(http.Controller):
    @http.route('/barcode_scan', type='http', auth='public', website=True)
    def handle_barcode_scan(self, **kw):
        # Retrieve barcode value from request
        barcode = kw.get('barcode')
        # Find the hr.employee record based on the barcode
        employee = request.env['hr.employee'].sudo().search([('barcode', '=', barcode)], limit=1)
        balance = request.env['dynamic.deduction'].search([('search_by', '=', 'N-Kula')])
        if employee:
            if employee.allow_scan:
                warning_message = _(
                    '%s is currently not allowed to scan.') % employee.name
                return request.make_response(
                    json.dumps({'warning': warning_message}),
                    headers={"Content-Type": "application/json"}
                )
            else:
                environment = request.env['dynamic.deduction'].search([('search_by', '=', 'N-Kula')])
                if environment.allow_double_scan:
                    balance = request.env['dynamic.deduction'].search([('search_by', '=', 'N-Kula')])
                    connect_ids = [(0, 0, {'deduction_id': balance.id})]
                    request.env['lunch.log'].create({
                        'employee_name': employee.name,
                        'day': fields.Date.today(),
                        'amount': balance.per_meal,
                        'balance': employee.lunch_balance,
                        'partner_id': balance.partner.id,
                        'company': employee.company_id.name,
                        'connect': connect_ids,
                    })
                    # Update the lunch balance in hr.employee
                    employee.lunch_balance = employee.lunch_balance - balance.per_meal
                    success_message = _('%s has been served') % employee.name
                    return request.make_response(
                        json.dumps({'success': success_message}),
                        headers={"Content-Type": "application/json"}
                    )
                else:
                    # If employee record exists, continue processing
                    deducted = request.env['lunch.log'].search(
                        [('day', '=', fields.Date.today()), ('employee_name', '=', employee.name)])

                    # Inside handle_barcode_scan method
                    if deducted:
                        warning_message = _('%s has already taken lunch today.') % employee.name
                        return request.make_response(
                            json.dumps({'warning': warning_message}),
                            headers={"Content-Type": "application/json"}
                        )
                    elif employee.lunch_balance < balance.per_meal:
                        warning_message = _('%s lunch balance is too low. Kindly contact the HR department for updates.') % employee.name
                        return request.make_response(
                            json.dumps({'warning': warning_message}),
                            headers={"Content-Type": "application/json"}
                        )
                    else:
                        balance = request.env['dynamic.deduction'].search([('search_by', '=', 'N-Kula')])
                        connect_ids = [(0, 0, {'deduction_id': balance.id})]
                        request.env['lunch.log'].create({
                            'employee_name': employee.name,
                            'day': fields.Date.today(),
                            'amount': balance.per_meal,
                            'balance': employee.lunch_balance,
                            'partner_id': balance.partner.id,
                            'company': employee.company_id.name,
                            'connect': connect_ids,
                        })
                        # Update the lunch balance in hr.employee
                        employee.lunch_balance = employee.lunch_balance - balance.per_meal
                        success_message = _('%s has been served') % employee.name
                        return request.make_response(
                            json.dumps({'success': success_message}),
                            headers={"Content-Type": "application/json"}
                        )
        else:
            warning_message = _('Invalid employee.')
            return request.make_response(
                json.dumps({'warning': warning_message}),
                headers={"Content-Type": "application/json"}
            )
