from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


# ---------------------------------------------------------------
#             Machine Preventive & Corrective Maintenance Manin Model
# ----------------------------------------------------------------

class AssetComponents(models.Model):
    _inherit = 'maintenance.request'
    _description = 'Maintenance Request Updated Model'
    _rec_name = 'maintenance_type'

    assigned_to = fields.Many2many('hr.employee', string='Technicians', readonly=True,
                                   domain="[('department_id.name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')]")
    delay_time = fields.Float(string='Delay Time', readonly=True)
    time_spent = fields.Float(string='Time Taken', readonly=True)
    start_time = fields.Datetime(string='Start Time', readonly=True)
    case_category = fields.Selection([('mechanical', 'Mechanical'), ('electrical', 'Electrical'),
                                      ('instrumentation', 'Instrumentation'), ('civil', 'Civil')],
                                     string='Case Category')
    case_sub = fields.Selection([('utility', 'Utility'), ('hydraulic', 'Hydraulic'), ('pneumatic', 'Pneumatic')],
                                string='Cas Sub Category')
    maintenance_d = fields.Datetime(string='Expected deadline', readonly=True)
    root_cause = fields.Text(string='Root Cause Analysis', readonly=False, tracking=True)
    action_taken = fields.Text(string='Immediate Action Taken', readonly=True, tracking=True)
    technician_rem = fields.Text(string='Technician Remarks', readonly=True, tracking=True)
    corrective_action = fields.Text(string='Corrective Action', readonly=True)
    work_log = fields.Text(string='Work Log', readonly=True)
    hod_comments = fields.Text(string='HOD Remarks', readonly=True, tracking=True)
    spares_used = fields.Many2many('spare.store', 'parent_maintenance', string="Consumables to Use")
    user_comments = fields.Text(string='User Comments', readonly=True, tracking=True)
    #  Preventive Maintenance fields
    asset_check_list = fields.One2many('check.asset', 'preventive_id', string='Asset Check List')
    frequency = fields.Many2one('frequency.model', string='Frequency', readonly=True)
    end_time = fields.Datetime(string='End Time', readonly=True)
    image_before = fields.Binary(string='Image Before', attachment=True, store=True)
    image_after = fields.Binary(string='Image After', attachment=True, store=True)
    delay_reason = fields.Text(string='Delay Reason', readonly=True)
    maintenance_date = fields.Datetime(string='Preventive Date', readonly=False)
    prev_timing = fields.Selection([('timely', 'Timely'), ('delayed', 'Delayed')],
                                   string='Preventive Maintenance Timing', readonly=True)
    cost = fields.Float(string='Maintenance Cost(KSh)', readonly=True)
    transfer_count = fields.Integer('Consumables', compute='maintenance_transfer_count')
    priority2 = fields.Selection([('0', 'Very Low'), ('1', 'Low'), ('2', 'Normal'), ('3', 'High')], string='Priority')
    proposed_deadline = fields.Date(string='Proposed Deadline')
    deadline = fields.Datetime(string='Actual Deadline', readonly=True)
    start = fields.Selection([('waiting', 'Waiting'), ('on', 'On'), ('off', 'off')], string='Start', default='off')
    status = fields.Selection([('new', 'New'), ('p_assign', 'Pending Assign'), ('analysis', 'Root Cause'),
                               ('progress', 'Progress'), ('user', 'User'), ('hod', 'HOD'), ('closed', 'Closed')],
                              string='States Maintenance', default='new')
    requestor = fields.Char(string='Consumable Requested By', tracking=True)
    reference_number = fields.Char(string='Maintenance Reference', readonly=True)

    def function_start_task(self):
        state = self.env['maintenance.stage'].search([('name', '=', 'Task In Progress')])
        self.start_time = datetime.now()
        self.stage_id = state.id
        self.start = 'off'
        self.status = 'progress'

    def name_get(self):
        result = []
        for record in self:
            frequency_name = record.frequency.name
            result.append((record.id, frequency_name))
        return result

    # Transfer Available??
    def maintenance_transfer_count(self):
        for transfer in self:
            po_ids = self.env['stock.picking'].search([('maintenance_id', '=', transfer.id)])
            if po_ids:
                transfer.transfer_count = len(po_ids)
            else:
                transfer.transfer_count = 0

    # ----------Material Transfer----------------------
    def get_materials_for_maintenance(self):
        if self.spares_used:
            picking_source = self.env['stock.location'].search([('name', '=', 'Maintenance Stock')])
            picking = self.env['stock.picking.type'].search([('name', '=', 'Maintenance Stock To Equipment'),
                                                             ('sequence_code', '=', 'MAINT/CON')])
            final = self.env['stock.location'].search([('name', '=', self.equipment_id.name)])
            if picking_source and final:
                stock_picking = self.env['stock.picking'].create({
                    'picking_type_id': picking.id,
                    'location_id': picking_source.id,
                    'location_dest_id': final.id,
                    'origin': 'Maintenance',
                    'maintenance_id': self.id,
                })
                for requisition_pro in self:
                    for line in requisition_pro.spares_used:
                        stock_move = self.env['stock.move'].create({
                            'name': line.product.name,
                            'product_id': line.product.id,
                            'product_uom_qty': line.quantity_used,
                            'picking_id': stock_picking.id,
                            'product_uom': line.product.uom_id.id,
                            'location_id': picking_source.id,
                            'location_dest_id': final.id,
                        })
                stock_picking.action_confirm()
            else:
                raise ValidationError('Please create a location for this equipment.')
        else:
            pass

    # Open Transfer For The Equipment
    def view_transfer(self):
        self.ensure_one()
        return {
            'name': 'Internal Picking',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'stock.picking',
            'domain': [('maintenance_id', '=', self.id)],
        }

    # -----------Delete the default existing state -------

    def delete_the_existing_state(self):
        print('I have passed')
        environment = self.env['maintenance.stage']
        stage1 = environment.search([('name', '=', 'New Request')])
        stage2 = environment.search([('name', '=', 'In Progress')])
        stage3 = environment.search([('name', '=', 'Repaired')])
        stage4 = environment.search([('name', '=', 'Scrap')])
        if stage1:
            stage1.unlink()
        if stage2:
            stage2.unlink()
        if stage3:
            stage3.unlink()
        if stage4:
            stage4.unlink()
        # # Update the menu item (Adding a different action to the main menu)
        # menu = self.env['ir.ui.menu'].search([('name', '=', 'Maintenance'), ('sequence', '=', 110)])
        # action = self.env['ir.actions.act_window'].search([('name', '=', 'Maintenance Request')])
        # if menu:
        #     menu.action = action
        # # Deactivate Security Rules
        multi_company = self.env['ir.rule'].search([('name', '=', 'Maintenance Request Multi-company rule')])
        maintenance_team = self.env['ir.rule'].search([('name', '=', 'Maintenance Team Multi-company rule')])
        category = self.env['ir.rule'].search([('name', '=', 'Maintenance Equipment Category Multi-company rule')])
        equipment = self.env['ir.rule'].search([('name', '=', 'Maintenance Equipment Multi-company rule')])
        admin = self.env['ir.rule'].search([('name', '=', 'Equipments administrator')])
        administrator = self.env['ir.rule'].search([('name', '=', 'Administrator of maintenance requests')])
        user = self.env['ir.rule'].search([('name', '=', 'Users are allowed to access equipments they follow')])
        user2 = self.env['ir.rule'].search(
            [('name', '=', 'Users are allowed to access their own maintenance requests')])
        multi_company.active = False
        maintenance_team.active = False
        category.active = False
        equipment.active = False
        admin.active = False
        administrator.active = False
        user.active = False
        user2.active = False

