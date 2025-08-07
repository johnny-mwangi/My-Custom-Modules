
from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import timedelta, datetime


class DndPrototype(models.Model):
    _name = 'prototype'
    _description = 'Prototype Model'

    product_name = fields.Char('Product Name', readonly=True)
    customer_name = fields.Char('Customer Name', readonly=True)
    parent_dnd = fields.Char('Product Number', readonly=True)
    state = fields.Selection([('new', 'New'), ('submit', 'Submitted'), ('approved', 'Approved'),
                              ('client', 'Client Approved')],
                             default='new', string='Approval State')
    approval_comments = fields.Text('Approval Comments')
    approved_by = fields.Many2one('hr.employee', string='Approved By')
    tolerance_ids = fields.One2many('prototype.addons', 'parent_prototype', string='Tolerance Checking')
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework'),
                                      ('client', 'Client Reject')],
                                     string='Reject Reason')
    client_attachment = fields.Binary('Prototype Approval Attachment')
    point_failed = fields.Selection([('3d', '3D Model'),
                                     ('cam', 'CAM'),
                                     ('punching', 'Punching'),
                                     ('shearing', 'Shearing'),
                                     ('spot', 'Sport_welding'),
                                     ('bending', 'Bending'),
                                     ('mig', 'Mig Welding'),
                                     ('powder', 'Powder Coating')], string='Point(s) Of Failure')
    # point_failed = fields.Many2many('point.failed', String='Point(s) Of Failure')
    failure_reason = fields.Text('Failure comments')
    qc_comments = fields.Text('QC comments')

    @api.model
    def default_get(self, fields):
        res = super(DndPrototype, self).default_get(fields)
        if 'prototype_id' in self.env.context:
            main_id = self.env.context['prototype_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
            res['customer_name'] = main_record.dd_client.name
            res['product_name'] = main_record.product_name
        return res

    def submit_approval_req(self):
        item_id = self.env.context.get('prototype_id')
        item = self.env['dnd.main'].browse(item_id)
        item.state = 'p_inspection'
        self.state = 'submit'
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }
        # Send an email maybe

    def prototype_approval_btn(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', item_id),
                                                   ('job_title', 'ilike', 'DESIGN & DEVELOPMENT COORDINATOR')])
        if employee or self.env.user.login == 'info@neiltd.com':
            for record in self.tolerance_ids:
                record.met_tolerance()
            if any(comp.is_ok != 'ok' for comp in self.tolerance_ids):
                return {
                    'name': 'Parameter Not Met',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'approval',
                    'target': 'new',
                    'view_id': self.env.ref('nei-dnd.failure_reason_wizard').id,
                    'context': {
                        'approval_id': self.id,
                    },
                }

            else:
                return {
                    'name': 'Prototype Inspection Comments',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'approval',
                    'target': 'new',
                    'view_id': self.env.ref('nei-dnd.qc_parameter_remarks').id,
                    'context': {
                        'approval_id': self.id,
                    },
                }
        else:
            raise ValidationError('Only member of DND department can perform this action')

    def qc_thing(self):
        item_id = self.env.context.get('prototype_id')
        item = self.env['dnd.main'].browse(item_id)
        self.state = 'approved'
        item.qc_verification_request()
        return item.write({'assign_cad_mass': 'not', 'state': 'verification',
                           'qc_comments': self.qc_comments,
                           'prototype_end': datetime.now()})

    def qc_failure_thing(self):
        item_id = self.env.context.get('prototype_id')
        item = self.env['dnd.main'].browse(item_id)
        # Back to three D
        if self.point_failed == '3d':
            self.state = None
            item.three_d_redo_email()
            return item.write({'point_failed': self.point_failed, 'state': 'p_start',
                               'failure_reason': self.failure_reason,
                               'product': 'created'})
        # Back to cam:
        elif self.point_failed == 'cam':
            self.state = None
            item.cam_redo_email()
            return item.write({'point_failed': self.point_failed, 'state': 'cad_assigned',
                               'failure_reason': self.failure_reason,
                               'product': 'created'})
        # redo the prototype
        else:
            item.email_to_production()
            item.point_failed = self.point_failed
            item.failure_reason = self.failure_reason
            self.state = None
            # Creating a duplicate form
            for requisition in self:
                pt_parent = self.env['prototype'].create({
                    'product_name': requisition.product_name,
                    'customer_name': requisition.customer_name,
                    'parent_dnd': requisition.parent_dnd,
                    'state': 'submit',
                })
                for line in requisition.tolerance_ids:
                    stock_move = self.env['prototype.addons'].create({
                        'description': line.description,
                        'parameter': line.parameter,
                        'tolerance': line.tolerance,
                        'tolerance2': line.tolerance2,
                        'is_ok': 'p_check',
                        'parent_prototype': pt_parent.id
                    })

    def client_approval_button(self):
        if self.client_attachment:
            return {
                'name': 'Prototype Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.prototype_approval_wizard').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        else:
            raise ValidationError('You will need an approval attachment!')

    def prototype_approval_effect(self):
        item_id = self.env.context.get('prototype_id')
        item = self.env['dnd.main'].browse(item_id)
        item.calculate_prototype_delay()
        item.available_cad_cam_mass_task()
        self.state = 'client'
        return item.write({'prototype_approve': self.approval_comments,
                           'state': 'cad_mass',
                           'client_attachment': self.client_attachment,
                           'prototype_end': datetime.now()})

    def prototype_rejection_effect(self):
        item_id = self.env.context.get('prototype_id')
        item = self.env['dnd.main'].browse(item_id)
        item.prototype_approve = self.approval_comments
        item.state = 'p_creation'
        item.client_attachment = self.client_attachment
        self.state = None
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }


