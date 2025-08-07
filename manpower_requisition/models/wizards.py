from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class ManpowerRequisitionWizard(models.TransientModel):
    _name = "manpower.requisition.wizards"
    _description = 'Approval Wizard For Manpower Requisition'

    comments = fields.Text(string='Remarks', readonly=False)
    pay_range = fields.Char(string='Budget', readonly=False)

    # --------------------------HR Reaction -----------------------------------------------------------
    def action_hr_approve(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.hr_comments = self.comments
        item.state = 'recommendation'
        item.hr_approval_time = datetime.now()
        item.send_for_recommendation()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    def action_decline(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.hr_comments = self.comments
        item.state = 'new'
        item.hr_approval_time = datetime.now()
        item.reset_to_draft()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    # -----------------------------------Reviewer Reaction -------------------------------------------------------

    def action_approve_review(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.recommendation_comments = self.comments
        item.state = 'p_md'
        item.recommendation_time = datetime.now()
        item.email_to_md()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    def action_send_back_to_hr(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.recommendation_comments = self.comments
        item.state = 'p_hr'
        item.send_hr_an_email()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    def action_decline_review(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.recommendation_comments = self.comments
        item.state = 'rejected'
        item.recommendation_time = datetime.now()
        item.send_decline_email()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    def action_md_approval(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.md_comments = self.comments
        item.state = 'accepted'
        item.md_approval_time = datetime.now()
        item.md_approved_the_request()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }

    def md_rejection(self):
        item_id = self.env.context.get('manpower_id')
        item = self.env['manpower.requisition'].browse(item_id)
        item.md_comments = self.comments
        item.state = 'recommendation'
        item.md_approval_time = datetime.now()
        item.md_rejected_the_request()
        return {
            'name': 'Manpower Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'manpower.requisition',
        }
