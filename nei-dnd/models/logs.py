from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class ActivityLog(models.Model):
    _name = 'activity.log'
    _description = 'Activity Logs'
    _order = "id desc"

    dnd_number = fields.Char('DND Number', readonly=True)
    rejection_reason = fields.Text('Rejection Reason', readonly=True)
    start_time = fields.Datetime('Start Time', readonly=True)
    submit_time = fields.Datetime('Submit Time', readonly=True)
    deadline = fields.Datetime(string='Set Deadline', readonly=True)
    time_spent = fields.Float('Total Time Spent (hrs)', readonly=True, compute='compute_time_spent')
    new_delay_time = fields.Float('Total Time Spent (hrs)', readonly=True)
    assigned_to = fields.Char('Task Assigned To')
    state = fields.Selection([('new', 'Draft'),
                              ('submitted', 'Inputs'),
                              ('costing_approval', 'Budgetary Approval'),
                              ('costing_approval2', 'Costing Client Approval'),
                              ('assign_task', 'Pending 3D Assign'),
                              ('assign', '3D Assigned'),
                              ('started', '3D In Progress'),
                              ('3d_image1', 'Upload 3D Image'),
                              ('3d_approval', '3D Pending Approval'),
                              ('3d_app', '3D Immage Approval'),
                              ('3d_model', '3D Approval'),
                              ('3d_image', '3D Image Approval'),
                              ('cad_p_assign', 'CAD/CAM Pending Assign'),
                              ('cam', 'CAM In Progress'),
                              ('cad_approval', 'CAD/CAM Pending Approval'),
                              ('cad_approval_2', 'CAM & Drawing Approval'),
                              ('p_creation', 'Pending inspection Form'),
                              ('p_inspection', 'Prototype Inspection'),
                              ('cad_mass', 'CAD/CAM Mass Program'),
                              ('cad_m_approval', 'CAD/CAM Mass Approval'),
                              ('closed', 'Completed'),
                              ('rejected', 'Rejected'),
                              ],
                             default='new',
                             string="DND Stages", readonly=True)

    def compute_time_spent(self):
        for record in self:
            if record.start_time and record.submit_time:
                time_difference = (record.submit_time - record.start_time).total_seconds() / 3600.0
                record.time_spent = time_difference
            else:
                record.time_spent = 0.0

    def calculate_delay_time(self):
        for record in self:
            if record.deadline and record.submit_time:
                print('went to if')
                time_difference = (record.submit_time - record.deadline).total_seconds() / 3600.0
                print(time_difference)
                record.new_delay_time = time_difference
            else:
                record.new_delay_time = 0.0


class DndInputs(models.Model):
    _name = 'dnd.inputs'
    _description = 'DND Inputs'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    input_ids = fields.One2many('inputs.addons', 'addons_id', string='Inputs', tracking=True)
    require_comp_budget = fields.Boolean('Require Estimated Costing?', readonly=True)
    estimated_costing = fields.Binary(string='Budgetary Costing')
    dnd_priority = fields.Selection([('low', 'Low Priority'), ('medium', 'Medium Priority'),
                                     ('high', 'High Priority')], string='DND Priority', required=True, tracking=True)
    state = fields.Selection(
        [('new', 'New'), ('submit', 'Submitted')],
        default='new', string='Approval Status', tracking=True)

    @api.model
    def default_get(self, fields):
        res = super(DndInputs, self).default_get(fields)
        if 'input_id' in self.env.context:
            main_id = self.env.context['input_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
            res['require_comp_budget'] = main_record.require_comp_budget
        return res

    def next(self):
        main_record = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)

        if self.require_comp_budget:
            if self.estimated_costing:
                main_record.state = 'estimated_costing'
                main_record.dnd_priority = self.dnd_priority
                main_record.budgetary_costing = self.estimated_costing
                main_record.input_time = datetime.now()
                for activity in main_record:
                    deadline_log = {
                        'dnd_number': activity.dnd_no,
                        'deadline': activity.input_deadline,
                        'submit_time': datetime.now(),
                        'state': 'submitted',
                    }
                    deadline_logged = self.env['activity.log'].create(deadline_log)
                    deadline_logged.calculate_delay_time()
                main_record.deadline_adjustment()
                main_record.action_send_approval_request()
            else:
                raise ValidationError('please attach budgetary costing')
        else:
            main_record.state = 'assign_task'
            main_record.dnd_priority = self.dnd_priority
            main_record.input_time = datetime.now()
            main_record.deadline_adjustment()
            main_record.three_d_task_email()
        self.state = 'submit'


        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': main_record.id,
        }

    def action_confirm_verification(self):
        item = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)
        if item:
            item.state = '3d_approval'
            item.adjust_time_on_three_d_submission()
            item.three_d_approved_email()
            home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': home.id,
            }
        else:
            raise ValidationError('Sorry did you refresh your page??')

    def action_request_for_inputs(self):
        main_record = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)
        if datetime.now() > main_record.input_deadline:
            return {
                'name': 'More Input Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.more_sales_input_request_with_delay').id,
                'context': {
                    'input_ids': main_record.id,
                },
            }
        else:
            return {
                'name': 'More Input Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval',
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.more_sales_input_request').id,
                'context': {
                    'input_ids': main_record.id,
                },
            }

    def action_escalation_request(self):
        main_record = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)
        return {
            'name': 'Escalation Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'approval',
            'target': 'new',
            'view_id': self.env.ref('nei-dnd.escalation_date_request').id,
            'context': {
                'input_ids': main_record.id,
            },
        }