class FailurePoint(models.Model):
    _name = 'point.failed'
    _description = 'point.failed'

    point = fields.Char('Point Of Failure', required=True)

    # def name_get(self):
    #     result = []
    #     for record in self:

    #         result.append((record.id, record.point))
    #     return result


class AssignDnd(models.Model):
    _name = 'dnd.assign'
    _description = 'Assign DND To A Specific Person'

    assigned_to = fields.Many2one('hr.employee', string='Assigned To',
                                  domain="[('department_id.name', '=', 'D&D')]")
    deadline_proposed = fields.Datetime('Commitment Date')
    complexity = fields.Selection([('complex', 'Complex'), ('normal', 'Standard'), ('simple', 'Simple')],
                                  string='Project Complexity')

    def assign_dnd_btn(self):
        item_id = self.env.context.get('assign_id')
        item = self.env['dnd.main'].browse(item_id)
        item.complexity = self.complexity
        item.assigned_to = self.assigned_to
        item.state = 'p_start'
        item.deadline_proposed = self.deadline_proposed
        item.assign_dnd_email()
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': item.id,
        }


class PrototypeAddons(models.Model):
    _name = 'prototype.addons'
    _description = 'Prototype Tree Check'

    description = fields.Char('Parameter Name')
    parameter = fields.Float('Parameter')
    tolerance = fields.Float('(+ve)Tolerance')
    tolerance2 = fields.Float('(-ve)Tolerance')
    parent_prototype = fields.Many2one('prototype', string='Tolerance check')
    actual = fields.Float('Actual')
    remarks = fields.Text('Remarks')
    is_ok = fields.Selection([('ok', 'Pass'), ('not', 'Failed'), ('p_check', 'Pending Check')],
                             default='p_check', readonly=True, string='State')
    process = fields.Selection([('punching', 'Punching'), ('shearing', 'Shearing'), ('bending', 'Bending'),
                                ('powder', 'Powder Coating'), ('welding', 'Welding'), ('assembly', 'Assembly'),
                                ('surface_finishing', 'Surface Finishing')],
                               string='Process')
    state = fields.Selection(
        related='parent_prototype.state',
        string='P State',
        store=True,
        readonly=True
    )

    # @api.depends('actual', 'tolerance', 'tolerance2', 'parameter')
    # @api.onchange('actual', 'tolerance', 'tolerance2',  'parameter')
    def met_tolerance(self):
        for record in self:
            positive_side = record.actual + record.tolerance
            negative_side = record.actual - record.tolerance2
            if positive_side >= record.parameter >= negative_side:
                record.is_ok = 'ok'
            else:
                record.is_ok = 'not'


