from odoo import models, fields, api, tools
from odoo import models, fields, api, SUPERUSER_ID
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class ImportTrackingStages(models.Model):
    _name = 'import.stage'
    _description = 'Import Tracking Application Stages'
    _rec_name = 'name'
    _order = 'sequence, id'

    name = fields.Char('Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=20)
    fold = fields.Boolean('Folded in Helpdesk Pipe')
    done = fields.Boolean('Request Done')


class ImportTrackingApprovalWizard(models.TransientModel):
    _name = 'import.approval.wizard'
    _description = 'Import Tracking Approval Wizard'

    approval_remarks = fields.Text(string='Approval Remarks')

    def action_approve(self):
        item_id = self.env.context.get('sourcing_id')
        item = self.env['import.tracking'].browse(item_id)
        if item.stage_id.name == 'Sourcing Approval':
            print('This is for sourcing')
            item.sourcing_remarks = self.approval_remarks
            item.action_sourcing_approval_effect()
        elif item.stage_id.name == 'Cost Approval':
            print('This is for costing')
            item.costing_remarks = self.approval_remarks
            item.action_approve_final_costin()

    def action_reject(self):
        item_id = self.env.context.get('sourcing_id')
        item = self.env['import.tracking'].browse(item_id)
        if item.stage_id.name == 'Sourcing Approval':
            print('This is for sourcing')
            item.sourcing_remarks = self.approval_remarks
            item.action_sourcing_rejection_effect()
        elif item.stage_id.name == 'Cost Approval':
            print('This is for costing')
            item.costing_remarks = self.approval_remarks
            item.action_final_costing_rejection_effect()

