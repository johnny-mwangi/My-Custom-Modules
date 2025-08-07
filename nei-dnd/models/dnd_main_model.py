from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta
import mimetypes

from odoo.tools.view_validation import validate


class CustomerProductDnD(models.Model):
    _name = 'dnd.main'
    _description = 'DND Process Main Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'raised_by'

    # ---------------DND Request------------------------------------------------------
    dnd_no = fields.Char(string='D&D No', readonly=True)
    employee_requesting = fields.Many2one('hr.employee', string='Employee Name')
    product_name = fields.Char('Product Name', required=True)
    raised_by = fields.Many2one('res.users', string='Raised by', default=lambda self: self.env.user, required=True)
    dd_client = fields.Many2one('res.partner', string='Client', required=True)
    client_contact = fields.Char(string='Client Contact', related='dd_client.phone', readonly=True)
    client_email = fields.Char(string='Client Email', related='dd_client.email', readonly=True)
    qty = fields.Integer('Quantity', required=True)
    market_value = fields.Float(string='Potential Sale  Value', readonly=True)
    title = fields.Text(string="D&D Description", required=True)
    sales_attachment = fields.Binary(string='Attachment')
    attachment_comments = fields.Text('Attachment Comments')
    cost = fields.Float(string='Costing (For Single Product)', readonly=True)
    cad_prod = fields.Text('Production Manager Comments', readonly=True, tracking=True)
    cad_qc = fields.Text('QC Comments', readonly=True, tracking=True)
    rework_count = fields.Integer(string='Rework Count Design', readonly=True)
    rework_count_cad = fields.Integer(string='Rework Count CAD/CAM', readonly=True)
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework'),
                                      ('client', 'Client Reject')],
                                     string='Reject Reason', tracking=True, readonly=True)
    # ------------Time fields-----------------
    request_date = fields.Date('Request Date', readonly=True, default=lambda self: fields.Date.today())
    deadline = fields.Date(string='Proposed Deadline')
    three_d_start = fields.Datetime(string='3D Start Date', readonly=True)
    three_d_end = fields.Datetime(string='3D Finish Date', readonly=True)
    three_d_approval = fields.Datetime(string='3D Approval Date', readonly=True)
    client_img_approval = fields.Datetime(string='3D Image Approval', readonly=True)
    cad_start = fields.Datetime(string='CAD/CAM Start Date', readonly=True)
    cad_finish = fields.Datetime(string='CAD/CAM Finish Date', readonly=True)
    cad_approval = fields.Datetime(string='CAD/CAM Approval Date', readonly=True)
    product_creation = fields.Datetime(string='Product Creation Date', readonly=True)
    prototype_start = fields.Datetime(string='Prototype Inspection Start', readonly=True)
    prototype_end = fields.Datetime(string='Prototype Inspection End', readonly=True)
    bom_created = fields.Datetime(string='BOM Creation', readonly=True)
    cad_mass_start = fields.Datetime(string='CAD/CAM Mass Start', readonly=True)
    cad_mass_finish = fields.Datetime(string='CAD/CAM Mass Finish', readonly=True)
    cad_mass_approval = fields.Datetime(string='CAD/CAM mass Approval', readonly=True)
    deadline_proposed = fields.Datetime('Commitment Date', readonly=True)
    request_time = fields.Datetime('Request Time', readonly=True)
    approval_date_d = fields.Datetime('Three D approval time', readonly=True)

    # ---------- Cost Comments ------------------
    md_comments = fields.Text('Director Comments', readonly=True, tracking=True)
    client_comments = fields.Text('Client Costing Comments', readonly=True, tracking=True)
    costing_attachment = fields.Binary('Costing Attachment', readonly=True)
    proof = fields.Binary('Costing Client Approval Attachment', readonly=True)

    # --------Attachments------------
    prototype_cad = fields.Binary(string='CAD Prototype', readonly=True)
    prototype_cam = fields.Binary(string='CAM Prototype', readonly=True)
    prototype_cam_mass = fields.Binary(string='CAM Mass Production', readonly=True)
    prototype_cad_mass = fields.Binary(string='CAD Mass Production', readonly=True)
    threed_attachment = fields.Binary(string='3D Attachment', readonly=True)
    budgetary_costing = fields.Binary(string='Budgetary Costing', readonly=True)
    state = fields.Selection([('new', 'Draft'),
                              ('inputs', 'Pending Inputs'),
                              ('estimated_costing', 'Budgetary Costing Approval'),
                              ('client_bdgt_approval', 'Client Budgetary Approval'),
                              ('assign_task', 'Pending 3D Assign'),
                              ('p_start', '3D Pending Start'),
                              ('assign', '3D In Progress'),
                              ('three_d_checklist', '3D Verification'),
                              ('3d_approval', 'Pending 3D  Approval'),
                              ('3d_image1', 'Pending 3D Image'),
                              ('3d_image', 'Pending 3D Image Approval'),
                              ('drawing', 'Pending Drawing Upload'),
                              ('cad_p_assign', 'Pending Prototype CAM Assign'),
                              ('cad_assigned', 'Prototype CAM Assigned'),
                              ('cad_in', 'Prototype CAM & Drawing In Progress'),
                              ('p_checklist', 'Program Checklist'),
                              ('cad_approval', 'Prototype CAM  & Drawing Approval'),
                              ('p_creation', 'Pending prototype Inspection Form'),
                              ('p_inspection', 'Pending Prototype Inspection'),

                              ('verification', 'Verification Form'),
                              ('approve_verification', 'Approve Verification Form'),
                              ('p_client_approval', 'Validation Form'),

                              ('cad_mass', 'Pending Mass CAM Assign'),
                              ('cad_mass_start', 'CAM Mass Program Assigned'),
                              ('cad_mass_in', 'CAM Mass In Progress'),
                              ('cad_m_approval', 'Mass CAD/CAM Pending Approval'),
                              ('submitted', 'Pending Costing'),
                              ('costing_approval', 'Pending MD Costing Approval'),
                              ('costing_approval2', 'Pending Costing Client Approval'),
                              ('closed', 'D&D Complete'),
                              ('rejected', 'D&D Rejected'),
                              ],
                             default='new',
                             string="DND Stages", tracking=True)
    # -----------approval fields.-------------
    # Three D
    three = fields.Text('3D Model Approval Comments', tracking=True, readonly=True)
    approved_by = fields.Many2one('hr.employee', string='3D Model Approved by', tracking=True, readonly=True)
    drawing_attachment = fields.Binary('Drawing Attachment', readonly=True)

    # 3D Image
    image_approval = fields.Text('Image Approval Comments', tracking=True, readonly=True)
    image_approved_by = fields.Many2one('hr.employee', string='Image Approved By', tracking=True, readonly=True)
    image = fields.Binary(string='3D Image', attachment=True, store=True, readonly=True)
    approval_attachment = fields.Binary('Image Approval Attachment', readonly=True)

    # cam/cad
    cam_approval = fields.Text('CAD & CAM Approval Comments', tracking=True, readonly=True)
    cam_by = fields.Many2one('hr.employee', string='CAD & CAM Approved By', tracking=True, readonly=True)
    # prototype Approval
    prototype_approve = fields.Text('Prototype Approval Comments', tracking=True, readonly=True)
    prototype_by = fields.Many2one('hr.employee', string='Prototype Approved By', tracking=True, readonly=True)
    assigned_by = fields.Many2one('hr.employee', string='Assigned By', tracking=True, readonly=True)
    assigned_to = fields.Many2one('hr.employee', string='3D Assigned To', tracking=True, readonly=True)
    cad_assigned_to = fields.Many2one('hr.employee', string='CAM To', tracking=True, readonly=True)
    assigned_cad = fields.Many2one('hr.employee', string=' CAM Assigned To', tracking=True, readonly=True)
    cad_mass_to = fields.Many2one('hr.employee', string='Mass CAM Assigned To', tracking=True, readonly=True)
    assigned_on = fields.Date('Assigned On', tracking=True, readonly=True)
    state_order = fields.Integer(compute='_compute_state_order', string='State Order')
    complexity = fields.Selection([('complex', 'Complex'), ('normal', 'Normal'), ('simple', 'Simple')],
                                  string='Project Complexity', readonly=True)
    failure_reason = fields.Text('Failure comments')
    point_failed = fields.Selection([('3d', '3D Model'),
                                     ('cam', 'CAM'),
                                     ('punching', 'Punching'),
                                     ('shearing', 'Shearing'),
                                     ('spot', 'Sport_welding'),
                                     ('bending', 'Bending'),
                                     ('mig', 'Mig Welding'),
                                     ('powder', 'Powder Coating')], string='Point(s) Of Failure')

    # ------Product & BOM activities------------
    product = fields.Selection([('p_creation', 'Pending Creation'), ('created', 'Created')],
                               string='Product Creation', default='created', readonly=True)
    bom = fields.Selection([('p_creation', 'Pending Creation'), ('created', 'Created')],
                           string='BOM Done', default='created', readonly=True)
    start_project = fields.Selection([('start', 'Pending Start'), ('started', 'Started')],
                                     string='Start', default='started', readonly=True)
    assign_cad = fields.Selection([('not', 'Pending Assigned'), ('assigned', 'Assigned')],
                                  string='Assign', default='assigned', readonly=True)
    assign_cad_mass = fields.Selection([('not', 'Pending Assigned'), ('assigned', 'Assigned')],
                                       string='Assign State', default='assigned', readonly=True)
    reason = fields.Selection([('cost_high', 'High Cost'), ('not_interested', 'Not Interested')],
                              string='Costing rejection Reason')
    client_attachment = fields.Binary('Prototype Approval Attachment', readonly=True)
    comments = fields.Text(string='Verification Failure Comments', tracking=True)

    # Time spent
    time_spent = fields.Float('Total Time Spent (hrs)', readonly=True)
    three_d_time_spent = fields.Float('3D Time Spent (hrs)', readonly=True)
    cad_time = fields.Float('CAM Time Spent (hrs)', readonly=True)
    cad_mass_time = fields.Float('CAM Mass Time Spent (hrs)', readonly=True)
    qc_comments = fields.Text('Prototype QC comments', readonly=True)

    # Escalation and Inputs Request
    input_remarks = fields.Text(string='Remarks', readonly=True, tracking=True)
    escalation_remarks = fields.Text(string='Justification of Escalation', readonly=True, tracking=True)

    # ---------------------------------DND Application Update Fields ------------------------------------------
    salesperson_priority = fields.Selection([('low', 'Low Priority'), ('medium', 'Medium Priority'),
                                             ('high', 'High Priority')], string='Client Urgency')
    dnd_priority = fields.Selection([('low', 'Low Priority'), ('medium', 'Medium Priority'),
                                     ('high', 'High Priority')], string='DND Priority', readonly=True)
    require_comp_budget = fields.Boolean('Require Budgetary Costing?')
    set_deadline = fields.Datetime(string='DND Deadline', readonly=True, tracking=True)
    projected_deadline = fields.Datetime(string='Projected Deadline', readonly=True, tracking=True)
    input_time = fields.Datetime(string='Input Time', readonly=True)
    input_deadline = fields.Datetime(string='Input Deadline', readonly=True, tracking=True)
    input_delay = fields.Float(string='Input Delay', readonly=True)
    budgetary_approval_time = fields.Datetime(string='Budgetary Cost Approval Time', readonly=True)
    budgetary_approval_deadline = fields.Datetime(string='Budgetary Approval Deadline', readonly=True, tracking=True)
    budgetary_delay = fields.Float(string='Budgetary Approval Delay', readonly=True)
    three_d_deadline = fields.Datetime(string='3D Deadline', readonly=True, tracking=True)
    tree_d_delay = fields.Float(string='3D Delay', readonly=True)
    tree_d_approval_deadline = fields.Datetime(string='3D Approval Deadline', readonly=True, tracking=True)
    cam_deadline = fields.Datetime(string='CAM Deadline', readonly=True, tracking=True)
    cam_drawing_approval = fields.Datetime(string='CAM & Drawing Approval Deadline', readoly=True, tracking=True)
    cam_delay = fields.Float(string='Cam Delay', readonly=True)
    three_d_approval_delay = fields.Float(string='3D Apploval Delay', readonly=True)
    cam_approval_delay = fields.Float(string='Cam Approval Delay', readonly=True)
    prototype_deadline = fields.Datetime(string='Prototype Deadline', readonly=True, tracking=True)
    prototype_delay = fields.Float(string='Prototype Delay', readonly=True)
    escalation_time_request = fields.Datetime(string='Proposed Escalation Deadline', readonly=True)
    escalation_state = fields.Selection([('pending_approval', 'Pending Approval'), ('approved', 'Approved')],
                                        string='Approval State', readonly=True)
    escalation_comments = fields.Text(string='Escalation Approval Remarks', readonly=True)
    budget_approval_comments = fields.Text(string='Approval Comments', readonly=True)
    client_budgetary_comments = fields.Text(string='Client Approval Comments', readonly=True)
    drawing_state = fields.Selection(
        [('pending_assign', 'Pending Assign'), ('upload', 'Upload Drawing'), ('uploaded', 'Uploaded')],
        string='Upload Drawing State', readonly=True)
    drawing_rejection = fields.Text('Drawing rejection Comment')
    budget_approval_time = fields.Datetime(string='Budget Approval Time', readonly=True)
    program_checklist_deadline = fields.Datetime(string='Program Checklist Deadline', readonly=True)
    checklist_delay = fields.Float(string='Program Checklist Delay')
    approval_delay = fields.Float(string='Budgetary Approval Delay')
    budget_approval_attachment = fields.Binary(string='Client Budgetary Approval Attachment')
    # --------------------------imput fields ---------------------------------------------------------------
    length = fields.Integer(string='Length(mm)')
    width = fields.Integer(string='Width(mm)')
    height = fields.Integer(string='Height(mm)')
    product_purpose = fields.Char(string='Purpose Of Product')
    ral_number = fields.Char(string='RAL')
    material_specification = fields.Char(string='Material Specification')
    delay_reason = fields.Text(string='Delay Reason', readonly=True)
    cam_done = fields.Boolean(string='Cam Created', readonly=True)
    drawing_assigned_to = fields.Many2one('hr.employee', string='Drawing Assigned To', readonly=True)

    # -------------------------------Fields to check if there has been a rejection ----------------------------
    cam_drawing_rejected = fields.Boolean(string='Has CAD CAM been rejected?', default=False)
    three_d_rejected = fields.Boolean(string='Has 3D been rejected?', default=False)

    def raise_escalation_request(self):
        return {
            'name': 'Raise An Escalation Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'approval',
            'view_id': self.env.ref('nei-dnd.escalation_date_request').id,
            'target': 'new',
            'context': {
                'input_ids': self.id,
            },
        }

    def view_parameters(self):
        item_id = self.env.context.get('user_name')
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        if item_id == dnd_dep.manager_id.name or self.env.user.login == 'info@neiltd.com' \
                or self.env.user.login == 'topman@neiltd.com':
            input_record = self.env['dnd.inputs'].search([('parent_dnd', '=', self.dnd_no)])
            if input_record:
                return {
                    'name': 'DND Inputs',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.inputs',
                    'res_id': input_record.id,
                    'view_id': self.env.ref('nei-dnd.dnd_inputs').id,
                }
            else:
                return {
                    'name': 'DND Inputs',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.inputs',
                    'domain': [('parent_dnd', '=', self.dnd_no)],
                    'view_id': self.env.ref('nei-dnd.dnd_inputs').id,
                    'context': {
                        'input_id': self.id,
                    },
                }
        else:
            raise ValidationError('This is HOD Part')

    def approve_budget_costing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            attachment = self.env['approval'].create({
                'budget_costing': self.budgetary_costing
            })
            return {
                'name': 'Approve/Reject Budgetary Cost',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'res_id': attachment.id,
                'view_id': self.env.ref('nei-dnd.approve_budgetary_costing').id,
                'target': 'new',
                'context': {
                    'budget_id': self.id,
                },
            }
        else:
            raise ValidationError('Sorry you are not allowed to perform this action')

    # ---------------------------------------- Grab Drawing ----------------------------------------------
    def grab_drawing(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'DRAUGHTSMAN')])
        if item or self.env.user.login == 'info@neiltd.com':
            self.drawing_assigned_to = item.id
            self.write(
                {'drawing_state': 'upload'})
        else:
            raise ValidationError('You are not allowed to do drawing')

    # A function for info to revert data to pending inputs stage
    def revert_to_inputs(self):
        self.write({'state': 'inputs'})

    def get_total_cost(self):
        if self.cost and self.qty:
            self.market_value = self.cost * self.qty

    # is this guy allowed to raise DND request check??
    @api.depends('employee_requesting')
    @api.onchange('employee_requesting')
    def check_employee_details(self):
        item_id = self.env.context.get('user_name')
        if self.user_has_groups(
                "nei-dnd.dnd_admins_creation") and self.employee_requesting.name == item_id or self.env.user.login == 'info@neiltd.com':
            pass
        else:
            self.employee_requesting = None

    # -------- Total Time------
    def compute_time_spent(self):
        for record in self:
            if record.request_time and record.cad_mass_approval:
                time_difference = (record.cad_mass_approval - record.request_time).total_seconds() / 3600.0
                record.time_spent = time_difference
            else:
                record.time_spent = 0.0

    # ---- 3D Time
    def compute_threed_time_spent(self):
        for record in self:
            extra = self.env['activity.log'].search([('dnd_number', '=', self.dnd_no),
                                                     ('state', '=', '3d_approval')])
            if extra:
                average_int_values2 = [record.time_spent for record in extra]
                extra_time = sum(average_int_values2)
                record.three_d_time_spent = extra_time
                time_difference = (datetime.now() - record.three_d_deadline).total_seconds() / 3600.0
                self.tree_d_delay = time_difference
            else:
                record.three_d_time_spent = 0.0

    # ---------CAD CAM Time ---------
    def compute_cad_time_spent(self):
        for record in self:
            logs = self.env['activity.log'].search([('dnd_number', '=', self.dnd_no),
                                                    ('state', '=', 'cad_approval')])
            if logs:
                average_int_values = [record.time_spent for record in logs]
                total_time = sum(average_int_values)
                record.cad_time = total_time
                time_difference = (datetime.now() - record.cam_deadline).total_seconds() / 3600.0
                self.cam_delay = time_difference
            else:
                record.cad_time = 0.0

    # ---------CAD CAM Mass Time ---------
    def compute_cad_mass_time_spent(self):
        for record in self:
            logs = self.env['activity.log'].search([('dnd_number', '=', self.dnd_no),
                                                    ('state', '=', 'cad_m_approval')])
            if logs:
                average_int_values = [record.time_spent for record in logs]
                total_time = sum(average_int_values)
                record.cad_mass_time = total_time
            else:
                time_difference = (record.cad_mass_finish - record.cad_mass_start).total_seconds() / 3600.0
                record.cad_mass_time = 0.0

    def upload_costing(self):
        item_id = self.env.context.get('user_name')
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        if item_id == dnd_dep.manager_id.name or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Costing Upload',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'costing',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'costing_id': self.id,
                },
            }
        else:
            raise ValidationError('Only D&D HOD is allowed to submit costing')

    # View inspection
    def view_inspection_form(self):
        return {
            'name': 'Inspection Forms',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'prototype',
            'domain': [('parent_dnd', '=', self.dnd_no)],
        }

    def view_verification_form(self):
        return {
            'name': 'Inspection Forms',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'verification.form',
            'domain': [('parent_dnd', '=', self.dnd_no)],
        }

    def view_activity_logs(self):
        return {
            'name': 'Activity Logs',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'activity.log',
            'domain': [('dnd_number', '=', self.dnd_no)],
        }

    def approve_costing(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            item = self.env['costing'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submit')])
            return {
                'name': 'Costing Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'costing',
                'res_id': item.id,
                'context': {
                    'costing_id': self.id,
                },
            }
        else:
            raise ValidationError('Only MD can approve costing at this stage.')

    def cam_check_list(self):
        item_id = self.env.context.get('user_name')
        employee_logged = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'PROGRAMMER')])
        employee = self.env['hr.employee'].search([('name', '=', item_id)])
        if self.state != 'p_checklist':
            if employee or self.env.user.login == 'info@neiltd.com':
                existing = self.env['cam.checklist'].search([('parent_dnd', '=', self.dnd_no)])
                if existing:
                    return {
                        'name': 'Program Checklist',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'cam.checklist',
                        'res_id': existing.id,
                    }
                else:
                    raise ValidationError('The checklist is not done yet')
            else:
                raise ValidationError('You can do program checklist')
        else:
            if employee_logged and employee_logged != self.cad_assigned_to or self.env.user.login == 'info@neiltd.com':
                existing = self.env['cam.checklist'].search([('parent_dnd', '=', self.dnd_no)])
                if existing:
                    return {
                        'name': 'Program Checklist',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'cam.checklist',
                        'res_id': existing.id,
                    }
                else:
                    item = self.env['cam.checklist'].create({
                        'parent_dnd': self.dnd_no,
                        'created_by': item_id,
                    })
                    return {
                        'name': 'Program Checklist',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'cam.checklist',
                        'res_id': item.id,
                    }
            else:
                raise ValidationError('You can not perform check for a program done by you.')

    def approve_costing_client(self):
        if self.env.user.login == self.raised_by.login or self.env.user.login == 'info@neiltd.com':
            item = self.env['costing'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'client')])
            return {
                'name': 'Costing Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'costing',
                'res_id': item.id,
                'context': {
                    'costing_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to approve for the client.')

    def product_created(self):
        item_id = self.env.context.get('user_name')
        valid_user = self.env['dnd.parameters'].search(
            [('create_item', '=', 'product'), ('employee.name', '=', item_id)])
        if self.env.user.login == 'info@neiltd.com' or valid_user:
            self.product = 'created'
            self.bom = 'p_creation'
            self.bom_creation_request()
            self.product_creation = datetime.now()
        else:
            raise ValidationError('Sorry, You are not allowed to create product.')

    def bom_created_function(self):
        item_id = self.env.context.get('user_name')
        valid_user = self.env['dnd.parameters'].search([('create_item', '=', 'bom'), ('employee.name', '=', item_id)])
        if self.env.user.login == 'info@neiltd.com' or valid_user:
            self.bom = 'created'
            self.bom_created = datetime.now()
        else:
            raise ValidationError('Sorry, you are not allowed to create BOM.')

    def _compute_state_order(self):
        order = {
            'new': 1,
            'submitted': 2,
            'assign': 3,
            '3d_approval': 4,
            '3d_image': 5,
            'cad_p_assign': 6,
            'cad_approval': 7,
            'p_creation': 8,
            'p_inspection': 9,
            'cad_mass': 10,
            'cad_m_approval': 11,
            'closed': 12,
        }
        for record in self:
            record.state_order = order.get(record.state, 0)

    def submit_request(self):
        if not self.dnd_no:
            self.dnd_no = self.env['ir.sequence'].next_by_code('dnd.main')
        self.write(
            {'state': 'inputs'})
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        self.request_time = datetime.now()
        # Setting project deadline and DND deadline on submission of a request
        if self.salesperson_priority == 'high':
            self.set_deadline = working_hours.plan_hours(32, fields.Datetime.now(),
                                                         compute_leaves=True)
            self.projected_deadline = working_hours.plan_hours(32, fields.Datetime.now(),
                                                               compute_leaves=True)
            self.input_deadline = working_hours.plan_hours(6, fields.Datetime.now(),
                                                           compute_leaves=True)
        elif self.salesperson_priority == 'medium':
            self.set_deadline = working_hours.plan_hours(48, fields.Datetime.now(),
                                                         compute_leaves=True)
            self.projected_deadline = working_hours.plan_hours(48, fields.Datetime.now(),
                                                               compute_leaves=True)
            self.input_deadline = working_hours.plan_hours(15, fields.Datetime.now(),
                                                           compute_leaves=True)
        elif self.salesperson_priority == 'low':
            self.set_deadline = working_hours.plan_hours(64, fields.Datetime.now(),
                                                         compute_leaves=True)
            self.projected_deadline = working_hours.plan_hours(64, fields.Datetime.now(),
                                                               compute_leaves=True)
            self.input_deadline = working_hours.plan_hours(24, fields.Datetime.now(),
                                                           compute_leaves=True)
        self.design_request_email()

    def deadline_adjustment(self):
        # setting projected deadline and DND deadline on input submission
        # Budgetary approval time is 12 hrs
        if not self.dnd_priority:
            self.dnd_priority = 'medium'
        if self.require_comp_budget:
            working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
            if self.dnd_priority == 'high':
                self.set_deadline = working_hours.plan_hours(32, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(32, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected dates
                self.three_d_deadline = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(14, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d approval deadline
                self.budgetary_approval_deadline = working_hours.plan_hours(6, fields.Datetime.now(),
                                                                            compute_leaves=True)  # Budget deadline
                self.cam_deadline = working_hours.plan_hours(18, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(19, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(20, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(32, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
            elif self.dnd_priority == 'medium':
                self.set_deadline = working_hours.plan_hours(48, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(48, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected date
                self.three_d_deadline = working_hours.plan_hours(10, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d Approval deadline
                self.budgetary_approval_deadline = working_hours.plan_hours(9, fields.Datetime.now(),
                                                                            compute_leaves=True)  # Budget deadline
                self.cam_deadline = working_hours.plan_hours(28, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(29, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(30, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(48, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
            elif self.dnd_priority == 'low':
                self.set_deadline = working_hours.plan_hours(64, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(64, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected deadline
                self.three_d_deadline = working_hours.plan_hours(26, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(28, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d Approval deadline
                self.budgetary_approval_deadline = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                            compute_leaves=True)  # Budget deadline
                self.cam_deadline = working_hours.plan_hours(38, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(39, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(40, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(64, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
        else:
            working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
            if self.dnd_priority == 'high':
                self.set_deadline = working_hours.plan_hours(26, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(26, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected dates
                self.three_d_deadline = working_hours.plan_hours(6, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(7, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d approval deadline
                self.cam_deadline = working_hours.plan_hours(11, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(13, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(26, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
            elif self.dnd_priority == 'medium':
                self.set_deadline = working_hours.plan_hours(39, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(39, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected date
                self.three_d_deadline = working_hours.plan_hours(9, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(10, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d Approval deadline
                self.cam_deadline = working_hours.plan_hours(16, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(17, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(18, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(39, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
            elif self.dnd_priority == 'low':
                self.set_deadline = working_hours.plan_hours(52, fields.Datetime.now(),
                                                             compute_leaves=True)  # Actual deadline
                self.projected_deadline = working_hours.plan_hours(52, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Projected deadline
                self.three_d_deadline = working_hours.plan_hours(11, fields.Datetime.now(),
                                                                 compute_leaves=True)  # 3d deadline
                self.tree_d_approval_deadline = working_hours.plan_hours(13, fields.Datetime.now(),
                                                                         compute_leaves=True)  # 3d Approval deadline
                self.cam_deadline = working_hours.plan_hours(21, fields.Datetime.now(),
                                                             compute_leaves=True)  # Cam deadline
                self.program_checklist_deadline = working_hours.plan_hours(22, fields.Datetime.now(),
                                                                           compute_leaves=True)  # Program checklist deadline
                self.cam_drawing_approval = working_hours.plan_hours(23, fields.Datetime.now(),
                                                                     compute_leaves=True)  # Cam Approval deadline
                self.prototype_deadline = working_hours.plan_hours(52, fields.Datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
        # Checking if there is a delay and adjust deadlines accordingly

        if self.input_deadline:
            self.input_delay = (datetime.now() - self.request_time).total_seconds() / 3600.0
        if self.escalation_state == 'approved':
            self.action_approve_escalation_effect()

    def update_deadlines_on_image_approval(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if self.dnd_priority == 'high':
            self.projected_deadline = working_hours.plan_hours(18, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected dates
            self.cam_deadline = working_hours.plan_hours(4, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(5, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(6, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(18, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        elif self.dnd_priority == 'medium':
            self.projected_deadline = working_hours.plan_hours(27, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected date
            self.cam_deadline = working_hours.plan_hours(7, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(8, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(9, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(27, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        elif self.dnd_priority == 'low':
            self.projected_deadline = working_hours.plan_hours(36, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected deadline
            self.cam_deadline = working_hours.plan_hours(10, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(11, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(36, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        if self.escalation_state == 'approved':
            self.action_approve_escalation_effect()

    def action_approve_escalation_request(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Approve/Reject Escalation Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'view_id': self.env.ref('nei-dnd.approve_escalation_request').id,
                'target': 'new',
                'context': {
                    'dnd_id': self.id,
                },
            }

    def action_approve_escalation_effect(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        self.set_deadline = self.escalation_time_request
        self.prototype_deadline = self.escalation_time_request
        # total_time = (self.escalation_time_request - self.request_time).total_seconds() / 3600.0
        if self.escalation_time_request > self.request_time:
            print('Wn=ent to if')
            total_time = working_hours.get_work_hours_count(self.request_time, self.escalation_time_request,
                                                            compute_leaves=True)
        else:
            print('went to else')
            total_time = -working_hours.get_work_hours_count(self.escalation_time_request, self.request_time,
                                                             compute_leaves=True)
        # changing the Dates
        budget_ratio = total_time * (6 / 32)
        three_d_new_deadline = total_time * (6 / 32)
        three_d_approval_new = total_time * (2 / 32)
        cam_new_deadline = total_time * (4 / 32)
        program_checklist = total_time * (1 / 32)
        cam_drawing_approval_deadline = total_time * (1 / 32)
        prototype = total_time * (12 / 32)
        self.three_d_deadline = working_hours.plan_hours(three_d_new_deadline, self.three_d_deadline,
                                                         compute_leaves=True)
        self.tree_d_approval_deadline = working_hours.plan_hours(three_d_approval_new, self.tree_d_approval_deadline,
                                                                 compute_leaves=True)
        self.cam_deadline = working_hours.plan_hours(cam_new_deadline, self.cam_deadline,
                                                     compute_leaves=True)
        self.cam_drawing_approval = working_hours.plan_hours(cam_drawing_approval_deadline, self.cam_drawing_approval,
                                                             compute_leaves=True)
        self.program_checklist_deadline = working_hours.plan_hours(program_checklist, self.program_checklist_deadline,
                                                                   compute_leaves=True)
        self.budgetary_approval_deadline = working_hours.plan_hours(budget_ratio, self.budgetary_approval_deadline,
                                                                    compute_leaves=True)
        self.prototype_deadline = self.prototype_deadline + timedelta(hours=prototype)
        self.prototype_deadline = working_hours.plan_hours(prototype, self.prototype_deadline,
                                                           compute_leaves=True)
        if self.escalation_state == 'pending_approval':
            self.escalation_approval_effect()
        self.escalation_state = 'approved'

    # ----------------------------------------Action approval of budgetary costing ----------------------------------
    def time_adjustment_on_costing_approval(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if datetime.now() > self.budgetary_approval_deadline:
            print('Wn=ent to if')
            total_time = working_hours.get_work_hours_count(self.budgetary_approval_deadline, datetime.now(),
                                                            compute_leaves=True)
        else:
            print('went to else')
            total_time = -working_hours.get_work_hours_count(datetime.now(), self.budgetary_approval_deadline,
                                                             compute_leaves=True)
        self.budgetary_delay = total_time
        self.three_d_deadline = working_hours.plan_hours(total_time, self.three_d_deadline,
                                                         compute_leaves=True)  # 3d deadline
        self.tree_d_approval_deadline = working_hours.plan_hours(total_time, self.tree_d_approval_deadline,
                                                                 compute_leaves=True)  # 3d deadline
        self.cam_deadline = working_hours.plan_hours(total_time, self.cam_deadline,
                                                     compute_leaves=True)  # budget deadline
        self.cam_drawing_approval = working_hours.plan_hours(total_time, self.cam_drawing_approval,
                                                             compute_leaves=True)  # budget deadline
        self.budgetary_approval_time = datetime.now()  # Budget deadline
        self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                           compute_leaves=True)  # Prototype deadline
        self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                           compute_leaves=True)  # Projected deadline

    # -----------------------------------adjusting deadlines on 3D submission ------------------------------------------
    def adjust_time_on_three_d_submission(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if not self.three_d_rejected or self.escalation_state != 'approved':
            if datetime.now() > self.three_d_deadline:
                print('Wn=ent to if')
                total_time = working_hours.get_work_hours_count(self.three_d_deadline, datetime.now(),
                                                                compute_leaves=True)
            else:
                print('went to else')
                total_time = -working_hours.get_work_hours_count(datetime.now(), self.three_d_deadline,
                                                                 compute_leaves=True)
            self.tree_d_delay = total_time
            self.tree_d_approval_deadline = working_hours.plan_hours(total_time, self.tree_d_approval_deadline,
                                                                     compute_leaves=True)  # approval
            self.cam_deadline = working_hours.plan_hours(total_time, self.cam_deadline,
                                                         compute_leaves=True)  # budget deadline
            self.cam_drawing_approval = working_hours.plan_hours(total_time, self.cam_drawing_approval,
                                                                 compute_leaves=True)  # budget deadline
            self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                               compute_leaves=True)  # Prototype deadline
            self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                               compute_leaves=True)  # Projected deadline
        else:
            self.tree_d_approval_deadline = working_hours.plan_hours(2, datetime.now(),
                                                                     compute_leaves=True)
            print('This 3D has a rejection history')

    # -----------------------------------adjusting deadlines on 3D Approval ------------------------------------------
    def adjust_time_on_three_d_approval(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if not self.three_d_rejected:
            if datetime.now() < self.tree_d_approval_deadline:
                print('Went to if')
                total_time = working_hours.get_work_hours_count(self.tree_d_approval_deadline, datetime.now(),
                                                                compute_leaves=True)
            else:
                print('went to else')
                total_time = -working_hours.get_work_hours_count(datetime.now(), self.tree_d_approval_deadline,
                                                                 compute_leaves=True)
            self.three_d_approval_delay = total_time
            self.cam_deadline = working_hours.plan_hours(total_time, self.cam_deadline,
                                                         compute_leaves=True)  # budget deadline
            self.cam_drawing_approval = working_hours.plan_hours(total_time, self.cam_drawing_approval,
                                                                 compute_leaves=True)  # budget deadline
            self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                               compute_leaves=True)  # Prototype deadline
            self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                               compute_leaves=True)  # Projected deadline
        else:
            if self.escalation_state == 'approved':
                self.action_approve_escalation_effect()
            print('This has a rejection History')

    # -----------------------------------adjusting deadlines on 3D Image Approval -------------------------------------
    def image_approval_effect_on_deadlines(self):
        self.drawing_state = 'pending_assign'
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if self.dnd_priority == 'high':
            self.projected_deadline = working_hours.plan_hours(18, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected dates
            self.cam_deadline = working_hours.plan_hours(4, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(5, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(6, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(18, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        elif self.dnd_priority == 'medium':
            self.projected_deadline = working_hours.plan_hours(27, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected date
            self.cam_deadline = working_hours.plan_hours(7, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(8, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(9, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(27, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        elif self.dnd_priority == 'low':
            self.projected_deadline = working_hours.plan_hours(36, fields.Datetime.now(),
                                                               compute_leaves=True)  # Projected deadline
            self.cam_deadline = working_hours.plan_hours(10, fields.Datetime.now(),
                                                         compute_leaves=True)  # Cam deadline
            self.program_checklist_deadline = working_hours.plan_hours(11, fields.Datetime.now(),
                                                                       compute_leaves=True)  # Program checklist deadline
            self.cam_drawing_approval = working_hours.plan_hours(12, fields.Datetime.now(),
                                                                 compute_leaves=True)  # Cam Approval deadline
            self.prototype_deadline = working_hours.plan_hours(36, fields.Datetime.now(),
                                                               compute_leaves=True)  # Prototype deadline
        if self.escalation_state == 'approved':
            self.action_approve_escalation_effect()

    # ----------------------------------------cam submission ---------------------------------------------------
    def cam_submission_effect_on_deadlines(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if not self.cam_drawing_rejected:
            if datetime.now() < self.cam_deadline:
                print('Wn=ent to if')
                total_time = working_hours.get_work_hours_count(self.cam_deadline, datetime.now(),
                                                                compute_leaves=True)
            else:
                print('went to else')
                total_time = -working_hours.get_work_hours_count(datetime.now(), self.cam_deadline,
                                                                 compute_leaves=True)
            self.three_d_approval_delay = total_time
            self.cam_drawing_approval = working_hours.plan_hours(total_time, self.cam_drawing_approval,
                                                                 compute_leaves=True)  # budget deadline
            self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                               compute_leaves=True)  # Prototype deadline
            self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                               compute_leaves=True)  # Projected deadline
        else:
            self.program_checklist_deadline = working_hours.plan_hours(1, datetime.now(),
                                                                       compute_leaves=True)
            print('This has a rejection History')

    # --------------------------------Date adjustments on program checklist ----------------------------------------
    def program_checklist_effect_on_deadlines(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if not self.cam_drawing_rejected:
            if datetime.now() < self.cam_deadline:
                print('Wn=ent to if')
                total_time = working_hours.get_work_hours_count(self.cam_deadline, datetime.now(),
                                                                compute_leaves=True)
            else:
                print('went to else')
                total_time = -working_hours.get_work_hours_count(datetime.now(), self.cam_deadline,
                                                                 compute_leaves=True)
            self.three_d_approval_delay = total_time
            self.cam_drawing_approval = working_hours.plan_hours(2, datetime.now(),
                                                                 compute_leaves=True)
            self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                               compute_leaves=True)  # Prototype deadline
            self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                               compute_leaves=True)  # Projected deadline
        else:
            self.cam_drawing_approval = working_hours.plan_hours(2, datetime.now(),
                                                                 compute_leaves=True)
            if self.escalation_state == 'approved':
                self.action_approve_escalation_effect()
            print('This has a rejection History')

    # ------------------------------------- Adjust Time On Approval Of CAM ------------------------------------------

    def adjust_deadline_cam_approval(self):
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week')], limit=1)
        if not self.cam_drawing_rejected:
            total_time = (datetime.now() - self.cam_drawing_approval).total_seconds() / 3600.0
            if datetime.now() < self.cam_deadline:
                print('Wn=ent to if')
                total_time = working_hours.get_work_hours_count(self.cam_drawing_approval, datetime.now(),
                                                                compute_leaves=True)
            else:
                print('went to else')
                total_time = -working_hours.get_work_hours_count(datetime.now(), self.cam_drawing_approval,
                                                                 compute_leaves=True)
            self.cam_approval_delay = total_time
            self.prototype_deadline = working_hours.plan_hours(total_time, self.prototype_deadline,
                                                               compute_leaves=True)  # Prototype deadline
            self.projected_deadline = working_hours.plan_hours(total_time, self.projected_deadline,
                                                               compute_leaves=True)  # Projected deadline
        else:
            if self.dnd_priority == 'high':
                self.prototype_deadline = working_hours.plan_hours(12, datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
                self.projected_deadline = working_hours.plan_hours(12, datetime.now(),
                                                                   compute_leaves=True)  # Projected deadline
            elif self.dnd_priority == 'medium':
                self.prototype_deadline = working_hours.plan_hours(18, datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
                self.projected_deadline = working_hours.plan_hours(18, datetime.now(),
                                                                   compute_leaves=True)  # Projected deadline
            elif self.dnd_priority == 'low':
                self.prototype_deadline = working_hours.plan_hours(24, datetime.now(),
                                                                   compute_leaves=True)  # Prototype deadline
                self.projected_deadline = working_hours.plan_hours(24, datetime.now(),
                                                                   compute_leaves=True)  # Projected deadline
            if self.escalation_state == 'approved':
                self.action_approve_escalation_effect()

    # -------------------------------------- Prototype approval effect on time ---------------------------------------
    def calculate_prototype_delay(self):
        total_time = (datetime.now() - self.cam_deadline).total_seconds() / 3600.0
        self.prototype_delay = total_time

    def budgetary_costing_client_approval(self):
        item_id = self.env.context.get('user_name')
        if self.env.user.login == 'info@neiltd.com' or self.employee_requesting.name == item_id:
            return {
                'name': 'Approve/Reject Budgetary Cost',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'view_id': self.env.ref('nei-dnd.client_approve_budgetary_costing').id,
                'target': 'new',
                'context': {
                    'budget_id': self.id,
                },
            }
        else:
            raise ValidationError('Sorry looks like you need to login afresh or maybe you did not raise the request')

    def cad_cam(self):
        item_id = self.env.context.get('user_name')
        if item_id == self.cad_assigned_to.name or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'CAM',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'cad.cam',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'cam_id': self.id,
                },
            }
        else:
            raise ValidationError('Sorry, this task is not assigned to you')

    def approve_cad_cam(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search(
            [('name', '=', item_id), ('job_title', 'ilike', 'DESIGN & DEVELOPMENT COORDINATOR')])
        if employee or self.env.user.login == 'info@neiltd.com':
            item = self.env['cad.cam'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submit')], limit=1)
            item.drawing = self.drawing_attachment
            return {
                'name': 'CAM',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'cad.cam',
                'res_id': item.id,
                'context': {
                    'cam_id': self.id,
                },
            }
        else:
            raise ValidationError('Access denied')

    # ------------------------------ 3D model Verification -----------------------------------
    def three_d_model_verification(self):
        input_record = self.env['dnd.inputs'].search([('parent_dnd', '=', self.dnd_no)])
        if input_record:
            return {
                'name': 'DND Inputs',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.inputs',
                'res_id': input_record.id,
                'view_id': self.env.ref('nei-dnd.three_d_model_verification').id,
            }
        else:
            raise ValidationError('Looks like there is an input issues')

    # View prototype that did not go through
    def view_prototype(self):
        return {
            'name': 'Prototype Records',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'prototype',
            'domain': [('parent_dnd', '=', self.dnd_no)],
        }

    # ---Upload Drawing-------

    def upload_drawing(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'DRAUGHTSMAN')])
        if employee or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Upload Drawing',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'drawing.pdf',
                'domain': [('parent_dnd', '=', self.dnd_no), ('state', '=', 'new')],
                'target': 'new',
                'context': {
                    'drawing_id': self.id,
                },
            }
        else:
            raise ValidationError('Sorry you can perform this action')

    # ------------ 3D Design ---------------------------

    def three_d(self):
        item_id = self.env.context.get('user_name')
        if self.assigned_to.name == item_id or self.env.user.login == 'info@neiltd.com':
            return {
                'name': '3D Design',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.stages',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'to_3d': self.id,
                },
            }
        else:
            raise ValidationError('Sorry, this task is not assigned to you')

    def three_d_approval_function(self):
        item_id = self.env.context.get('user_name')
        if self.assigned_to.name == item_id:
            raise ValidationError('You are not permitted to approve your own work')
        else:
            employee = self.env['hr.employee'].search([('name', '=', item_id)])
            if employee.department_id.name == 'D&D' or self.env.user.login == 'info@neiltd.com':
                item = self.env['dnd.stages'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submit')])
                return {
                    'name': '3D Design',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.stages',
                    'res_id': item.id,
                    'context': {
                        'to_3d': self.id,
                    },
                }
            else:
                raise ValidationError('Only members of DND department can approve 3D')

    # -----------------Prototype----------------
    def prototype_btn(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', item_id),
                                                   ('job_title', 'ilike', 'DESIGN & DEVELOPMENT COORDINATOR')])
        if employee or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'DND Prototype',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'prototype',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'prototype_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to perform this action')

    # prototype inspection
    def prototype_inspection(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', item_id),
                                                   ('job_title', 'ilike', 'DESIGN & DEVELOPMENT COORDINATOR')])
        if employee or self.env.user.login == 'info@neiltd.com':
            self.prototype_start = datetime.now()
            item = self.env['prototype'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submit')])
            return {
                'name': 'DND Prototype',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'prototype',
                'res_id': item.id,
                'context': {
                    'prototype_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to create prototype form')

    # After Prototype Inspection is done QC Comes in and will be doing checks
    # Qc creating the verification form
    def action_create_verification_form(self):
        item_id = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'QC')])
        if employee or self.env.user.login == 'info@neiltd.com':
            # Create record for verification
            validation_form = self.env['verification.form'].create({
                'parent_dnd': self.dnd_no,
                'status': 'verification',
                'product_name': self.product_name,

            })
            dnd_inputs = self.env['dnd.inputs'].search([('parent_dnd', '=', self.dnd_no)], limit=1)
            for each in dnd_inputs.input_ids:
                self.env['verification.details'].create({
                    'requirement': each.parameter_name,
                    'verification_ids': validation_form.id,
                })
            return {
                'name': 'Verification Form',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'verification.form',
                'res_id': validation_form.id,
                'view_id': self.env.ref('nei-dnd.dnd_verification_form').id,
                'context': {
                    'verification_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to perform this action')

    def action_approve_verification(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            to_verify = self.env['verification.form'].search([('parent_dnd', '=', self.dnd_no),
                                                              ('status', '=', 'approval')], limit=1)
            if to_verify:
                return {
                    'name': 'Verification Form',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'verification.form',
                    'res_id': to_verify.id,
                    'view_id': self.env.ref('nei-dnd.dnd_verification_form').id,
                }
        else:
            raise ValidationError('You can not perform this action')

    # This should be a Validation form
    def client_inspection(self):
        item_id = self.env.context.get('user_name')
        if self.env.user.login == self.raised_by.login or self.env.user.login == 'info@neiltd.com' or \
                self.employee_requesting.name == item_id:
            return {
                'name': 'Client Validation Form',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'validation.form',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'validation_id': self.id,
                },
            }
        else:
            raise ValidationError('You can not perform this action')

    # --------------- 3D Image-------------

    def upload_image(self):
        return {
            'name': '3D Image',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'three.image',
            'domain': [('parent_dnd', '=', self.dnd_no)],
            'target': 'new',
            'context': {
                'image_id': self.id,
            },
        }

    def three_image(self):
        item_id = self.env.context.get('user_name')
        if self.employee_requesting.name == item_id or self.env.user.login == 'info@neiltd.com' or self.env.user.login == self.raised_by.login:
            item = self.env['three.image'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submitted')])
            return {
                'name': '3D Image',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'three.image',
                'res_id': item.id,
                'context': {
                    'image_id': self.id,
                },
            }
        else:
            raise ValidationError('Only Requestor can approve on behalf of the client')

    # --------------Assign DND-----------------

    def assign_dnd(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id)])
        if item.department_id.name == 'D&D' or self.env.user.login == 'info@neiltd.com':
            self.assigned_to = item.id
            self.write(
                {'state': 'p_start'})
        else:
            raise ValidationError('You are not allowed to assign D&D Projects')

    #  Assign CAD
    def assign_cad_dnd(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'PROGRAMMER')])
        if item or self.env.user.login == 'info@neiltd.com':
            self.cad_assigned_to = item.id
            self.write(
                {'state': 'cad_assigned'})
        else:
            raise ValidationError('You are not allowed to assign CAD/CAM Projects')

    # Start cad prototype
    def start_prototype_cad(self):
        item_id = self.env.context.get('user_name')
        if self.cad_assigned_to.name == item_id or self.env.user.login == 'info@neiltd.com':
            self.write(
                {'state': 'cad_in'})
            self.cad_start = datetime.now()
        else:
            raise ValidationError('Sorry, the task is not assigned to you')

    def action_start_project(self):
        item_id = self.env.context.get('user_name')
        if self.assigned_to.name == item_id or self.env.user.login == 'info@neiltd.com':
            self.three_d_start = datetime.now()
            self.start_project = 'started'
            self.write(
                {'state': 'assign'})
        else:
            raise ValidationError('Sorry, this task  has not been assigned to you.')

    # CAD CAM assign button
    def start_cad_mass(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id), ('job_title', 'ilike', 'PROGRAMMER')])
        if item or self.env.user.login == 'info@neiltd.com':
            self.cad_mass_to = item.id
            self.state = 'cad_mass_start'
        else:
            raise ValidationError('You are not allowed to assign CAD/CAM Projects')

    def start_task(self):
        item_id = self.env.context.get('user_name')
        if self.cad_mass_to.name == item_id or self.env.user.login == 'info@neiltd.com':
            self.state = 'cad_mass_in'
            self.cad_mass_start = datetime.now()
        else:
            raise ValidationError('Something very terrible happened')

    def submit_cad_mass(self):
        item_id = self.env.context.get('user_name')
        if self.cad_mass_to.name == item_id or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'CAM Mass',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'cad_cam.mass',
                'domain': [('parent_dnd', '=', self.dnd_no)],
                'target': 'new',
                'context': {
                    'cam_id': self.id,
                },
            }
        else:
            raise ValidationError('Sorry this project task is not assigned to you')

    def approve_cad_mass(self):
        login_user = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', login_user)])
        if employee.job_title == 'QC & QHSE COORDINATOR' or employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' or self.env.user.login == 'info@neiltd.com':
            item = self.env['cad_cam.mass'].search([('parent_dnd', '=', self.dnd_no), ('state', '=', 'submit')])

            return {
                'name': 'CAM Mass Production',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'cad_cam.mass',
                'res_id': item.id,
                'context': {
                    'cam_id': self.id,
                },
            }
        else:
            raise ValidationError('Only QC and Production Manager are allowed to approve CAD/CAM Mass Production.')

    # ---------------------------------Emails--------------------------------------------------------------------------
    # ----------- Request Email ------------
    def design_request_email(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        if not self.require_comp_budget:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = (
                f'Dear {dnd_dep.manager_id.name},<br>'
                f'Please be informed that {self.raised_by.name} has raised a DND request for {self.product_name}'
                f'(Request Number: {self.dnd_no}).<br>'
                f'This request is currently pending your inputs for further processing.<br>'
                f'Please provide inputs by {self.input_deadline + timedelta(hours=3)}<br>'
                f'You can view more details and provide input by clicking the link below:<br>'
                f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
                f'Kind regards,<br>'
                f'{self.raised_by.name}'
            )
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': dnd_dep.manager_id.work_email,
                'email_cc': 'alpesh@neiltd.com',
                'subject': 'DND Request Pending Your Input',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)
        else:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = (
                f'Dear {dnd_dep.manager_id.name},<br>'
                f'This is to inform you that {self.employee_requesting.name} has submitted a DND Request for '
                f'{self.product_name} (Request Number: {self.dnd_no}).<br>'
                f'The request requires budgetary costing for further processing.<br>'
                f'Please submit the budgetary cost by {self.input_deadline + timedelta(hours=3)} <br>'
                f'You can access additional details and review the request by clicking the link below:<br>'
                f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
                f'Should you have any questions or need further clarification, feel free to reach out.<br><br>'
                f'Best regards,<br>'
                f'{self.raised_by.name}'
            )

            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': dnd_dep.manager_id.work_email,
                'email_cc': 'alpesh@neiltd.com',
                'subject': 'D&D Request',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    # Send Email for input request
    def action_send_input_request(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {self.employee_requesting.name},<br><br>'
            f'We would like to inform you that the DND team has sent an input request regarding DND {self.product_name}'
            f' number {self.dnd_no}.<br><br>'
            f'Please provide the necessary additional details as requested.<br><br>'
            f'Remarks regarding the input request: <u>{self.input_remarks}</u>.<br><br>'
            f'You can view more details and respond by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
            f'Kind regards,<br>'
            f'The DND Team'
        )

        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': self.employee_requesting.work_email,
            'subject': 'DND Input Request',
            'body_html': email_body
        })
        template.send_mail(self.id, force_send=True)

    def back_to_input(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {dnd_dep.manager_id.name},<br><br>'
            f'We would like to inform you that the {self.product_name} product for DND number {self.dnd_no}'
            f' has been sent back to input by the client due to design improvement.<br>'
            f'Please make the necessary adjustments in the inputs so that the design can proceed.<br>'
            f'Client remarks: {self.client_budgetary_comments}<br>'
            f'You can view more details and respond by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
            f'Kind regards,<br>'
        )

        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': dnd_dep.manager_id.work_email,
            'subject': 'Budgetary Costing Rejected By Client',
            'body_html': email_body
        })
        template.send_mail(self.id, force_send=True)

    # ---------------------- Drawing rejected -----------------------------------------------------------
    def drawing_rejected(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {self.drawing_assigned_to.name},<br><br>'
            f'We would like to inform you that the drawing for DND {self.product_name} DND number {self.dnd_no}'
            f' has been rejected.<br><br>'
            f'Please re upload for approval.<br><br>'
            f'Remarks : <u>{self.drawing_rejection}</u>.<br><br>'
            f'You can view more details and respond by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
            f'Kind regards,<br>'
            f'The DND Team'
        )

        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': self.drawing_assigned_to.work_email,
            'subject': 'Drawing rejected',
            'body_html': email_body
        })
        template.send_mail(self.id, force_send=True)

    # --------------------------------------------Escalation request emails -------------------------------------------
    def action_send_escalation_request_email(self):
        self.escalation_state = 'pending_approval'
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear Alpesh,<br><br>'
            f'We are requesting additional time to work on  DND number {self.dnd_no} request product '
            f'name {self.product_name}.<br>'
            f'Justification for the request: <b>{self.escalation_remarks}</b>.<br>'
            f'The deadline adjustment is from {self.set_deadline + timedelta(hours=3)} to'
            f' {self.escalation_time_request + timedelta(hours=3)}<br>'
            f'You can view more details:<br>'
            f'<a href="https://odoo.neiltd.com/web#id={self.id}">View DND Request</a><br><br>'
            f'Kind regards,<br>'
            f'The DND Team'
        )
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'alpesh@neiltd.com',
            'subject': 'DND Escalation Request',
            'body_html': email_body
        })
        template.send_mail(self.id, force_send=True)

    # -----------------------------------Escalation declined or approved email ---------------------------------------
    def escalation_rejection_effect(self):
        self.escalation_state = None
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {dnd_dep.manager_id.name} ,<br>' \
                     f'Kindly note that your {self.product_name} DND' \
                     f' escalation request for {self.dnd_no} has been rejected.' \
                     f'The deadline to the DND request remain to be {self.request_time + timedelta(hours=3)}.<br> '
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': dnd_dep.manager_id.work_email,
                        'subject': f'D&D Escalation Request Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def escalation_approval_effect(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {dnd_dep.manager_id.name} ,<br>' \
                     f'Kindly note that your {self.product_name} DND' \
                     f' escalation request for {self.dnd_no} has been approved.' \
                     f'The deadline to the DND request remain to be {self.set_deadline + timedelta(hours=3)}.<br> '
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': dnd_dep.manager_id.work_email,
                        'subject': f'D&D Escalation Request Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    # -----------------------------------------Budgetary Emails -----------------------------------------------
    def action_send_approval_request(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'To Management<br' \
                     f'Find the attached budgetary costing for {self.product_name} DND number {self.dnd_no} ' \
                     f'request sent to you for approval .<br>' \
                     f'Please approve the budgetary costing by {self.budgetary_approval_deadline}<br>' \
                     f'Click the link below to approve/ Reject the budgetary costing.<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=dnd.main">' \
                     f'View Request</a>'

        if self.budgetary_costing:
            mime_type, _ = mimetypes.guess_type('Budgetary Costing')
            mime_type = mime_type or 'application/octet-stream'

            # Clear previous attachments
            template.write({
                'attachment_ids': [(5, 0, 0)]
            })

            # Create the new attachment
            attachment = self.env['ir.attachment'].create({
                'name': 'Budgetary Costing Document',
                'type': 'binary',
                'datas': self.budgetary_costing,
                'res_model': 'dnd.main',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Update email template with attachment and email details
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'niraj@neiltd.com, alpesh@neiltd.com',
                'subject': f'{self.dnd_no} Budgetary Costing Approval Request',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            # Send the email
        template.send_mail(self.id, force_send=True)
        # Clear attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)]
        })

    def reject_budgetary_costing(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {dnd_dep.manager_id.name} ,<br>' \
                     f'Kindly note that your {self.product_name} DND' \
                     f' Costing has been rejected by the management.<br>' \
                     f'Remarks : {self.budget_approval_comments}<br>' \
                     f'Please re-do the costing.<br> '
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': dnd_dep.manager_id.work_email,
                        'subject': f'Budgetary Costing Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def management_approve_budgetary_effect(self):
        # Has been approved, Check the deadlines and update
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {self.employee_requesting.name},<br>' \
                     f'Please note that management has approved the budgetary costing for' \
                     f' {self.product_name} DND number {self.dnd_no} ' \
                     f'request.<br>' \
                     f'Please approve the budgetary costing by {self.budgetary_approval_deadline}<br>' \
                     f'Kindly find the Budgetary costing attachment and approve/reject on behalf of the client.<br>'

        if self.budgetary_costing:
            mime_type, _ = mimetypes.guess_type('Budgetary Costing')
            mime_type = mime_type or 'application/octet-stream'

            # Clear previous attachments
            template.write({
                'attachment_ids': [(5, 0, 0)]
            })

            # Create the new attachment
            attachment = self.env['ir.attachment'].create({
                'name': 'Budgetary Costing Document',
                'type': 'binary',
                'datas': self.budgetary_costing,
                'res_model': 'dnd.main',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Update email template with attachment and email details
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.employee_requesting.work_email,
                'subject': f'{self.dnd_no} Budgetary Costing',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            # Send the email
        template.send_mail(self.id, force_send=True)
        # Clear attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)]
        })

    # -------------- Costin To MD _____________
    def costing_approval_request_md(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear Managing Director,<br>' \
                     f'Please find the attached costing for {self.product_name} DND number {self.dnd_no}.<br>' \
                     f'Click the link below to approve or reject the costing<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=dnd.main'

        if self.costing_attachment:
            mime_type, _ = mimetypes.guess_type('Costing Document')
            mime_type = mime_type or 'application/octet-stream'

            # Clear previous attachments
            template.write({
                'attachment_ids': [(5, 0, 0)]
            })

            # Create the new attachment
            attachment = self.env['ir.attachment'].create({
                'name': 'Costing Document',
                'type': 'binary',
                'datas': self.costing_attachment,
                'res_model': 'dnd.main',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Update email template with attachment and email details
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'niraj@neiltd.com',
                'subject': f'Costing Approval Requestt',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            # Send the email
        template.send_mail(self.id, force_send=True)
        # Clear attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)]
        })

    # -------------- Costing Client ---------
    def costing_approval_request_client(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {self.employee_requesting.name},<br>' \
                     f'Please find the attached costing for {self.product_name} DND number {self.dnd_no}.<br>' \
                     f'Click the link below to approve or reject the costing as the client<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=dnd.main'

        if self.costing_attachment:
            mime_type, _ = mimetypes.guess_type('Costing Document')
            mime_type = mime_type or 'application/octet-stream'

            # Clear previous attachments
            template.write({
                'attachment_ids': [(5, 0, 0)]
            })

            # Create the new attachment
            attachment = self.env['ir.attachment'].create({
                'name': 'Costing Document',
                'type': 'binary',
                'datas': self.costing_attachment,
                'res_model': 'dnd.main',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Update email template with attachment and email details
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.employee_requesting.work_email,
                'subject': f'Costing Approval Requestt',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            # Send the email
        template.send_mail(self.id, force_send=True)
        # Clear attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)]
        })

    # -------------- Input Email-------------
    def dnd_input_email(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {dnd_dep.manager_id.name} ,<br>' \
                     f'Kindly add DND Inputs for a request of number: {self.dnd_no}' \
                     f' so that the team can start working on the task.<br> ' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com' \
                     f'<br>Kind regards'
        touch.write({'email_from': 'info@neiltd.com', 'email_to': dnd_dep.manager_id.work_email,
                     'subject': f'DND Input Request',
                     'body_html': email_body})
        # touch.send_mail(self.id, force_send=True)
        # self.message_post(body=email_body, subject=f'DND Input Request')

    # -------------3D Model Approval Email----------------------------------

    # ------3D Task P Assign ---------
    def three_d_task_email(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        three_d_employee = self.env['hr.employee'].search([('job_title', 'ilike', 'DRAUGHTSMAN'),
                                                           ('department_id', '=', dnd_dep.id)])
        for each in three_d_employee:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = (
                f'Dear {each.name},<br><br>'
                f'Please be informed that a DND Request for {self.product_name} '
                f'(Request Number: {self.dnd_no}) is pending assignment.<br>'
                f'You can view more details by clicking the link below:<br>'
                f'<a href="https://odoo.neiltd.com">View Details</a><br><br>'
                f'Kind regards,<br>'
                f'{self.raised_by.name}'
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': each.work_email,
                            'subject': f'3D Task Available',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    # -------------Assign DND ------------------
    def assign_dnd_email(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {self.assigned_to.name} ,<br>' \
                     f'Kindly note that a DND Request of number: {self.dnd_no}' \
                     f' has been assigned to you by HOD.<br> ' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.assigned_to.work_email,
                        'subject': f'DND Assigned To You',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    # -------Three D Approval Request _____-
    def three_d_approved_email(self):
        print('Sending approval email')
        dnd_dep_main = self.env['hr.department'].search([('name', '=', 'D&D')])
        dnd_dep = self.env['hr.employee'].search([('job_title', 'ilike', 'DRAUGHTSMAN'),
                                                  ('department_id', '=', dnd_dep_main.id)])
        for each in dnd_dep:
            if each.name != self.assigned_to.name:
                template = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = (
                    f'Dear {each.name},<br><br>'
                    f'Please be informed that {self.assigned_to.name} has submitted a DND Request '
                    f'(Request Number: {self.dnd_no}) for your approval.<br>'
                    f'3D deadline is set to be {self.three_d_deadline + timedelta(hours=3)}.<br>'
                    f'You can view more details and take action by clicking the link below:<br>'
                    f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
                    f'Kind regards,<br>'
                    f'{self.raised_by.name}'
                )
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': each.work_email,
                    'email_cc': 'alpesh@neiltd.com',
                    'subject': '3D Model Approval Request',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)

    # -----------------------------------------3 D Verificstion -----------------------------------------------
    def three_d_verification_email(self):
        dnd_dep = self.env['hr.employee'].search([('job_title', 'ilike', 'MECHANICAL')])
        for each in dnd_dep:
            if each.name != self.assigned_to.name:
                template = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = (
                    f'Dear {each.name},<br><br>'
                    f'Please be informed that {self.assigned_to.name} has submitted a '
                    f'(Request Number: {self.dnd_no}) for your verification.<br>'
                    f'Clicking the link below to perform the verification:<br>'
                    f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
                    f'Kind regards,<br>'
                    f'{self.raised_by.name}'
                )
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': each.work_email,
                    'subject': '3D Model Verification Request',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)

    # -------- Three D Rejection ---------------

    def three_d_rejected_email(self):
        send_email = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {self.assigned_to.name},<br><br>'
            f'We regret to inform you that the 3D Model for DND Request '
            f'(Request Number: {self.dnd_no}) has been rejected.<br><br>'
            f'<b>Reason for rejection: {self.three}</b><br>'
            f'3D deadline remain to be {self.three_d_deadline + timedelta(hours=3)}.<br>'
            f'You can view more details and next steps by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
            f'Kind regards,<br>'
            f'{self.raised_by.name}'
        )
        send_email.write({'email_from': 'info@neiltd.com',
                          'email_to': self.assigned_to.work_email,
                          'subject': f'3D Model Rejected',
                          'body_html': email_body})
        send_email.send_mail(self.id, force_send=True)

    # -------------3D Image Approval Request-------------

    def three_d_image_approval_email(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {self.employee_requesting.name},<br><br>'
            f'Please be informed that the 3D Image for {self.product_name} DND Request (Request Number: {self.dnd_no})'
            f' has been submitted for your approval.<br>'
            f'You can review the image and either approve or reject it by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com">Review 3D Image</a><br>'
        )
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_requesting.work_email,
                        'subject': f'3D Image Approval Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'3D Model Approved')

    # --------Three D Image rejection _______
    def three_d_image_rejection_email(self):
        dnd_dep = self.env['hr.employee'].search([('job_title', 'ilike', 'MECHANICAL')])
        for each in dnd_dep:
            touch = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear {each.name} ,<br>' \
                         f'Kindly note that 3D Image for {self.product_name} DND Request of number: {self.dnd_no}' \
                         f' has been rejected the client.<br> ' \
                         f'Reason given:- {self.image_approval}' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com'
            touch.write({'email_from': 'info@neiltd.com',
                         'email_to': each.work_email,
                         'subject': f'3D Image Rejected',
                         'body_html': email_body})
            touch.send_mail(self.id, force_send=True)

    # ------------ CAM & CAD ----------------------------------------------------------

    # -----------CAD / CAM Task available

    def available_cad_task(self):
        cad = self.env['hr.employee'].search([('job_title', 'ilike', 'PROGRAMMER')])
        for each in cad:
            touch = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = (
                f'Dear D&D CAM Team,<br><br>'
                f'Please be informed that the DND Request for {self.product_name} number {self.dnd_no} '
                f'is currently pending assignment to the CAM team.<br>'
                f'Please complete the program by {self.cam_deadline + timedelta(hours=3)}<br>'
                f'You can find more details by clicking the link below:<br>'
                f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
            )
            touch.write({'email_from': 'info@neiltd.com',
                         'email_to': each.work_email,
                         'subject': f'Pending Assign CAM Task',
                         'body_html': email_body})
            touch.send_mail(self.id, force_send=True)
        employee = self.env['hr.employee'].search([('job_title', 'ilike', 'DRAUGHTSMAN')])
        for drawing_dnd in employee:
            dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
            if drawing_dnd != dnd_dep.manager_id:
                touch = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = (
                    f'Dear {drawing_dnd.name},<br><br>'
                    f'Please be informed that the DND Request for {self.product_name} number {self.dnd_no} '
                    f'is currently pending drawing.<br>'
                    f'Please complete the drawing by by {self.cam_deadline + timedelta(hours=3)}<br>'
                    f'You can find more details by clicking the link below:<br>'
                    f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
                )
                touch.write({'email_from': 'info@neiltd.com',
                             'email_to': drawing_dnd.work_email,
                             'subject': f'Drawing Request',
                             'body_html': email_body})
                touch.send_mail(self.id, force_send=True)

    # --------------------------------Program Checklist Request ---------------------------------------
    def program_checklist_request(self):
        employee = self.env['hr.employee'].search([('job_title', 'ilike', 'PROGRAMMER')])
        for each in employee:
            if each != self.cad_assigned_to:
                touch = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = (
                    f'Dear {each.name},<br><br>'
                    f'Please be informed that the CAM program for {self.product_name} DND Request (Request Number: {self.dnd_no}) '
                    f'has been submitted for program checklist.<br>'
                    f'Please submit the checklist latest  by {datetime.now() + timedelta(hours=4)}<br>'
                    f'Kindly review and approve the request by clicking the link below:<br>'
                    f'<a href="https://odoo.neiltd.com">View and Approve DND Request</a><br>'
                )
                touch.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                             'subject': f'CAM Approval Request',
                             'body_html': email_body})
                touch.send_mail(self.id, force_send=True)

    # ------------CAD Approval Request -------------
    def cad_cam_approval_email(self):
        dnd_dep = self.env['hr.employee'].search([('job_title', 'ilike', 'D&DESIGN & DEVELOPMENT')])
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {dnd_dep.name},<br><br>'
            f'Please be informed that the CAM program and Drawing for {self.product_name} DND Request (Request Number: {self.dnd_no}) '
            f'has been submitted for your approval.<br>'
            f'Please approve by {self.cam_deadline + timedelta(hours=3)}<br>'
            f'Kindly review and approve the request by clicking the link below:<br>'
            f'<a href="https://odoo.neiltd.com">View and Approve DND Request</a><br>'
        )
        touch.write({'email_from': 'info@neiltd.com', 'email_to': dnd_dep.work_email,
                     'subject': f'CAM Approval Request',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)

    def cad_cam_rejection_email(self):
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {self.cad_assigned_to.name},<br><br>'
            f'We regret to inform you that the CAD for {self.product_name} DND Request (Request Number: {self.dnd_no})'
            f' has been rejected by the HOD.<br>'
            f'CAM deadline is {self.cam_deadline + timedelta(hours=3)}<br>'
            f'<strong>Reason for Rejection:</strong> {self.cam_approval}<br><br>'
            f'For more details, please click the link below:<br>'
            f'<a href="https://odoo.neiltd.com">View DND Request</a><br><br>'
        )
        touch.write({'email_from': 'info@neiltd.com',
                     'email_to': self.cad_assigned_to.work_email,
                     'subject': f'CAM Rejected',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)

    # ---------------------CAD CAM Mass--------------------------------------
    # ----------------Available task---------
    def available_cad_cam_mass_task(self):
        cad = self.env['hr.employee'].search([('job_title', '=', 'PROGRAMMER (CAM)')])
        for each in cad:
            touch = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear D&D CAM Team,<br>' \
                         f'Kindly note that {self.product_name} DND Request of number: {self.dnd_no}' \
                         f' is pending Mass CAD&CAM program assign.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com' \
                         f'<br>Kind regards'
            touch.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                         'subject': f'Pending Assign CAM Mass Production Task',
                         'body_html': email_body})
            touch.send_mail(self.id, force_send=True)

    # ----------------Approval Request----------------
    def cad_cam_mass_approval_request(self):
        cad = self.env['hr.employee'].search(
            ['|', ('job_title', '=', 'QC & QHSE COORDINATOR'), ('job_title', '=', 'PRODUCTION MANAGER')])
        for each in cad:
            touch = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear ' \
                         f'{each.name},<br>' \
                         f'Kindly note that DND Request of number: {self.dnd_no}' \
                         f' is pending your  Approval.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com' \
                         f'<br>Kind regards'
            touch.write({'email_from': 'info@neiltd.com',
                         'email_to': each.work_email,
                         'subject': f'CAM Mass Production Approval Request ',
                         'body_html': email_body})
            touch.send_mail(self.id, force_send=True)

    # -----------CAD CAM Mass Reject ----------------
    def cad_cam_mass_rejection_email(self):
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {self.cad_mass_to.name} ,<br>' \
                     f'Kindly note that CAD for Mass production for DND Request of number: {self.dnd_no}' \
                     f' has been rejected.<br> ' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id' \
                     f'<br>Kind regards'
        touch.write({'email_from': 'info@neiltd.com', 'email_to': self.cad_mass_to.work_email,
                     'subject': f'CAD/CAM Mass Production Rejected',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)

    # Product Creation request
    def product_creation_request(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear ERP Admin,<br>' \
                     f'Kindly create {self.product_name} product ' \
                     f'for a DND Request of number: {self.dnd_no}' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'accounts02@neiltd.com, itadmin@neiltd.com',
                        'subject': f'Product Creation Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

        # BOM Creation request

    def bom_creation_request(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Hello ,<br>' \
                     f'Kindly create BOM of {self.product_name} for a DND Request of number: {self.dnd_no}' \
                     f' <br>' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id' \
                     f'<br>Kind regards' \
                     f'<br> {self.raised_by.name}'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'cnc@neiltd.com, itadmin@neiltd.com',
                        'subject': f'BOM Creation Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def email_to_production(self):
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear Production Team,<br>' \
                     f'Please note that the prototype for DND Request number: <strong>{self.dnd_no}</strong> ' \
                     f'has failed due to some parameters not being met during the prototype inspection process.<br>' \
                     f'For more details, please click the link below:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.dnd_no}">View DND Request Details</a><br>'
        touch.write({'email_from': 'info@neiltd.com', 'email_to': 'cnc@neiltd.com',
                     'subject': f'Prototype Inspection Failed',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)
        self.send_to_dnd_team()

    def send_to_dnd_team(self):
        dnd_team = self.env['hr.employee'].search([('department_id.name', '=', 'D&D')])
        for each in dnd_team:
            touch = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear DND Team,<br>' \
                         f'Please be informed that the prototype for DND Request number: <strong>{self.dnd_no}</strong> ' \
                         f'has failed due to some parameters not being met during the prototype inspection process.<br>' \
                         f'You can click the link below for more details:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.dnd_no}">View DND Request Details</a><br>'
            touch.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                         'subject': f'Prototype Inspection Failed',
                         'body_html': email_body})
            touch.send_mail(self.id, force_send=True)

    # 3D Redo email -------
    def three_d_redo_email(self):
        dnd_dep = self.env['hr.employee'].search([('department_id.name', '=', 'D&D')])
        for each in dnd_dep:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear {each.name} ,<br>' \
                         f'Kindly note that a DND Request of number: {self.dnd_no})' \
                         f' has failed in prototype inspection as a result of 3D model issue ' \
                         f'the project will need adjustments.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id' \
                         f'<br>Kind regards' \
                         f'<br> {self.raised_by.name}'
            template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                            'subject': f'3D Redo Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    # CAM Redo email -------

    def cam_redo_email(self):
        dnd_dep = self.env['hr.employee'].search([('job_title', '=', 'PROGRAMMER (CAM)')])
        for each in dnd_dep:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear {each.name} ,<br>' \
                         f'Kindly note that a DND Request of number: {self.dnd_no})' \
                         f' has failed in prototype inspection as a result of CAM program issue ' \
                         f'the project will need some adjustments.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id' \
                         f'<br>Kind regards' \
                         f'<br> {self.raised_by.name}'
            template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                            'subject': f'CAM Redo Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def cron_function(self):
        three = self.search([('state', '=', 'assign_task'), ('request_time', '>=', datetime.now() - timedelta(days=3))])
        for item in three:
            dnd_dep = self.env['hr.employee'].search([('job_title', '=', 'MECHANICAL DRAUGHTSMAN')])
            for each in dnd_dep:
                template = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = f'Dear {each.name} ,<br>' \
                             f'Kindly note that a DND Request of number: {item.dnd_no})' \
                             f' raised by {item.raised_by.name} is still 3D pending assign, ' \
                             f'please make arrangements to work on the task.<br> ' \
                             f'Click the link below for more details<br>' \
                             f'https://odoo.neiltd.com/web#id' \
                             f'<br>Kind regards' \
                             f'<br> {item.raised_by.name}'
                template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                                'subject': f'3D Task Delay Reminder',
                                'body_html': email_body})
                template.send_mail(item.id, force_send=True)
        cam = self.search([('state', '=', 'cad_p_assign'), ('request_time', '>=', datetime.now() - timedelta(days=3))])
        for d in cam:
            dnd_dep = self.env['hr.employee'].search([('job_title', '=', 'PROGRAMMER (CAM)')])
            for each in dnd_dep:
                template = self.env.ref('nei-dnd.mail_template_main_dnd')
                email_body = f'Dear {each.name} ,<br>' \
                             f'Kindly note that a DND Request of number: {d.dnd_no})' \
                             f' raised by {d.raised_by.name} is still CAm pending assign, ' \
                             f'please make arrangements to work on the task.<br> ' \
                             f'Click the link below for more details<br>' \
                             f'https://odoo.neiltd.com/web#id' \
                             f'<br>Kind regards' \
                             f'<br> {d.raised_by.name}'
                template.write({'email_from': 'info@neiltd.com', 'email_to': each.work_email,
                                'subject': f'CAM Task Delay Reminder',
                                'body_html': email_body})
                template.send_mail(d.id, force_send=True)

    def escalation_email(self):
        three = self.search([('state', '=', 'assign_task'), ('request_time', '>=', datetime.now() - timedelta(days=7))])
        for item in three:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear Alpesh ,<br>' \
                         f'Kindly note that a DND Request of number: {item.dnd_no})' \
                         f' raised by {item.raised_by.name} is still 3D pending assign, ' \
                         f' the task has been in this state for more than a week now.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id' \
                         f'<br>Kind regards' \
                         f'<br> {item.raised_by.name}'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'alpesh@neiltd.com',
                            'subject': f'3D Task Delay Notification',
                            'body_html': email_body})
            template.send_mail(item.id, force_send=True)
        cam = self.search([('state', '=', 'cad_p_assign'), ('request_time', '>=', datetime.now() - timedelta(days=7))])
        for d in cam:
            template = self.env.ref('nei-dnd.mail_template_main_dnd')
            email_body = f'Dear Alpesh ,<br>' \
                         f'Kindly note that a DND Request of number: {d.dnd_no})' \
                         f' raised by {d.raised_by.name} is still CAM Pending Assign, ' \
                         f' The task has been in this state for more than a week now.<br> ' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id' \
                         f'<br>Kind regards' \
                         f'<br> {d.raised_by.name}'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'alpesh@neiltd.com',
                            'subject': f'CAM Task Delay Notification',
                            'body_html': email_body})
            template.send_mail(d.id, force_send=True)

    # Verification request
    def qc_verification_request(self):
        qc = self.env['hr.employee'].search([('job_title', '=', 'QC & QHSE COORDINATOR')], limit=1)
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear {qc.name} ,<br>' \
                     f'Kindly perform  verification fro DND request number: {self.dnd_no}<br>' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id=' \
                     f'<br>Kind regards' \
                     f'<br> {self.raised_by.name}'
        template.write(
            {'email_from': 'info@neiltd.com',
             'email_to': qc.work_email,
             'subject': f'D&D Verification Request Request',
             'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def top_man_verification_approval(self):
        template = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = f'Dear Alpesh ,<br>' \
                     f'Kindly approve a verification form fro DND number: {self.dnd_no}' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id='
        template.write(
            {'email_from': 'info@neiltd.com', 'email_to': 'alpesh@neiltd.com',
             'subject': f'D&D Verification Approval Request Request',
             'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    # ------------------------------------ Costing Email ------------------------------------------------
    def costing_preparation_request(self):
        dnd_dep = self.env['hr.department'].search([('name', '=', 'D&D')])
        touch = self.env.ref('nei-dnd.mail_template_main_dnd')
        email_body = (
            f'Dear {dnd_dep.manager_id.name},<br><br>'
            f'Please be informed that DND Request (Request Number: {self.dnd_no}) '
            f'has fully been approved and is now pending costing.'
            f'Please prepare costing and upload it for approval.<br><br>'
            f'Clicking the link below for more information:<br>'
            f'<a href="https://odoo.neiltd.com">View DND Request</a><br>'
        )
        touch.write({'email_from': 'info@neiltd.com',
                     'email_to': dnd_dep.manager_id.work_email,
                     'subject': f'Costing Request',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)


class DndStages(models.Model):
    _name = 'dnd.stages'
    _description = '3d Model'

    three_d_attachment = fields.Binary(string='3D Attachment')
    details = fields.Text('Attachment Details')
    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    state = fields.Selection(
        [('new', 'New'), ('submit', 'Submitted'), ('rejected', 'Rejected'), ('approved', 'Approved')],
        default='new', string='Approval State')
    approval_comments = fields.Text('Attachment Comments')
    approved_by = fields.Many2one('hr.employee', string='Approved By')
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework'),
                                      ('client', 'Client Reject')],
                                     string='Reject Reason')

    @api.model
    def default_get(self, fields):
        res = super(DndStages, self).default_get(fields)
        if 'to_3d' in self.env.context:
            main_id = self.env.context['to_3d']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
        return res

        # ---Upload Drawing-------

    def upload_drawing(self):
        return {
            'name': 'Upload Drawing',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'drawing.pdf',
            'domain': [('parent_dnd', '=', self.dnd_no), ('state', '=', 'new')],
            'target': 'new',
            'context': {
                'drawing_id': self.id,
            },
        }

    def submit_for_approval(self):
        item_id = self.env.context.get('to_3d')
        item = self.env['dnd.main'].browse(item_id)
        if item:
            item.state = 'three_d_checklist'
            item.threed_attachment = self.three_d_attachment
            item.adjust_time_on_three_d_submission()
            item.three_d_verification_email()
            item.three_d_end = datetime.now()
            self.state = 'submit'
            # ------ Adding rejections to activity log -------
            for activity in item:
                logs = {
                    'dnd_number': activity.dnd_no,
                    'start_time': activity.three_d_start,
                    'submit_time': activity.three_d_end,
                    'rejection_reason': self.approval_comments,
                    'state': '3d_approval',
                    'assigned_to': activity.assigned_to.name,
                }
                self.env['activity.log'].create(logs)
                deadline_log = {
                    'dnd_number': activity.dnd_no,
                    'deadline': activity.three_d_deadline,
                    'submit_time': datetime.now(),
                    'rejection_reason': self.approval_comments,
                    'state': 'started',
                    'assigned_to': activity.assigned_to.name,
                }
                deadline_logged = self.env['activity.log'].create(deadline_log)
                deadline_logged.calculate_delay_time()
            item.compute_threed_time_spent()
            home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': home.id,
            }
        else:
            raise ValidationError('Seem like you refreshed the page. Kindly try logging in again')

    def approve_three_d(self):
        item_id = self.env.context.get('to_3d')
        item = self.env['dnd.main'].browse(item_id)
        login_user = self.env.context.get('user_name')

        if item.assigned_to.name != login_user or self.env.user.login == 'info@neiltd.com':
            return {
                'name': '3D Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.approve_3d_model').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not permitted to approve your own work')

    def approval_effect(self):
        item_id = self.env.context.get('to_3d')
        item = self.env['dnd.main'].browse(item_id)
        if item:
            item.approved_by = self.approved_by
            item.three = self.approval_comments
            item.state = '3d_image1'
            item.adjust_time_on_three_d_approval()
            item.approval_date_d = datetime.now()
            self.state = 'approved'
            # 3d_model
            for activity in item:
                deadline_log = {
                    'dnd_number': activity.dnd_no,
                    'deadline': activity.tree_d_approval_deadline,
                    'submit_time': datetime.now(),
                    'state': '3d_model',
                }
                deadline_logged = self.env['activity.log'].create(deadline_log)
                deadline_logged.calculate_delay_time()
        else:
            raise ValidationError('Seem like you refreshed the page. Kindly try logging in again')

    def reject_email(self):
        item_id = self.env.context.get('to_3d')
        item = self.env['dnd.main'].browse(item_id)
        if item:
            item.three = self.approval_comments
            item.state = 'p_start'
            item.three_d_rejected = True
            item.rework_count = item.rework_count + 1
            delay_time = (datetime.now() - item.tree_d_approval_deadline).total_seconds() / 3600.0
            if delay_time > 0:
                item.three_d_deadline = item.three_d_deadline + timedelta(hours=delay_time)
            self.state = 'rejected'
            for activity in item:
                deadline_log = {
                    'dnd_number': activity.dnd_no,
                    'deadline': activity.tree_d_approval_deadline,
                    'submit_time': datetime.now(),
                    'state': '3d_model',
                }
                deadline_logged = self.env['activity.log'].create(deadline_log)
                deadline_logged.calculate_delay_time()
            item.three_d_rejected_email()
        else:
            raise ValidationError('Seem like you refreshed the page. Kindly try logging in again')


class ThreeDImage(models.Model):
    _name = 'three.image'
    _description = '3D Image'
    image = fields.Binary(string='3D Image', attachment=True, store=True)
    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    image_description = fields.Text('Image Description')
    state = fields.Selection([('new', 'New'), ('submitted', 'Submitted'), ('approved', 'Approved')],
                             default='new', string='Approval State')
    approval_comments = fields.Text('Approval Comments')
    approval_attachment = fields.Binary('Approval Attachment')
    approved_by = fields.Many2one('hr.employee', string='Approved By')
    reject_reason = fields.Selection([('improvement', 'Design Improvement'), ('rework', 'Rework'),
                                      ('client', 'Delay')],
                                     string='Reject Reason')

    @api.model
    def default_get(self, fields):
        juan = super(ThreeDImage, self).default_get(fields)
        if 'image_id' in self.env.context:
            main_id = self.env.context['image_id']
            main_record = self.env['dnd.main'].browse(main_id)
            juan['parent_dnd'] = main_record.dnd_no
            juan['image'] = main_record.image
        return juan

    def submit_image(self):
        self.state = 'submitted'
        item_id = self.env.context.get('image_id')
        item = self.env['dnd.main'].browse(item_id)
        item.state = '3d_image'
        item.image = self.image

        item.three_d_image_approval_email()
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def approve_image(self):
        if self.approval_attachment:
            return {
                'name': 'Image Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.approve_image_point').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        else:
            raise ValidationError('You have to attach a file before approving')

    def image_approval_effect(self):
        item_id = self.env.context.get('image_id')
        item = self.env['dnd.main'].browse(item_id)
        if item:
            item.image_approval = self.approval_comments
            item.client_img_approval = datetime.now()
            item.state = 'cad_p_assign'
            item.assign_cad = 'not'
            item.approval_attachment = self.approval_attachment
            item.image_approval_effect_on_deadlines()
            item.available_cad_task()
            self.state = 'approved'
        else:
            raise ValidationError('Seem like you refreshed the page. Kindly try logging in again')

    def reject_image_email(self):
        return {
            'name': 'Rejection Reason',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'rejection.reason',
            'target': 'new',
            'view_id': self.env.ref('nei-dnd.image_reject_reason').id,
            'context': {
                'reject_id': self.id,
            },
        }

    def rejection_effect(self):
        item_id = self.env.context.get('image_id')
        item = self.env['dnd.main'].browse(item_id)
        threed = self.env['dnd.stages'].search([('parent_dnd', '=', self.parent_dnd)])
        if item:
            item.image_approval = self.approval_comments
            item.reject_reason = self.reject_reason
            item.approval_attachment = self.approval_attachment
            item.three_d_image_rejection_email()
            item.update_deadlines_on_image_approval()
            if self.reject_reason == 'rework':
                item.rework_count = item.rework_count + 1
                item.state = 'p_start'
            elif self.reject_reason == 'improvement':
                item.rework_count = item.rework_count + 1
                inputs = self.env['dnd.inputs'].search([('parent_dnd', '=', item.dnd_no)])
                inputs.state = 'new'
                item.state = 'inputs'
            elif self.reject_reason == 'client':
                item.rework_count = item.rework_count + 1
                item.state = 'rejected'
            for dnd in threed:
                dnd.state = None
        else:
            raise ValidationError('Seem like you refreshed the page. Kindly try logging in again')


class DndParameters(models.Model):
    _name = 'dnd.parameters'
    _description = 'D&D Product & BOM Admins'

    employee = fields.Many2one('hr.employee', string='Employee Name', required=True)
    create_item = fields.Selection([('bom', 'BOM'), ('product', 'Product')], required=True, string='Allowed To Create?')


class CadAndCam(models.Model):
    _name = 'cad.cam'
    _description = 'CAD & CAM'

    cad_attachment = fields.Binary(string='Drawing Attachment')
    cam_attachment = fields.Binary(string='CAM Attachment')
    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    comments = fields.Text('Remarks')
    state = fields.Selection(
        [('new', 'New'), ('submit', 'Submitted'), ('approved', 'Approved')],
        default='new', string='Approval State')
    approval_comments = fields.Text('Approval Comments')
    drawing = fields.Binary(string='Drawing Attachment', readonly=True)
    approved_by = fields.Many2one('hr.employee', string='Approved By')
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework'),
                                      ('client', 'Client Reject')],
                                     string='Reject Reason')

    @api.model
    def default_get(self, fields):
        res = super(CadAndCam, self).default_get(fields)
        if 'cam_id' in self.env.context:
            main_id = self.env.context['cam_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
        return res

    def submit_for_approval(self):
        self.state = 'submit'
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        item.state = 'p_checklist'
        # item.drawing_attachment = self.cad_attachment
        item.prototype_cam = self.cam_attachment
        item.cad_finish = datetime.now()
        item.cam_submission_effect_on_deadlines()
        item.program_checklist_request()
        for activity in item:
            # logs = {
            #     'dnd_number': activity.dnd_no,
            #     'start_time': activity.cad_start,
            #     'submit_time': activity.cad_finish,
            #     # 'rejection_reason': item.image_approval,
            #     'state': 'cad_approval',
            #     'assigned_to': activity.cad_assigned_to.name,
            # }
            # self.env['activity.log'].create(logs)
            deadline_log = {
                'dnd_number': activity.dnd_no,
                'deadline': activity.cam_deadline,
                'submit_time': datetime.now(),
                'state': 'cam',
                'assigned_to': activity.cad_assigned_to.name,
            }
            deadline_logged = self.env['activity.log'].create(deadline_log)
            deadline_logged.calculate_delay_time()
        item.compute_cad_time_spent()
        for times in self:
            doc_vals = {
                'dnd_num': item.dnd_no,
                'cad_assigned_to': item.cad_assigned_to.name,
                'time_spent': item.cad_time,
                'value': item.market_value,
            }
            self.env['prototype.cad'].create(doc_vals)
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }
        # send email maybe

    def verify_cam_cad(self):
        login_user = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', login_user)])
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        # item.product_creation_request()
        if item.cad_assigned_to.name != login_user:
            return {
                'name': 'Verify CAD & CAM',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.verify_cad_cam').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        else:
            raise ValidationError('You can not approve your own work')

    def cam_card_approval_effect(self):
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        item.cam_approval = self.approval_comments
        item.state = 'p_creation'
        item.product = 'p_creation'
        item.adjust_deadline_cam_approval()
        item.product_creation_request()
        item.cad_approval = datetime.now()
        self.state = 'approved'
        for activity in item:
            deadline_log = {
                'dnd_number': activity.dnd_no,
                'deadline': activity.cam_drawing_approval,
                'submit_time': datetime.now(),
                'state': 'cad_approval_2',
            }
            deadline_logged = self.env['activity.log'].create(deadline_log)
            deadline_logged.calculate_delay_time()

    def reject_cam_cad_effect(self):
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        item.cam_approval = self.approval_comments
        item.state = 'cad_assigned'
        item.assign_cad = 'not'
        checklist = self.env['cam.checklist'].search([('parent_dnd', '=', item.dnd_no)])
        checklist.state = 'new'
        for activity in item:
            deadline_log = {
                'dnd_number': activity.dnd_no,
                'deadline': activity.cam_drawing_approval,
                'submit_time': datetime.now(),
                'state': 'cad_approval_2',
            }
            deadline_logged = self.env['activity.log'].create(deadline_log)
            deadline_logged.calculate_delay_time()
        self.state = None
        item.cad_cam_rejection_email()
        item.rework_count_cad = item.rework_count_cad + 1
        # Adding delay time to the
        delay_time = (datetime.now() - item.cam_drawing_approval).total_seconds() / 3600.0
        if delay_time > 0:
            item.cam_deadline = item.cam_deadline + timedelta(hours=delay_time)


class MassProductionCad(models.Model):
    _name = 'cad_cam.mass'
    _description = 'CAD & CAM Mass Production'

    cad_attachment = fields.Binary(string='CAD Attachment')
    cam_attachment = fields.Binary(string='CAM Attachment')
    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    comments = fields.Text('Remarks')
    qc_comments = fields.Text('QC Comments')
    prod_comments = fields.Text('Production man_comments')
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework'),
                                      ('client', 'Client Reject')],
                                     string='Reject Reason')

    state = fields.Selection(
        [('new', 'New'), ('submit', 'Submitted'), ('approved', 'Approved')],
        default='new', string='Approval State')
    approval_comments = fields.Text('Approval Comments')

    @api.model
    def default_get(self, fields):
        res = super(MassProductionCad, self).default_get(fields)
        if 'cam_id' in self.env.context:
            main_id = self.env.context['cam_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
        return res

    def submit_for_approval(self):
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        self.state = 'submit'
        item.state = 'cad_m_approval'
        item.prototype_cad_mass = self.cad_attachment
        item.prototype_cam_mass = self.cam_attachment
        item.cad_mass_finish = datetime.now()
        item.cad_cam_mass_approval_request()
        for activity in item:
            logs = {
                'dnd_number': activity.dnd_no,
                'start_time': activity.cad_mass_start,
                'submit_time': activity.cad_mass_finish,
                'rejection_reason': self.qc_comments,
                'state': 'cad_m_approval',
                'assigned_to': activity.cad_mass_to.name,
            }
            self.env['activity.log'].create(logs)
        item.compute_cad_mass_time_spent()
        for times in self:
            doc_vals = {
                'dnd_num': item.dnd_no,
                'cad_mass_to': item.cad_mass_to.name,
                'time_spent': item.cad_mass_time,
                'value': item.market_value,
            }
            self.env['cad_mass.time'].create(doc_vals)
        home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def approval_effects_mass(self):
        print('Calling')
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        login_user = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', login_user)])
        if employee.job_title == 'QC & QHSE COORDINATOR' and item.cad_prod:
            self.state = 'approved'
            item.cad_mass_approval = datetime.now()
            item.state = 'submitted'
            item.cad_qc = self.qc_comments
            item.compute_time_spent()
            item.costing_preparation_request()
            for times in self:
                doc_vals = {
                    'dnd_num': item.dnd_no,
                    'product': item.product_name,
                    'time_spent': item.time_spent,
                    'value': item.market_value,
                }
                self.env['full.dnd'].create(doc_vals)
        elif employee.job_title == 'QC & QHSE COORDINATOR' and not item.cad_prod:
            item.cad_qc = self.qc_comments
        elif employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' and item.cad_qc:
            print('Qc has approved')
            self.state = 'approved'
            item.cad_mass_approval = datetime.now()
            item.state = 'submitted'
            item.cad_prod = self.prod_comments
            item.compute_time_spent()
            for times in self:
                doc_vals = {
                    'dnd_num': item.dnd_no,
                    'product': item.product_name,
                    'time_spent': item.time_spent,
                    'value': item.market_value,
                }
                self.env['full.dnd'].create(doc_vals)
        elif employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' and not item.cad_qc:
            item.cad_prod = self.prod_comments
            print('Qc has not approved')
        else:
            raise ValidationError('Looks like you have refreshed the page, Kindly re-login')

    def reject_final_reaction(self):
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        login_user = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', login_user)])
        item.cad_cam_mass_rejection_email()
        self.state = None
        if employee.job_title == 'QC & QHSE COORDINATOR' and item.cad_prod:
            item.state = 'cad_mass_start'
            item.assign_cad = 'not'
            item.cad_qc = self.approval_comments

        elif employee.job_title == 'QC & QHSE COORDINATOR' and not item.cad_prod:
            item.state = 'cad_mass_start'
            item.cad_qc = self.approval_comments
            item.assign_cad = 'not'
        elif employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' and item.cad_qc:
            item.state = 'cad_mass_start'
            item.assign_cad = 'assigned'
            item.assign_cad = 'not'
            item.cad_prod = self.approval_comments
        elif employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' and not item.cad_qc:
            item.state = 'cad_mass_start'
            item.assign_cad = 'not'
            item.cad_prod = self.approval_comments
        else:
            raise ValidationError('Looks like you have refreshed the page, Kindly re-login')

    def verify_cam_cad(self):
        item_id = self.env.context.get('cam_id')
        item = self.env['dnd.main'].browse(item_id)
        login_user = self.env.context.get('user_name')
        employee = self.env['hr.employee'].search([('name', '=', login_user)])
        if employee.job_title == 'QC & QHSE COORDINATOR' or employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR' \
                or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Approve CAD & CAM Mass Production',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.verify_cad_cam_mass').id,
                'context': {
                    'approval_id': self.id,
                },
            }
        else:
            raise ValidationError('Looks like you have refreshed the page, please re-login')