class RejectionReason(models.TransientModel):
    _name = 'rejection.reason'
    _description = 'Rejection Reason'

    reject_reason = fields.Selection([('improvement', 'Design Improvement'), ('rework', 'Rework'),
                                      ('client', 'Terminated By Client')],
                                     string='Reject Reason')
    reason = fields.Selection([('cost_high', 'High Cost'), ('not_interested', 'Not Interested')],
                              string='Costing rejection Reason')
    parent_id = fields.Char('Parent', readonly=True)
    comments = fields.Text('Comments', readonly=True)
    remarks = fields.Text(string='Remarks')
    state = fields.Selection([('inputs', 'Design Improvements'),
                              ('rejected', 'Terminated By Client')],
                             string="Rejection Reason")
    budget_attachment = fields.Binary(string='Client Approval Attachment')

    def action_reject_budgetary_costing(self):
        if self.budget_attachment:
            dnd_main = self.env['dnd.main'].search([('dnd_no', '=', self.parent_id)])
            if dnd_main:
                dnd_main.state = self.state
                dnd_main.client_budgetary_comments = self.remarks
                dnd_main.budget_approval_attachment = self.budget_attachment
                if self.state == 'inputs':
                    inputs = self.env['dnd.inputs'].search([('parent_dnd', '=', self.parent_id)])
                    inputs.state = 'new'
                    dnd_main.back_to_input()
        else:
            raise ValidationError('Attach aclient attachment')

    # -----reject Prototype------
    def confirm_reject_prototype(self):
        item_id = self.env.context.get('reject_id')
        item = self.env['approval'].browse(item_id)
        item.reject_reason = self.reject_reason
        item.reject_prototype_final()

    # ----- Reject Image----
    # This is a special case
    def action_reject_image(self):
        item_id = self.env['three.image'].search([('id', '=', self.parent_id)])
        item_id.reject_reason = self.reject_reason
        item_id.approval_comments = self.comments
        item_id.state = None
        item_id.rejection_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', item_id.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def confirm_rejection(self):
        item_id = self.env['costing'].search([('id', '=', self.parent_id)])
        item_id.reason = self.reason
        item_id.client_comments = self.comments
        item_id.state = None
        item_id.effect_cost_rejection()
        home = self.env['dnd.main'].search([('dnd_no', '=', item_id.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }


class CostingModel(models.Model):
    _name = 'costing'
    _description = 'Costing Model'

    parent_dnd = fields.Char('Product Number', readonly=True)
    state = fields.Selection([('new', 'New'), ('submit', 'Approval MD'), ('client', 'Client')],
                             default='new', string='Approval State')
    cost = fields.Float(string='Costing (For Single Product)')
    costing_comments = fields.Text('Costing Comments')
    product_name = fields.Char('Product Name', readonly=True)
    reason = fields.Selection([('cost_high', 'High Cost'), ('not_interested', 'Not Interested')],
                              string='Costing rejection Reason')
    md_comments = fields.Text(string='Approval Comments')
    client_comments = fields.Text(string='Approval Comments')
    costing_attachment = fields.Binary('Costing Attachment')
    proof = fields.Binary('Costing Client Approval Attachment')

    @api.model
    def default_get(self, fields):
        res = super(CostingModel, self).default_get(fields)
        if 'costing_id' in self.env.context:
            main_id = self.env.context['costing_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
            res['product_name'] = main_record.product_name
        return res

    def costing_rejection_md_effect(self):
        self.state = None
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        item.state = 'submitted'
        item.md_comments = self.md_comments

    def submit_costing(self):
        self.state = 'submit'
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        item.cost = self.cost
        item.state = 'costing_approval'
        item.get_total_cost()
        item.costing_attachment = self.costing_attachment
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        item.costing_approval_request_md()
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def approve_costing_md(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Cost Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.md_approval_costing').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        raise ValidationError('Sorry, only MD can approve costing at this stage')

    def costing_approval_effect(self):
        self.state = 'client'
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        item.cost = self.cost
        item.md_comments = self.md_comments
        item.state = 'closed'

    def costing_approval_client_effect(self):
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        item.cost = self.cost
        item.client_comments = self.client_comments
        item.state = 'inputs'
        item.dnd_input_email()
        item.proof = self.proof
        self.state = None

    def approve_costing_client(self):
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        if item_id:
            if self.env.user.login == item.raised_by.login or self.env.user.login == 'info@neiltd.com':
                if self.proof:
                    return {
                        'name': 'Cost Approval',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'approval',
                        'target': 'new',
                        'view_id': self.env.ref('nei-dnd.client_approval_costing').id,
                        'context': {
                            'approval_id': self.id,
                        },
                    }
                else:
                    raise ValidationError('Please attach a client approval attachment')
            else:
                raise ValidationError('Sorry you can not perform this action')
        else:
            raise ValidationError('Only the requestor can approve on behalf of the Client')

    def effect_cost_rejection(self):
        item_id = self.env.context.get('costing_id')
        item = self.env['dnd.main'].browse(item_id)
        item.state = 'rejected'
        item.reason = self.reason
        item.client_comments = self.client_comments