class DndInputsAddons(models.Model):
    _name = 'inputs.addons'
    _description = 'DND Inputs Addons'
    _rec_name = 'parameter_name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    parameter_name = fields.Char('Parameter Name', tracking=True)
    met = fields.Selection([('yes', 'Met'), ('no', 'Not Met')], default='no', string='Is Met', readonly=True, tracking=True)
    addons_id = fields.Many2one('dnd.inputs', string='Parent')
    check = fields.Boolean(string='Check', tracking=True)
    status = fields.Selection(
        related='addons_id.state',
        string='P State',
        store=True,
        readonly=True
    )

    @api.onchange('check')
    def mark_as_met(self):
        for record in self:
            record.met = 'yes'


class TimeTrack(models.Model):
    _name = 'prototype.cad'
    _description = 'CAD Prototype Time Track'
    time_spent = fields.Float('Time spent')
    value = fields.Float('sale Value')
    cad_assigned_to = fields.Char('Assigned To')
    dnd_num = fields.Char('DND Number')


class TimeTrackMass(models.Model):
    _name = 'cad_mass.time'
    _description = 'CAD MassTime Track'
    time_spent = fields.Float('Time spent')
    value = fields.Float('sale Value')
    cad_mass_to = fields.Char('Assigned To')
    dnd_num = fields.Char('DND Number')


class FullDndTime(models.Model):
    _name = 'full.dnd'
    _description = 'CAD Full process Time Track'
    time_spent = fields.Float('Time spent')
    value = fields.Float('sale Value')
    product = fields.Char('Product Name')
    dnd_num = fields.Char('DND Number')


class DrawingModel(models.Model):
    _name = 'drawing.pdf'
    _description = 'Drawing Upload'

    parent_dnd = fields.Char('Parent DND', readonly=True, required=True)
    drawing = fields.Binary('Drawing')
    state = fields.Selection([('new', 'New'), ('done', 'Done')], default='new')

    @api.model
    def default_get(self, fields):
        res = super(DrawingModel, self).default_get(fields)
        if 'drawing_id' in self.env.context:
            main_id = self.env.context['drawing_id']
            main_record = self.env['dnd.main'].browse(main_id)
            res['parent_dnd'] = main_record.dnd_no
        return res

    def submit_drawing(self):
        item_id = self.env.context.get('drawing_id')
        item = self.env['dnd.main'].browse(item_id)
        if item:
            item.drawing_attachment = self.drawing
            self.state = 'done'
            item.drawing_state = 'uploaded'
            if item.cam_done:
                item.state = 'cad_approval'
                item.cad_cam_approval_email()
            home = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)])
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': home.id,
            }


# Employees allowed to Raise DND request
# class AlloweEmployee(models.Model):
#     _name = 'employee.allowed'
#     name = fields.Many2one('hr.employee', string='Employee Name', required=True)