# ---------------------------------------------------------------------------------------------------------
    # Corrective Maintenance Functions
# ---------------------------------------------------------------------------------------------------------

    # Submitting the maintenance request
    def submit_request(self):
        pending = self.env['maintenance.request'].search([('stage_id.name', '=', 'Pending User Approval'),
                                                          ('employee_id.name', '=', self.employee_id.name)])
        if pending:
            raise ValidationError('You are not allowed to raise a maintenance request when you have'
                                  ' a previous maintenance pending your approval')
        else:
            state = self.env['maintenance.stage'].search([('name', '=', 'Pending Assign')])
            self.reference_number = self.env['ir.sequence'].next_by_code('maintenance.sequence')
            self.stage_id = state.id
            self.status = 'p_assign'
            self.priority = self.priority2
            self.schedule_date = datetime.now()
            recipient = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
            for each in recipient:
                template = self.env.ref('maintenance_inheritance.mail_template_emails')
                email_body = f'To {each.manager_id.name},<br>' \
                             f'Kindly note that {self.employee_id.name} has raised a maintenance ' \
                             f'Request for {self.equipment_id.name} Machine.<br>' \
                             f'The issue stated is {self.name}' \
                             f'<br>Case Category {self.case_category}.<br>' \
                             f'Sub Category {self.case_sub}.<br>' \
                             f'Click the link below for more details<br>' \
                             f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=maintenance.request' \
                             f'<br>Kind regards' \
                             f'<br>'
                template.write({'email_to': each.manager_id.work_email,
                                'subject': f'Machine Corrective Maintenance Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)

    # Assigning Maintenance Request
    def action_assign_request(self):
        return {
            'name': 'Assign Helpdesk',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'maintenance.assign',
            'target': 'new',
            'view_id': self.env.ref('maintenance_inheritance.corrective_maintenance_assign_form').id,
            'context': {
                'maintenance_id_hod': self.id,
            },
        }

    def hod_approve_maintenance(self):
        return {
            'name': 'Approve Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'maintenance.assign',
            'target': 'new',
            'view_id': self.env.ref('maintenance_inheritance.hod_approval_form').id,
            'context': {
                'maintenance_id_hod': self.id,
            },
        }

    def assign_email(self):
        for each in self.assigned_to:
            template = self.env.ref('maintenance_inheritance.mail_template_emails')
            email_body = f'To {each.name},<br>' \
                         f'{self.equipment_id.name} Machine Maintenance has been assigned to you.<br>' \
                         f'The issue stated is {self.name}<br>' \
                         f'Case Category {self.case_category}.<br>' \
                         f'Sub Category {self.case_sub}.<br>' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=maintenance.request' \
                         f'<br>Kind regards' \
                         f'<br>'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': each.work_email,
                            'subject': f'Machine Corrective Maintenance Assigned',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    # Start corrective action task
    def action_start_task(self):
        if self.spares_used:
            if not self.root_cause and self.maintenance_type == 'corrective':
                raise ValidationError('Please Input the root cause analysis')
            else:
                return {
                    'name': 'Request Consumables',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'maintenance.assign',
                    'target': 'new',
                    'view_id': self.env.ref('maintenance_inheritance.requesting_consumables_verification').id,
                    'context': {
                        'maintenance_id': self.id,
                    },
                }
        else:
            raise ValidationError('Please input some Consumables to use')

    def action_start_task_pro(self):
        self.start = 'on'
        for each in self.spares_used:
            each.price_cost = each.quantity_used * each.cost
        self.cost = sum(each.price_cost for each in self.spares_used)
        self.get_materials_for_maintenance()

    def action_skip_requisition(self):
        if not self.spares_used:
            if not self.root_cause and self.maintenance_type == 'corrective':
                raise ValidationError('Please Input the root cause analysis')
            else:
                return {
                    'name': 'Skip Consumables',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'maintenance.assign',
                    'target': 'new',
                    'view_id': self.env.ref('maintenance_inheritance.skip_consumable_request').id,
                    'context': {
                        'maintenance_id': self.id,
                    },
                }
        else:
            raise ValidationError('You can not skip a maintenance that has consumables')

    def action_skip_requisition_pro(self):
        self.start = 'on'


    # Mark corrective maintenance as done
    def action_mark_as_done(self):
        return {
            'name': 'Complete Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'maintenance.assign',
            'target': 'new',
            'view_id': self.env.ref('maintenance_inheritance.corrective_maintenance_action_form').id,
            'context': {
                'maintenance_id': self.id,
            },
        }

    def am_done_email(self):
        self.end_time = datetime.now()
        print(self.end_time)
        for record in self:
            if record.end_time and record.start_time and record.maintenance_d:
                print('calculating')
                time = (record.end_time - record.start_time).total_seconds() / 3600.0
                record.duration = time
                record.time_spent = time
                print('Second calculation')
                print(record.end_time)
                print(record.maintenance_d)
                delay = (record.end_time - record.maintenance_d).total_seconds() / 3600.0
                record.delay_time = delay
                print('done')
        template = self.env.ref('maintenance_inheritance.mail_template_emails')
        email_body = f'To {self.employee_id.name},<br>' \
                     f'{self.equipment_id.name} Machine Maintenance has been submitted to you for approval.<br>' \
                     f'Root cause was:  {self.root_cause}<br>' \
                     f'Action Taken: {self.action_taken}.<br>' \
                     f'Technician Remarks:  {self.technician_rem}.<br>' \
                     f'Click the link below to approve or decline the maintenance<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=maintenance.request' \
                     f'<br>Kind regards' \
                     f'<br>'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_id.work_email,
                        'subject': f'Machine Corrective Maintenance Completed',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def user_approval(self):
        return {
            'name': 'User Approval',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'maintenance.assign',
            'target': 'new',
            'view_id': self.env.ref('maintenance_inheritance.corrective_maintenance_user_approval_form').id,
            'context': {
                'maintenance_id': self.id,
            },
        }

    def use_decline(self):
        for each in self.assigned_to:
            template = self.env.ref('maintenance_inheritance.mail_template_emails')
            email_body = f'To {each.name},<br>' \
                         f'{self.equipment_id.name} Machine Maintenance has been declined by the user.<br>' \
                         f'Reason stated:  {self.user_comments}<br>' \
                         f'Click the link below for more details<br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=maintenance.request' \
                         f'<br>Kind regards' \
                         f'<br>'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': each.work_email,
                            'subject': f'Machine Corrective Maintenance Declined',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def ste_timelines(self):
        for record in self:
            if record.end_time and record.schedule_date:
                time = (record.end_time - record.schedule_date).total_seconds() / 3600.0
                record.duration = time
                record.time_spent = time

# -------------------------------------------------------------------------------------------------------------------
# Preventive Maintenance Functions
# -------------------------------------------------------------------------------------------------------------------
    # Creating A Check List
    def action_start_maintenance(self):
        if self.assigned_to:
            state = self.env['maintenance.stage'].search([('name', '=', 'Root Cause Analysis')])
            self.stage_id = state.id
            self.status = 'analysis'
            self.start = 'waiting'
            self.schedule_date = datetime.now()
            self.reference_number = self.env['ir.sequence'].next_by_code('preventive.maintenance.sequence')
            questions = self.env['assessment.questions'].search([('frequency.name', '=', self.frequency.name),
                                                                 ('asset_name.name', '=', self.equipment_id.name)])
            if questions.check_list:
                for each in questions.check_list:
                    self.env['check.asset'].create({
                        'test': each.test,
                        'preventive_id': self.id,
                    })
            else:
                raise ValidationError('Come On John add Some Product Checks For this Equipment')
        else:
            raise ValidationError('Please select at least one Technician')

    def action_complete_maintenance(self):
        if any(parameter.state == 'new' for parameter in self.asset_check_list):
            raise ValidationError('All Checks should be done to mark a preventive maintenance as done')
        else:
            # calculate the amount
            for each in self.spares_used:
                each.price_cost = each.quantity_used * each.cost
            self.cost = sum(each.price_cost for each in self.spares_used)
            self.end_time = datetime.now()
            # Calculating the time used to do the maintenance
            for record in self:
                if record.end_time and record.maintenance_date and record.start_time:
                    time_difference = (record.end_time - record.schedule_date).total_seconds() / 3600.0
                    record.duration = time_difference
                    time_taken = (record.end_time - record.start_time).total_seconds() / 3600.0
                    record.time_spent = time_taken

                    time = (record.end_time - record.maintenance_date).total_seconds() / 3600.0
                    if time > 10:
                        self.delay_time = time
                        self.prev_timing = 'delayed'
                        print('updated')
                        return {
                            'name': 'Maintenance Delay Reason',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'form',
                            'res_model': 'maintenance.assign',
                            'target': 'new',
                            'view_id': self.env.ref('maintenance_inheritance.maintenance_delay').id,
                            'context': {
                                'maintenance_id': self.id,
                            },
                        }
                    else:
                        return {
                            'name': 'Submit Maintenance',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'form',
                            'res_model': 'maintenance.assign',
                            'target': 'new',
                            'view_id': self.env.ref('maintenance_inheritance.preventive_maintenance_done_form').id,
                            'context': {
                                'maintenance_id': self.id,
                            },
                        }

    def corn_trial_btn(self):
        self.env['maintenance.equipment'].generate_a_preventive_maintenance_record()

    def update_maintenance_date(self):
        if self.frequency.name == 'Daily':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Daily')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=1)
        elif self.frequency.name == 'Weekly':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Weekly')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=7)
        elif self.frequency.name == 'Semi Monthly':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Semi Monthly')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=15)
        elif self.frequency.name == 'Monthly':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Monthly')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=30)
        elif self.frequency.name == 'Quarterly':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Quarterly')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=90)
        elif self.frequency.name == 'Semi Annually':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Semi Annually')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=182)
        elif self.frequency.name == 'Annually':
            for each in self:
                item = self.env['assessment.questions'].search([('asset_name', '=', each.equipment_id.id),
                                                                ('frequency.name', '=', 'Annually')])
                if item:
                    item.next_maintenance_date = fields.Datetime.now() + timedelta(days=365)


class LogProductUsed(models.TransientModel):
    _name = "spare.store"

    product = fields.Many2one('product.product', string='Product')
    cost = fields.Float(string='Cost', related='product.standard_price')
    code = fields.Char(string='Internal Ref', related='product.default_code')
    quantity_used = fields.Float(string='Quantity')
    price_cost = fields.Float(string='Total Cost', readonly=True)
    parent_maintenance = fields.Many2one('maintenance.request', string='Maintenance ID')


class StockPickingMaintenance(models.Model):
    _inherit = 'stock.picking'

    maintenance_id = fields.Char(string="Maintenance ID")




