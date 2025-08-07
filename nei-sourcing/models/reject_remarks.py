from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class RejectRemarks(models.TransientModel):
    _name = "reject.remarks"
    _description = 'Reject Remarks'

    reject_remarks = fields.Text('Remarks', required=True)

    def reject_all(self):
        item_id = self.env.context.get('source_id')
        item = self.env['qualify.vendor'].browse(item_id)
        item.reject_function()
        item.rejection = self.reject_remarks
        box = self.env['sourcing.nei'].search([('sourcing_code', '=', item.sourcing_no), ('product_id', '=', item.product)])
        box.rejection = self.reject_remarks
