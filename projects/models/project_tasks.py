import mimetypes
import base64
import os

from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError


class ProjectApplicatModification(models.Model):
    _inherit = 'project.task'

    project_type = fields.Many2one('project.project', string='Project Type')
    assigned_to = fields.Many2one('res.users', string='Assigned To', readonly=True)
    project_name = fields.Char(string='Project Name', related='project_id.name')
    # crm_id = fields.Many2one('crm.lead', string='Inquiry Source', readonly=True)
    crm_ids = fields.Many2one('crm.lead', string='Inquiry Source', readonly=False)
    location = fields.Char(string='Location', readonly=True)
    mounting_type = fields.Selection([('Flat', 'Flat'), ('Angled', 'Angled'), ('Roof Tile', 'Roof Tile'),
                                      ('Corrugated Iren Sheets', 'Corrugated Iren Sheets'), ('Concrete', 'Concrete'),
                                      ('Waterproofing', 'Waterproofing'), ('Load Bearing', 'Load Bearing')],
                                     string='Type Of Mounting', readonly=True)
    solar_system = fields.Selection([('Grid Tie', 'Grid Tie'), ('Hybrid', 'Hybrid'), ('Off Grid', 'Off Grid'),
                                     ('Battery Back Up', 'Battery Back Up')], string='Type of Solar System',
                                    readonly=True)
    system_phase = fields.Selection([('Single Phase', 'Single Phase'), ('Three Phase', 'Three Phase')],
                                    string='System Phase', readonly=True)
    electricity_bill = fields.Binary(string='Electricity Bill', readonly=True)
    quotation_deadline = fields.Date(string='Quotation Deadline', readonly=True)
    # assigned_to = fields.Many2one('hr.employee', string='Assigned To')
    solar_status = fields.Selection([('inquiry', 'Inquiry'), ('survey', 'Survey'), ('quotation', 'Quotation'),
                                     ('proposition', 'Proposition'),
                                     ('start', 'Start'), ('progress', 'Progress'), ('verification', 'Verification'),
                                     ('complete', 'Completed'), ('lost', 'Lost')], default='inquiry', string='status')
    start_survey = fields.Datetime(string='Survey Start Time', readonly=True)
    grab_time = fields.Datetime(string='Grabbed On', readonly=True)
    end_survey = fields.Datetime(string='Survey End Time', readonly=True)
    project_start_time = fields.Datetime(string='Project Start Time', readonly=True)
    project_end_time = fields.Datetime(string='Project End Time', readonly=True)
    project_time = fields.Float(string='Project Time Taken', readonly=True)
    survey_time = fields.Float(string='Total Survey Time', readonly=True)
    load_list = fields.Binary(string='Load List', readonly=True)
    analyzer_report = fields.Binary(string='Analyzer Report', readonly=True)
    survey_state = fields.Selection([('open', 'Open'), ('done', 'Done')], string='Survey State')
    quotation_attachment = fields.Binary(string='Quotation Attachment', readonly=True)
    approval_comments = fields.Text(string='Verification Comments', readonly=True, tracking=True)
    bom_ids = fields.One2many('project.boms', 'parent_project', string='Project BOMs')
    subtasks_ids = fields.One2many('project.sub.tasks', 'project_sub_task', string='Project Sub Tasks')
    tools_tracking = fields.One2many('tool.tracking', 'tools_parent', string='Project Tools')
    daily_report_ids = fields.One2many('project.time.sheet', 'project_task_timesheet', string='Daily Reports')
    transfer_created = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Is Transfer Created')
    tool_transfer = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Is Tool Transfer Created')
    # user_ids = fields.Many2many('res.users', string='Assigned To', readonly=True)
    project_id = fields.Many2one('project.project', string='Project', readonly=True)
    sales_person = fields.Many2one('res.users', string='Sales Person', readonly=True)
    quotation_attachment_name = fields.Char(string='Attachment Name', readonly=True)
    button_visibility = fields.Char(string='Visibility State', related='stage_id.name')
    finance_approval = fields.Selection([('pending_approval', 'Pending Approval'), ('approved', 'Approved')],
                                        default='pending_approval', string='Finance Approval', tracking=True)
    finance_approval_time = fields.Datetime(string='Finance Approval Time', readonly=True)
    finance_comment = fields.Text(string='Finance Comments', readonly=True)
    drawing_attachment = fields.Binary(string='Drawing attachment', readonly=True)
    complexity_set = fields.Boolean(string='Is complexity set')

    # ---------------------------------------------------------------------------------------------------------------
    # -----------------------------------NPSL Automation Fields _----------------------------------------------------
    # --------------------------------------------------------------------------------------------------------------
    bom_product_ids = fields.One2many('npsl.bom.products', 'bom_products', string='Boards')
    production_ids = fields.One2many('production.stages.slave', 'project_ids', string='Production Operations Guide')
    npsl_logo = fields.Binary(string='Logo')
    npsl_quotation = fields.Binary(string='Quotation Attachment')
    npsl_drawing_attachment = fields.Binary(string='Drawing Template')
    boq = fields.Binary(string='B.O.Q')
    other_attachment = fields.Many2many('ir.attachment', string='Other Documents')
    load_schedule = fields.Binary(string='Load Schedule')
    quotation_file_name = fields.Char("Quotation File Name")
    drawing_file_name = fields.Char("Drawing File Name")
    total_costing = fields.Float(string='Total Costing', compute='get_the_total_costing')
    total_for_boards_used = fields.Integer(string='Total % Used in sub boards', compute='get_total_percent_used')
    total_costing_int = fields.Integer(string='Total Costing', compute='get_the_total_costing_int')
    total_labour_cost = fields.Float(string='Total Labour Cost', compute='get_the_total_labour_costing')
    total_material_costing = fields.Float(string='Material Costing', compute='get_the_total_material_costing')
    rejection_reason = fields.Text(string='Quotation Rejection Comments', readonly=True, tracking=True)
    drawing_rejection_reason = fields.Text(string='Drawing Rejection Comments', readonly=True, tracking=True)
    down_payment = fields.Boolean(string='Down Payment Confirmed', default=True)
    as_built = fields.Binary(string='As Built Drawing', readonly=True)
    information_details = fields.Text(string='Information Request Details', readonly=True, tracking=True)
    counter = fields.Integer(compute='get_number_of_attempts')
    approval_remarks = fields.Text(string='Costing Approval Comments', readonly=True)
    drawing_approval_remarks = fields.Text(string='Drawing Approval Comments', readonly=True)
    testing_comments = fields.Text(string='Testing Approval Comments', readonly=True)
    complexity_integer = fields.Integer(string='Complexity')
    request_time = fields.Datetime(string='Request Date')
    quotation_upload_time = fields.Datetime(string='Quotation Upload Time')
    Quotation_time = fields.Float(string='Quotation Time Taken', compute='calculate_time_taken')

    rejection_reason_set = fields.Selection([('scope_change', 'Change In Scope'),
                                             ('drawing_improvement', 'Drawing Improvement')], string='Rejection Reason')
    attached_drawing = fields.Binary(string='Main Drawing Attachment')
    drawing_approval_attachment = fields.Binary(string='Drawing Approval Attachment',
                                                help="Proof of client approval")
    testing_approval_attachment = fields.Binary(string='Testing Approval Attachment',
                                                help="Proof of client approval")
    client_name = fields.Many2one('res.partner', string='Client Name', related='crm_ids.partner_id')
    project_number = fields.Char(string='Project Number', readonly=True)
    drawing_actual_name = fields.Char(string='Actual Name(Do Not Use)', readonly=True)
    sales_quotation_amount = fields.Float(string='Quotation Amount Total', compute='get_total_quote')
    sales_quotation_amount_int = fields.Integer(string='Total Quotation Amount incl. VAT', compute='get_total_quote_integer')
    design_concept = fields.Binary(string='Design Concept')
    asbuilt_file_name = fields.Char(string='As Built Drawing FIle Name')
    sale_order_counter = fields.Integer(string='Sale_order_counter', compute='count_sales_order')
    alternate_labour_cost = fields.Float(string='Alternate Labour Cost', help='25% Of Material Cost',
                                         compute='get_alternat_labour_cost')
    # -----------------------------------------Time Tracking -----------------------------------------------------
    drawing_deadline = fields.Datetime(string='Drawing Deadline')
    drawing_submit_time = fields.Datetime(string='Drawing Submit Time')
    drawing_approval_deadline = fields.Datetime(string='Drawing Approval Deadline')
    drawing_approval_time = fields.Datetime(string='Drawing Approval Time')
    production_deadline = fields.Datetime(string='Production Deadline')
    as_built_deadline = fields.Datetime(string='As Built Drawing Deadline')
    as_built_submit_time = fields.Datetime(string='As Built Drawing submit Time')
    as_built_approval_deadline = fields.Datetime(string='As Built Approval Deadline')
    as_built_approval_time = fields.Datetime(string='As Built Approval Time')
    complete_time = fields.Datetime(string='Completion Time')

    # Escalation Request
    escalation_requested = fields.Boolean(string='Escalation Requested')
    escalation_reason = fields.Text(string='Escalation Justification', tracking=True)
    escalation_date = fields.Datetime(steing='Expected Escalation Deadline', tracking=True)
    request_stage = fields.Char(string='Escalation Request stage')

    projected_deadline = fields.Datetime(string='Projected Deadline', tracking=True, readonly=True)
    quotation_win_time = fields.Datetime(string='Quotation Win Time', tracking=True)
    product_name = fields.Text(string='Product(s) Name')
    more_information = fields.Boolean(string='More Information', default=False)
    point_of_improvement = fields.Text(string='Client Request Details')

    # --------------------------------------------------------------------------------------------------------------
    # ---------------------------------------Grabbing the task --------------------------------------------------
    def grab_the_task(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Survey')])
        self.stage_id = next_stage.id
        self.solar_status = 'survey'
        self.transfer_created = 'no'
        self.survey_state = 'open'
        self.user_ids = [(4, self.env.user.id)]
        self.grab_time = datetime.now()

    # -------------------------------------- Survey Function -------------------------------------------------------
    def action_do_survey(self):
        if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
            if not self.start_survey or self.survey_state == 'open':
                self.start_survey = datetime.now()
                self.survey_state = 'done'
            else:
                return {
                    'name': 'Submit Survey Report',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'project.wizards',
                    'view_id': self.env.ref('projects.action_submit_survey').id,
                    'target': 'new',
                    'context': {
                        'task_id': self.id,
                    },
                }
        else:
            raise ValidationError('This Project is not assigned to You')

    # ------------------------------------------------- Quotation Functions -----------------------------------------
    def action_submit_quotation(self):
        if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
            self.quotation_attachment_name = self.name
            return {
                'name': 'Submit Quotation',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.submit_project_quotation').id,
                'target': 'new',
                'context': {
                    'task_id': self.id,
                },
            }
        else:
            raise ValidationError('This project is not assigned to you')

    # Sending quotation approval email

    def action_send_quotation_email(self):
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear {self.sales_person.name},<br>' \
                     f'Please note that the quotation for the {self.name} project has been submitted.<br>' \
                     f'Kindly find the attached quotation document.<br>'

        if self.quotation_attachment and self.quotation_attachment_name:
            mime_type, _ = mimetypes.guess_type(self.quotation_attachment_name)
            mime_type = mime_type or 'application/octet-stream'

            # Clear previous attachments
            template.write({
                'attachment_ids': [(5, 0, 0)]
            })

            # Create the new attachment
            attachment = self.env['ir.attachment'].create({
                'name': 'Project Quotation Document.pdf',
                'type': 'binary',
                'datas': self.quotation_attachment,
                'res_model': 'project.task',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Update email template with attachment and email details
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.sales_person.login,
                'subject': f'{self.name} Project Quotation',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Clear attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)]
        })

    # -----------------------------------------Finance Approval --------------------------------------------------
    def actin_finance_approval(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'accounts03@neiltd.com' or self.env.user.login == 'accounts04@neiltd.com':
            return {
                'name': 'Finance Verification',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.finance_approval_wizard').id,
                'target': 'new',
                'context': {
                    'task_id': self.id,
                },
            }
        else:
            raise ValidationError('Only finance team can approve')

    # ------------------------------------------Start Project ----------------------------------------------------

    def action_start_project(self):
        if self.finance_approval == 'approved':
            if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
                return {
                    'name': 'Attach Project Drawing',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'project.wizards',
                    'view_id': self.env.ref('projects.attaching_a_drawing').id,
                    'target': 'new',
                    'context': {
                        'task_id': self.id,
                    },
                }
            else:
                raise ValidationError('This project is not assigned to you')
        else:
            raise ValidationError('Sorry Finance team has to approve the project first')

    def action_start_project_pro(self):
        self.project_start_time = datetime.now()
        next_stage = self.env['project.task.type'].search([('name', '=', 'In Progress'), ('sequence', '=', 6)])
        self.stage_id = next_stage.id
        self.solar_status = 'progress'

    # ---------------------------------------marking as done ---------------------------------------------------
    def action_mark_as_done(self):
        if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
            self.project_end_time = datetime.now()
            next_stage = self.env['project.task.type'].search([('name', '=', 'Pending Verification')])
            self.stage_id = next_stage.id
            self.solar_status = 'verification'
            self.project_time = (self.project_end_time - self.project_start_time).total_seconds() / 3600.0
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Solar Team Leader,<br>' \
                         f'Please be informed that the {self.name} project, located at {self.location}, ' \
                         f'has been completed and is now awaiting your approval.<br>' \
                         f'You can click the link below to access the project details:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a>'

            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'mayur@neiltd.com, alpesh@neiltd.com',  # Email to solar team
                            'subject': f'{self.name} Project Completed',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        else:
            raise ValidationError('Are you sure this task was assigned to you??')

    # --------------------------------------Action verify the project ------------------------------------------
    def action_verify_or_reject(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'alpesh@neiltd.com' or self.env.user.login == 'mayur@neiltd.com':
            return {
                'name': 'Verify Project',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.action_project_verification').id,
                'target': 'new',
                'context': {
                    'task_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to approve the project task')

    # ---------------------------------------- Transfer Material ----------------------------------------
    def action_transfer_materials(self):
        if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
            if self.bom_ids:
                picking = self.env['stock.picking.type'].search([('name', '=', 'Solar Project Delivery'),
                                                                 ('sequence_code', '=', 'SOLDEL')])
                parent = self.env['stock.location'].search([('name', '=', 'Partner Locations'), ('usage', '=', 'view')])
                to_location = self.env['stock.location'].search([('name', '=', 'Customers'), ('usage', '=', 'customer'),
                                                                 ('location_id', '=', parent.id)])
                # Checking if there is a transfer
                transfer = self.env['stock.picking'].search([('project_id', '=', self.id), ('origin', '=', 'SOLDEL'),
                                                             ('state', '!=', 'done'),
                                                             ('backorder_id', '=', False),
                                                             ('state', '!=', 'cancel')])
                self.transfer_created = 'yes'
                if transfer:
                    to_move = self.bom_ids
                    for line in to_move:
                        picking = self.env['stock.move'].search([('product_id', '=', line.product_name.id),
                                                                 ('picking_id', '=', transfer.id),
                                                                 ('picking_id.origin', '=', 'SOLDEL')])
                        if line.is_done == 'done' and picking:
                            # Adjusting quantity of a line item
                            for each in picking:
                                if line.qty != each.product_uom_qty and line.id == each.bom_id_field:
                                    each.product_uom_qty = line.qty
                                    transfer.action_confirm()
                                else:
                                    print('Done')
                        elif line.product_name.bom_ids.type != 'phantom':
                            self.env['stock.move'].create({
                                'name': line.product_name.name,
                                'product_id': line.product_name.id,
                                'product_uom_qty': line.qty,
                                'picking_id': transfer.id,
                                'product_uom': line.product_name.uom_id.id,
                                'location_id': 8,
                                'location_dest_id': to_location.id,
                                'bom_id_field': line.id,
                            })
                        elif line.product_name.bom_ids.type == 'phantom':
                            print('Do the ration here')
                            first_bom = line.product_name.bom_ids[0]
                            quantity_produced = first_bom.product_qty
                            for each in first_bom.bom_line_ids:
                                quantity_consumed = each.product_qty
                                to_transfer = (quantity_consumed / quantity_produced) * line.qty
                                picking_bom = self.env['stock.move'].search([('product_id', '=', each.product_id.id),
                                                                             ('picking_id', '=', transfer.id),
                                                                             ('picking_id.origin', '=', 'SOLDEL')])
                                for amount_moved in picking_bom:
                                    if to_transfer != amount_moved.product_uom_qty and amount_moved.product_id.id == each.product_id.id:
                                        amount_moved.product_uom_qty = to_transfer
                                        transfer.action_confirm()
                                    else:
                                        print('Done')
                        else:
                            print('Failed All')
                        line.is_done = 'done'
                        transfer.action_confirm()
                    return {
                        'name': 'View Transfer',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'stock.picking',
                        'domain': [('project_id', '=', self.id), ('origin', '=', 'SOLDEL')],
                    }

                else:
                    if any(item.is_done == 'new' for item in self.bom_ids):
                        for bom_item in self:
                            stock_picking = self.env['stock.picking'].create({
                                'picking_type_id': picking.id,
                                'location_id': 8,
                                'location_dest_id': to_location.id,
                                'project_id': self.id,
                                'origin': 'SOLDEL',
                            })
                            for line in bom_item.bom_ids:
                                if line.is_done == 'new':
                                    self.env['stock.move'].create({
                                        'name': line.product_name.name,
                                        'product_id': line.product_name.id,
                                        'product_uom_qty': line.qty,
                                        'picking_id': stock_picking.id,
                                        'product_uom': line.product_name.uom_id.id,
                                        'location_id': 8,
                                        'location_dest_id': to_location.id,
                                        'bom_id_field': line.id,
                                    })
                                    line.is_done = 'done'
                            stock_picking.action_confirm()
                        return {
                            'name': 'View Transfer',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'tree,form',
                            'res_model': 'stock.picking',
                            'domain': [('project_id', '=', self.id), ('origin', '=', 'SOLDEL')],
                        }
                    else:
                        return {
                            'name': 'View Transfer',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'tree,form',
                            'res_model': 'stock.picking',
                            'domain': [('project_id', '=', self.id), ('origin', '=', 'SOLDEL')],
                        }
        else:
            raise ValidationError('Please this project was not assigned to you')

    def view_material_transfer(self):
        self.action_transfer_materials()
        return {
            'name': 'View Transfer',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'stock.picking',
            'domain': [('project_id', '=', self.id), ('origin', '=', 'SOLDEL')],
        }

    # -------------------------Tools Transfer ------------------------------------------------
    def tools_transfer(self):
        if any(item.id == self.env.user.id for item in self.user_ids) or self.env.user.login == 'info@neiltd.com':
            if self.tools_tracking:
                picking = self.env['stock.picking.type'].search([('name', '=', 'Tools To Project'),
                                                                 ('sequence_code', '=', 'TOTOP')])
                to_location = self.env['stock.location'].search([('name', '=', 'Projects'), ('usage', '=', 'internal')])
                # Checking if there is a transfer
                transfer = self.env['stock.picking'].search([('project_id', '=', self.id), ('origin', '=', 'TOTOP'),
                                                             ('state', '!=', 'done'), ('backorder_id', '=', False),
                                                             ('state', '!=', 'cancel')])
                self.transfer_created = 'yes'
                if transfer:
                    moves = self.tools_tracking
                    print(len(moves))
                    for line in moves:
                        picking = self.env['stock.move'].search([('product_id', '=', line.product_name.id),
                                                                 ('picking_id', '=', transfer.id),
                                                                 ('picking_id.origin', '=', 'TOTOP')])
                        if line.is_done == 'done' and picking:
                            print('There is a picking')
                            # Adjusting quantity of a line item
                            for each in picking:
                                if line.qty != each.product_uom_qty and line.id == each.tool_id_field:
                                    each.product_uom_qty = line.qty
                                    transfer.action_confirm()
                                    print('We dont care if it is a kit we add')
                                else:
                                    print('Done')
                        elif line.product_name.bom_ids.type != 'phantom':
                            print('adding a line')
                            self.env['stock.move'].create({
                                'name': line.product_name.name,
                                'product_id': line.product_name.id,
                                'product_uom_qty': line.qty,
                                'picking_id': transfer.id,
                                'product_uom': line.product_name.uom_id.id,
                                'location_id': 8,
                                'location_dest_id': to_location.id,
                                'tool_id_field': line.id,
                            })
                        elif line.product_name.bom_ids.type == 'phantom':
                            print('Do the ration here')
                            first_bom = line.product_name.bom_ids[0]
                            quantity_produced = first_bom.product_qty
                            for each in first_bom.bom_line_ids:
                                quantity_consumed = each.product_qty
                                to_transfer = (quantity_consumed / quantity_produced) * line.qty
                                picking_bom = self.env['stock.move'].search([('product_id', '=', each.product_id.id),
                                                                             ('picking_id', '=', transfer.id),
                                                                             ('picking_id.origin', '=', 'TOTOP')])
                                for amount_moved in picking_bom:
                                    if to_transfer != amount_moved.product_uom_qty and amount_moved.product_id.id == each.product_id.id:
                                        amount_moved.product_uom_qty = to_transfer
                                        transfer.action_confirm()
                                    else:
                                        print('Done')
                        else:
                            print('Failed All')
                        line.is_done = 'done'
                        transfer.action_confirm()
                    return {
                        'name': 'Tool Request',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'stock.picking',
                        'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTOP')],
                    }

                else:
                    if any(item.is_done == 'new' for item in self.tools_tracking):
                        for bom_item in self:
                            stock_picking = self.env['stock.picking'].create({
                                'picking_type_id': picking.id,
                                'location_id': 8,
                                'location_dest_id': to_location.id,
                                'project_id': self.id,
                                'origin': 'TOTOP',
                            })
                            for line in bom_item.tools_tracking:
                                if line.is_done == 'new':
                                    self.env['stock.move'].create({
                                        'name': line.product_name.name,
                                        'product_id': line.product_name.id,
                                        'product_uom_qty': line.qty,
                                        'picking_id': stock_picking.id,
                                        'product_uom': line.product_name.uom_id.id,
                                        'location_id': 8,
                                        'location_dest_id': to_location.id,
                                        'tool_id_field': line.id,
                                    })
                                    line.is_done = 'done'
                            stock_picking.action_confirm()
                        return {
                            'name': 'Tool Request',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'tree,form',
                            'res_model': 'stock.picking',
                            'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTOP')],
                        }
                    else:
                        return {
                            'name': 'Tool Request',
                            'type': 'ir.actions.act_window',
                            'view_mode': 'tree,form',
                            'res_model': 'stock.picking',
                            'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTOP')],
                        }
        else:
            raise ValidationError('The project is not assigned to you')

    # ------------------------------------------Raise A Sales Order ------------------------
    def action_raise_sales_order(self):
        orders = self.env['sale.order'].search([('opportunity_id', '=', self.crm_id.id), ('state', '=', 'sale')])
        if orders:
            return {
                'name': 'Quotation',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'sale.order',
                'domain': [('opportunity_id', '=', self.crm_id.id), ('state', '=', 'sale')],
            }
        else:
            raise ValidationError('Quotation not available as at now')

    def finish_project_email(self):
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Managing Director,<br>' \
                     f'I am pleased to inform you that the {self.name} project, located at {self.location}, ' \
                     f'has been successfully completed.<br>' \
                     f'You can click the link below to view the project details:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'niraj@neiltd.com',
            'subject': f'{self.name} Project Completed',
            'body_html': email_body,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    def send_approve_email(self):
        for each in self.user_ids:
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear {each.name},<br>' \
                         f'I am pleased to inform you that the {self.name} project, located at {self.location}, ' \
                         f'has been approved by Finance team. You can proceed with project execution.<br>' \
                         f'You can click the link below to view the project details:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': each.login,
                'subject': f'{self.name} Approved By Finance',
                'body_html': email_body,
            })

            # Send the email to the MD
            template.send_mail(self.id, force_send=True)

    def send_followup_email(self):
        for each in self.user_ids:
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear {each.name},<br>' \
                         f'{self.name} project, located at {self.location}, ' \
                         f'has been rejected by Finance team.<br>' \
                         f'You can click the link below to view the project details:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': each.login,
                'email_cc': self.sales_person.login,
                'subject': f'{self.name} Rejected By Finance',
                'body_html': email_body,
            })

            # Send the email to the MD
            template.send_mail(self.id, force_send=True)

    # -----------------------------------------------------------------------------------------------------------------
    # ----------------------------------------NPSL Automation --------------------------------------------------------
    # -----------------------------------------------------------------------------------------------------------------

    # Seting the logo
    @api.model
    def set_powder_logo(self):
        module_path = os.path.dirname(__file__)
        img_path = os.path.join(module_path, 'static', 'img', 'npsl_logo.jpg')
        with open(img_path, 'rb') as image_file:
            encoded_image = base64.b64encode(image_file.read())
            self.npsl_logo = encoded_image

        return True

    # ---------------------------------------Getting Quotation Ammount ------------------------------
    def get_total_quote(self):
        quote = self.env['sale.order'].search([('project_number', '=', self.id)], limit=1)
        self.sales_quotation_amount = quote.amount_total

    def get_total_quote_integer(self):
        quote = self.env['sale.order'].search([('project_number', '=', self.id)], limit=1)
        self.sales_quotation_amount_int = int(quote.amount_total)

    def count_sales_order(self):
        quote = self.env['sale.order'].search([('project_number', '=', self.id)], limit=1)
        if quote:
            self.sale_order_counter = 1
        else:
            self.sale_order_counter = 0

    def view_npsl_sales_order(self):
        if not self.bom_product_ids:
            raise ValidationError('No sales order created!!')
        company = self.env.user.company_id
        if self.npsl_logo:
            pass
        else:
            self.set_powder_logo()
        quote = self.env['sale.order'].search([('project_number', '=', self.id)], limit=1)
        if not quote:
            # create the sales order before getting to it
            sales_order = self.env['sale.order'].create({
                'project_number': self.id,
                'partner_id': self.crm_ids.partner_id.id,
                'npsl_logo': self.npsl_logo,
                'company_id': company.id,
            })
            for each in self.bom_product_ids:
                product_ids = self.env['product.product'].search([('name', '=', each.product.name),
                                                                  ('default_code', '=', each.product.default_code)],
                                                                 limit=1)
                self.env['sale.order.line'].create({
                    'product_template_id': each.product.id,
                    'product_uom': each.product.uom_id.id,
                    'product_id': product_ids.id,
                    'product_uom_qty': each.quantity,
                    'name': each.description,
                    'order_id': sales_order.id,
                    'customer_lead': 0.00,
                })
                print('returning')
            return {
                'name': 'Quotations',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'sale.order',
                'res_id': sales_order.id,
            }
        else:
            print('Opening')
            return {
                'name': 'Quotations',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'sale.order',
                'res_id': quote.id,
            }

    # ------------------------------------------ Create a quotation -----------------------------------------
    def action_create_quotation(self):
        if self.bom_product_ids:
            if self.sales_quotation_amount == 0.00:
                raise ValidationError('Please create a Quotation by clicking the Sales Order Button!!')
            item = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
            if item:
                item.comments = None
                item.costing_value = self.total_costing
                item.sales_quotation_amount = self.sales_quotation_amount
                return {
                    'name': 'Nationwide Power System Quotations',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'n_power.quotation',
                    'res_id': item.id,
                    'view_id': self.env.ref('projects.n_power_quotation_form').id,
                    'target': 'new'
                }
            else:
                new_quotation = self.env['n_power.quotation'].create({
                    'parent_project': self.id,
                    'costing_value': self.total_costing,
                    'sales_quotation_amount': self.sales_quotation_amount,
                })
                return {
                    'name': 'Nationwide Power System Quotations',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'n_power.quotation',
                    'res_id': new_quotation.id,
                    'view_id': self.env.ref('projects.n_power_quotation_form').id,
                    'target': 'new'
                }
        else:
            raise ValidationError('Please add some Boards!!')

    # ---------------------------------------------- Getting the Costing Total ------------------------------------
    def get_the_total_costing(self):
        if self.bom_product_ids:
            for each in self.bom_product_ids:
                bom_cost = [record.total_costing for record in self.bom_product_ids]
                sum_of_cost = sum(bom_cost)
                self.total_costing = sum_of_cost
        else:
            self.total_costing = 0.00

    def compute_price_for_all(self):
        for each in self.bom_product_ids:
            each.product.button_bom_cost()


    def get_total_percent_used(self):
        if self.bom_product_ids:
            for each in self.bom_product_ids:
                total_percent_used = [record.complexity_integer for record in self.bom_product_ids]
                total_for_boards = sum(total_percent_used)
                self.total_for_boards_used = total_for_boards
        else:
            self.total_for_boards_used = 0

    def get_the_total_costing_int(self):
        if self.bom_product_ids:
            for each in self.bom_product_ids:
                bom_cost = [record.total_costing for record in self.bom_product_ids]
                sum_of_cost = sum(bom_cost)
                self.total_costing_int = int(sum_of_cost)
        else:
            self.total_costing_int = 0

    # ------------------------------------------Total Material Cost ------------------------------------------
    def get_the_total_material_costing(self):
        if self.bom_product_ids:
            for each in self.bom_product_ids:
                bom_cost = [record.total_material_costing for record in self.bom_product_ids]
                sum_of_cost = sum(bom_cost)
                self.total_material_costing = sum_of_cost
        else:
            self.total_material_costing = 0.00

    def get_alternat_labour_cost(self):
        if self.total_material_costing > 0.00:
            self.alternate_labour_cost = self.total_material_costing * 0.25
        else:
            self.alternate_labour_cost = 0.00

    # ----------------------------------------------Total Labour Cost -----------------------------------------------
    def get_the_total_labour_costing(self):
        if self.total_material_costing and self.total_costing:
            self.total_labour_cost = self.total_costing - self.total_material_costing
        else:
            self.total_labour_cost = 0.00

    def submit_costing(self):
        self.quotation_upload_time = datetime.now()
        if self.total_costing > 1000000:
            next_stage = self.env['project.task.type'].search([('name', '=', 'Quotation Approval')])
            quotation_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
            self.stage_id = next_stage.id
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Alpesh,<br>' \
                         f'Please note that the quotation for the {self.name} project (Ref: {self.project_number}) ' \
                         f'has been sent to you for your approval.<br>' \
                         f'Project details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'System Cost: {self.total_costing}<br>' \
                         f'System Quotation: {self.sales_quotation_amount}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'Requested Date: {self.request_time + timedelta(hours=3)}<br>' \
                         f'Click the link below to approve or reject the quotation:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Quotation</a>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'alpesh@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} NPSL Quotation Approval Request',
                'body_html': email_body,
            })

            # Send the email to the MD
            template.send_mail(self.id, force_send=True)
        else:
            self.quotation_approval_effect()

    def quotation_approval_effect(self):
        # Set the task to the next stage
        next_stage = self.env['project.task.type'].search([('name', '=', 'Client Quotation Approval')])
        quotation_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])

        # Update quotation record state
        quotation_record.drawing_state = 'new'

        if self.stage_id.name == 'Quotation Approval':
            # Log approval by management in project logs
            self.env['project.logs'].create({
                'project_id': self.id,
                'title': self.name,
                'date_log': datetime.now(),
                'stage': self.stage_id.name,
                'remarks': self.approval_remarks,
                'attachment': quotation_record.quotation_attachment,
                'state': 'approval',
            })
        # Update the stage to the next stage
        self.stage_id = next_stage.id
        # Define the email template and body
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f"""Dear {self.crm_ids.partner_id.name},<br>
                         I hope this email finds you well.<br>
                         Please find attached the quotation for the LV board as requested. <br>
                         The document includes the detailed pricing, specifications, and scope of supply. 
                         We have tailored the solution to meet your requirements, and we believe it will provide optimal
                          performance for your system.<br><br>
                         Should you have any questions or need further clarification, please feel free to reach out.<br> 
                         Thank you for considering our services. We look forward to the opportunity to work together 
                         on this project.<br><br>
                         <b>Best Regards,</b><br>
                         <b>Nationwide Power Systems </b>
                        """

        # Proceed if there's a quotation to attach
        if self.npsl_quotation:
            mime_type = 'application/pdf'
            attachment = self.env['ir.attachment'].create({
                'name': quotation_record.quotation_file_name,
                'type': 'binary',
                'datas': self.npsl_quotation,
                'res_model': 'project.task',
                'res_id': self.id,
                'mimetype': mime_type,
            })
            if not self.crm_ids.email_tow:
                raise ValidationError('Please ensure Email 2 is provided in the CRM record')
            if not self.crm_ids.email_three:
                self.crm_ids.email_three = ''
            if not self.crm_ids.email_from:
                self.crm_ids.email_from = ''
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.crm_ids.email_tow,
                'reply_to': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'email_cc': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'subject': f'{self.name} Quotation',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            template.send_mail(self.id, force_send=True)

        # Reset template attachments after sending
        template.write({
            'email_cc': False,
            'attachment_ids': [(5, 0, 0)]
        })

    def quotation_rejection_effect(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Quotation')])
        quotation_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
        quotation_record.state = 'new'
        # Loging Quotation Rejection Comments
        self.env['project.logs'].create({
            'project_id': self.id,
            'title': self.name,
            'date_log': datetime.now(),
            'stage': self.stage_id.name,
            'remarks': self.rejection_reason,
            'attachment': quotation_record.quotation_attachment,
            'state': 'rejection',
        })
        self.stage_id = next_stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear NPSL Team,<br>' \
                     f'Please note that the prepared quotation for {self.name} ' \
                     f'project (Ref:{self.project_number}) has been ,<br>' \
                     f'rejected by the management.<br>' \
                     f'Project details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'Request Date: {self.request_time + timedelta(hours=3)}<br>' \
                     f'Rejection Remarks: <b>{self.rejection_reason}</b><br>' \
                     f'Please make the necessary adjustments and resubmit the quotation for approval.<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Quotation</a>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'panelest1@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} NPSL Quotation Approval Request',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    # ------------------------------------------------NPSL Drawing Functions -----------------------------------------
    def action_upload_drawing(self):
        item = self.env['n_power.quotation'].search([('parent_project', '=', self.id)], limit=1)
        if item:
            item.comments = None
            item.drawing_attachment = self.attached_drawing
            return {
                'name': 'Project Drawing',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'n_power.quotation',
                'res_id': item.id,
                'target': 'new',
                'view_id': self.env.ref('projects.n_power_drawing_form').id,
            }
        else:
            new_quotation = self.env['n_power.quotation'].create({
                'parent_project': self.id,
                'drawing_state': 'new',
            })
            return {
                'name': 'Nationwide Power System Quotations',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'n_power.quotation',
                'res_id': new_quotation.id,
                'target': 'new',
                'view_id': self.env.ref('projects.n_power_drawing_form').id,
            }

    def submit_drawing(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Drawing Approval')])
        drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
        self.stage_id = next_stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Alpesh,<br>' \
                     f'Please note that the drawing for the {self.name} project (Ref: {self.project_number}) ' \
                     f'has been sent to you for approval.<br>' \
                     f'Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'Request Date: {self.request_time + timedelta(hours=3)}<br>' \
                     f'Click the link below to approve or reject the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Drawing</a>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'alpesh@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} NPSL Drawing Approval Request',
            'body_html': email_body,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    def drawing_approval_effect(self):
        # Determine the next stage for task status
        next_stage = self.env['project.task.type'].search([('name', '=', 'Client Drawing Approval')])
        drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])

        # Log the drawing approval in project logs
        self.env['project.logs'].create({
            'project_id': self.id,
            'title': self.name,
            'date_log': datetime.now(),
            'stage': self.stage_id.name,
            'remarks': self.drawing_approval_remarks,
            'attachment': drawing_record.drawing_attachment,
            'state': 'approval',
        })
        self.stage_id = next_stage.id

        # Define the email template
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f"""Dear {self.crm_ids.partner_id.name},<br>
                         I hope this email finds you well.<br>
                         Please find attached the drawings for the LV board. Kindly review the documents at your 
                         earliest convenience. If everything is in order, please sign, stamp, and send back the signed 
                         copies to us for further processing.<br><br>
                         Should you require any changes or have any questions, please don’t hesitate to reach out, and 
                         we will address them promptly.<br><br>
                         Thank you for your cooperation, and we look forward to your feedback soon. <br><br>
                         <b>Best Regards</b><br>
                         <b>Nationwide Power Systems</b>
                      """
        if self.attached_drawing:
            mime_type = 'application/pdf'
            # Create attachment with detected MIME type
            attachment = self.env['ir.attachment'].create({
                'name': self.drawing_actual_name,
                'type': 'binary',
                'datas': self.attached_drawing,
                'res_model': 'project.task',
                'res_id': self.id,
                'mimetype': mime_type,
            })

            # Prepare and send the email
            if not self.crm_ids.email_tow:
                self.crm_ids.email_tow = ''
            if not self.crm_ids.email_three:
                self.crm_ids.email_three = ''
            if not self.crm_ids.email_from:
                self.crm_ids.email_from = ''
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.crm_ids.email_tow,
                'reply_to': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'email_cc': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'subject': f'{self.name} Drawing',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            template.send_mail(self.id, force_send=True)

        # Reset template attachments after sending
        template.write({
            'attachment_ids': [(5, 0, 0)],
            'email_cc': False,
        })

    def drawing_rejection_effect(self):
        if self.button_visibility == 'Drawing Approval':
            print('Rejected By Alpesh')
            next_stage = self.env['project.task.type'].search([('name', '=', 'Pending Drawing')])
            drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
            drawing_record.drawing_state = 'new'
            drawing_record.comments = None
            # Loging Drawing Rejection
            self.env['project.logs'].create({
                'project_id': self.id,
                'title': self.name,
                'date_log': datetime.now(),
                'stage': self.stage_id.name,
                'remarks': self.drawing_rejection_reason,
                'attachment': drawing_record.drawing_attachment,
                'state': 'rejection',
            })
            self.stage_id = next_stage.id
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Please note that the drawing for the {self.name} project (Ref: {self.project_number}) ' \
                         f'has been rejected by management.<br>' \
                         f'Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'Rejection Reason: {self.drawing_rejection_reason}<br>' \
                         f'Click the link below to view the project:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod1@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} NPSL Drawing Rejected By Management',
                'body_html': email_body,
            })

            # Send the email to the MD
            template.send_mail(self.id, force_send=True)
        elif self.button_visibility == 'Client Drawing Approval':
            if self.rejection_reason_set == 'scope_change':
                next_stage_pro = self.env['project.task.type'].search([('name', '=', 'Quotation')])
                drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
                drawing_record.drawing_state = 'new'
                drawing_record.state = 'new'
                drawing_record.comments = None
                self.env['project.logs'].create({
                    'project_id': self.id,
                    'title': self.name,
                    'date_log': datetime.now(),
                    'stage': self.stage_id.name,
                    'remarks': self.drawing_rejection_reason,
                    'attachment': drawing_record.drawing_attachment,
                    'state': 'rejection',
                })
                self.stage_id = next_stage_pro.id
                template = self.env.ref('projects.project_tasks_email_template')
                email_body = f'Please note that the drawing for the {self.name} project (Ref: {self.project_number}) ' \
                             f'has been rejected by the client due to achange in scope, ' \
                             f'which affects the project quotation.<br>' \
                             f'Project Details:<br>' \
                             f'Client: {self.client_name.name}<br>' \
                             f'Project Complexity: {self.complexity_integer}%<br>' \
                             f'Rejection Reason: {self.drawing_rejection_reason}<br>' \
                             f'Click the link below for more details:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Drawing</a>'
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'panelest1@neiltd.com',
                    'subject': f'{self.name} NPSL Drawing Rejected By Client',
                    'body_html': email_body,
                })

                # Send the email to the MD
                template.send_mail(self.id, force_send=True)
            else:
                next_stage = self.env['project.task.type'].search([('name', '=', 'Pending Drawing')])
                drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
                drawing_record.drawing_state = 'new'
                drawing_record.comments = None
                self.env['project.logs'].create({
                    'project_id': self.id,
                    'title': self.name,
                    'date_log': datetime.now(),
                    'stage': self.stage_id.name,
                    'remarks': self.drawing_rejection_reason,
                    'attachment': drawing_record.drawing_attachment,
                    'state': 'rejection',
                })
                self.stage_id = next_stage.id
                template = self.env.ref('projects.project_tasks_email_template')
                email_body = f'Please note that the drawing for the {self.name} project (Ref: {self.project_number}) ' \
                             f'has been rejected by the client for drawing improvement.<br>' \
                             f'Project Details:<br>' \
                             f'Client: {self.client_name.name}<br>' \
                             f'Project Complexity: {self.complexity_integer}%<br>' \
                             f'Rejection Reason: {self.drawing_rejection_reason}<br>' \
                             f'Click the link below for more details:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Drawing</a>'
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'npslprod1@neiltd.com',
                    'email_cc': '',
                    'subject': f'{self.name} NPSL Drawing Rejected By Client',
                    'body_html': email_body,
                })

                # Send the email to the MD
                template.send_mail(self.id, force_send=True)

    def drawing_client_approval_effect(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Pending Production')])
        drawing_record = self.env['n_power.quotation'].search([('parent_project', '=', self.id)])
        self.env['project.logs'].create({
            'project_id': self.id,
            'title': self.name,
            'date_log': datetime.now(),
            'stage': self.stage_id.name,
            'remarks': self.drawing_approval_remarks,
            'attachment': drawing_record.drawing_attachment,
            'state': 'approval',
        })
        self.stage_id = next_stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Please prepare and reserve materials for the {self.name} project (Ref: {self.project_number}).<br>' \
                     f'Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'Click the link below to view or manage the project details:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Drawing</a>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npslprod@neiltd.com',
            'email_cc': 'stores.npsl@neiltd.com',
            'subject': f'{self.name} Project Material Reservation Notification',
            'body_html': email_body,
        })
        template.write({
            'email_cc': False,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    # -----------------------------------------------------Finance Down Payment Confirmation ------------------------
    def action_confirm_down_payment(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'accounts03@neiltd.com' or self.env.user.login == 'accounts04@neiltd.com':
            self.down_payment = True
            if self.button_visibility == 'Pending Production':
                working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                                     limit=1)
                time_to_consume = self.complexity_integer * 0.556
                production_deadline = working_hours.plan_hours(time_to_consume, fields.Datetime.now(),
                                                               compute_leaves=True)
                self.production_deadline = production_deadline
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Please note that the down payment for the {self.name} project (Ref: {self.project_number}) ' \
                         f'has been confirmed by the finance team. You can now proceed with production.<br>' \
                         f'Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'Click the link below for more details:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Drawing</a>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Project Confirmation',
                'body_html': email_body,
            })

            # Send the email to the MD
            template.send_mail(self.id, force_send=True)
        else:
            raise ValidationError('Are you sure you are one of a finance team??')

    # -------------------------------------------------------Start Production ----------------------------------------
    def action_start_production(self):
        if self.down_payment:
            next_stage = self.env['project.task.type'].search([('name', '=', 'In Production')])
            self.stage_id = next_stage.id
        else:
            raise ValidationError('Production can not start before finance approval')

    # ------------------------------------------Client Testing ----------------------------------------------------
    def action_invite_client_for_testing(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Client Testing')])
        self.stage_id = next_stage.id
        if not self.crm_ids.email_tow:
            self.crm_ids.email_tow = ''
        if not self.crm_ids.email_three:
            self.crm_ids.email_three = ''
        if not self.crm_ids.email_from:
            self.crm_ids.email_from = ''
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear {self.crm_ids.partner_id.name},<br>' \
                     f'We are pleased to inform you that {self.name} is ready for testing.<br>' \
                     f'Please let us know when you will be available so that we can make necessary ' \
                     f'arrangements on how the testing will be carried out.<br>' \
                     f'Thank you.<br><br>'\
                     f'<b>Best Regards,</b><br>'\
                     f'Nationwide Power Systems.'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': self.crm_ids.email_tow,
            'reply_to': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
            'email_cc': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
            'subject': f'{self.name} Testing Invitation',
            'body_html': email_body,
        })
        template.write({
            'email_cc': False,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    # ------------------------------------------Action Upload As Built -----------------------------------------------
    def action_upload_as_built(self):
        return {
            'name': 'Upload As Built Drawing',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'n_power.quotation',
            'view_id': self.env.ref('projects.action_upload_as_built').id,
            'target': 'new',
            'context': {
                'drawing_id': self.id,
            },
        }

    # ----------------------------------Requesting For More Information -----------------------------------------------
    def action_request_for_more_information(self):
        return {
            'name': 'Request For More Information',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.wizards',
            'view_id': self.env.ref('projects.request_for_more_information_ids').id,
            'target': 'new',
            'context': {
                'information_id': self.id,
            },
        }

    def sent_the_information_request(self):
        self.more_information = True
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear NPSL Admin,<br>' \
                     f'The NPSL team would like additional information on the {self.name} project (Ref: {self.project_number}).<br>' \
                     f'<br>Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'<br>Request Details:<br>' \
                     f'{self.information_details}<br>' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npsladmin@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} Project Information Clarity Request',
            'body_html': email_body,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    def more_information_provided(self):
        self.more_information = False
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Team,<br>' \
                     f'The additional information on the {self.name} project (Ref: {self.project_number}).<br>' \
                     f'<br>Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'<br>Request Details:<br>' \
                     f'{self.information_details}<br>' \
                     f'you requested has been provided' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'panelest1@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} Project Information Provided',
            'body_html': email_body,
        })

        # Send the email to the MD
        template.send_mail(self.id, force_send=True)

    def view_project_logs(self):
        return {
            'name': 'Project Logs',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'project.logs',
            'domain': [('project_id', '=', self.id)],
        }

    def get_number_of_attempts(self):
        for record in self:
            logs = self.env['project.logs'].search([('project_id', '=', record.id)])
            record.counter = len(logs)

    # ------------------------------------------------Approve Project Testing ----------------------------------------
    def action_approve_or_reject_testing(self):
        print('this is clients reaction')
        return {
            'name': 'Testing Approval Form',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.wizards',
            'view_id': self.env.ref('projects.approve_or_reject_project_testing').id,
            'target': 'new',
            'context': {
                'testing_id': self.id,
            },
        }

    # ---------------------------------------------------Action MArk As Done -----------------------------------------
    def action_mark_project_as_done(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'As Built Drawing')])
        self.env['project.logs'].create({
            'project_id': self.id,
            'title': self.name,
            'date_log': datetime.now(),
            'stage': self.stage_id.name,
            'remarks': self.testing_comments,
            'state': 'approval',
        })
        self.stage_id = next_stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Please prepare the As-Built Drawing for the {self.name} project (Ref: {self.project_number}).<br>' \
                     f'Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'Upload Drawing</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npslprod1@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} AS Built Drawing',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    def project_testing_rejected(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'In Production')])
        self.env['project.logs'].create({
            'project_id': self.id,
            'title': self.name,
            'date_log': datetime.now(),
            'stage': self.stage_id.name,
            'remarks': self.testing_comments,
            'state': 'rejection',
        })
        self.stage_id = next_stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Please note that the {self.name} project (Ref: {self.project_number}) testing has ' \
                     f'been rejected by the client.<br>' \
                     f'Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br><br>' \
                     f'Rejection Reason: {self.testing_comments}<br>' \
                     f'Click the link below to view the project details:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npslprod1@neiltd.com, npsladmin@neiltd.com, panelest1@neitd.com',
            'email_cc': '',
            'subject': f'{self.name} Project Testing Rejected',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    # ------------------------------------------Quotation time taken ------------------------------------------
    def calculate_time_taken(self):
        if self.request_time and self.quotation_upload_time:
            self.Quotation_time = (self.quotation_upload_time - self.request_time).total_seconds() / 3600.0
        else:
            self.Quotation_time = 0.00

    def view_mo_related_to_project(self):
        quote = self.env['sale.order'].search([('project_number', '=', self.id)], limit=1)
        return {
            'name': 'Manufacturing Orders',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'mrp.production',
            'domain': [('id', 'in', quote.mrp_production_ids.ids)],
        }

    def asbuilt_approval_request(self):
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Production Manager,<br>' \
                     f'Please note As Built Drawing for  {self.name} project (Ref: {self.project_number}),' \
                     f'has been sent to you for approval.<br>' \
                     f'<br>Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'<br>Request Details:<br>' \
                     f'{self.information_details}<br>' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npslprod@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} As Built Drawing',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    # --------------------------------------As Built Drawing Approval -------------------------------------------
    def action_approve_as_built_drawing(self):
        drawing_ids = self.env['project.wizards'].create({
            'as_built_drawing': self.as_built,
        })
        return {
            'name': 'As Built Drawing Approval',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.wizards',
            'res_id': drawing_ids.id,
            'view_id': self.env.ref('projects.action_approve_as_built_form').id,
            'target': 'new',
            'context': {
                'as_id': self.id,
            },
        }

    # _____________________________pending confirmation___________________________________________________________
    def sent_as_built_drawing_to_client(self):
        self.complete_time = datetime.now()
        if not self.crm_ids.email_tow:
            self.crm_ids.email_tow = ''
        if not self.crm_ids.email_three:
            self.crm_ids.email_three = ''
        if not self.crm_ids.email_from:
            self.crm_ids.email_from = ''
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f"""Dear {self.crm_ids.partner_id.name},<br>
                            We are pleased to provide the as-built drawing for Project Name: {self.name},
                            Project No.: {self.project_number}. This document details all specifications and captures
                            any modifications made during the manufacturing and assembly process of the 
                            Low Voltage (L.V.) switchboard/Meter board.<br><br>

                            Please review the attached drawing at your convenience. Should you require any further 
                            information or have specific requirements for additional adjustments, feel free to reach 
                            out. We are committed to ensuring the accuracy and quality of our designs and are happy to
                            assist with any further needs.<br><br>

                            Thank you for your trust in our team. We look forward to supporting the success of this
                            project and continuing our productive partnership.<br><br>
                            
                            <b>Best regards,</b><br>
                            <b>Nationwide Power Systems</b>

                            """

        # Proceed if there's a quotation to attach
        if self.as_built:
            if self.asbuilt_file_name:
                file_name = self.asbuilt_file_name
            else:
                file_name = 'As Built Drawing.pdf'
            mime_type = 'application/pdf'
            attachment = self.env['ir.attachment'].create({
                'name': file_name,
                'type': 'binary',
                'datas': self.as_built,
                'res_model': 'project.task',
                'res_id': self.id,
                'mimetype': mime_type,
            })
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.crm_ids.email_tow,
                'reply_to': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'email_cc': ','.join(['npsladmin@neiltd.com', self.sales_person.login, self.crm_ids.email_from, self.crm_ids.email_three]),
                'subject': f'{self.name} As Built Drawing',
                'body_html': email_body,
                'attachment_ids': [(4, attachment.id)],
            })
            template.send_mail(self.id, force_send=True)

        # Reset template attachments after sending
        template.write({
            'email_cc': False,
            'attachment_ids': [(5, 0, 0)]
        })

        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Alpesh, <br>' \
                     f'We are pleased to inform youi that the {self.name} project (Ref: {self.project_number}) ' \
                     f' has ' \
                     f'been completed.<br>' \
                     f'Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br><br>' \
                     f'Rejection Reason: {self.testing_comments}<br>' \
                     f'Click the link below to view the project details:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'alpesh@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} Project Completed',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    def as_built_rejected(self):
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Team,<br>' \
                     f'Please note As Built Drawing for  {self.name} project (Ref: {self.project_number}),' \
                     f'has been rejected by the production manager.<br>' \
                     f'<br>Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'<br>Request Details:<br>' \
                     f'{self.information_details}<br>' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'npslprod1@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} As Built Drawing Rejected',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    def action_raise_escalation_request(self):
        return {
            'name': 'Escalation Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.wizards',
            'view_id': self.env.ref('projects.action_request_escalation_time').id,
            'target': 'new',
            'context': {
                'escalation_id': self.id,
            },
        }

    def send_escalation_request(self):
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Alpesh,<br>' \
                     f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                     f'has been submitted to you for approval.<br>' \
                     f'Justification of request: {self.escalation_reason}.<br>' \
                     f'Expected Date: {self.escalation_date + timedelta(hours=3)}.<br>' \
                     f'<br>Project Details:<br>' \
                     f'Client: {self.client_name.name}<br>' \
                     f'Project Complexity: {self.complexity_integer}%<br>' \
                     f'<br>Request Details:<br>' \
                     f'{self.information_details}<br>' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'alpesh@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} Escalation Request',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

    def action_approve_escalation_request(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Approve Escalation Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.action_approve_escalation_request').id,
                'target': 'new',
                'context': {
                    'escalation_id': self.id,
                },
            }
        else:
            raise ValidationError('Access denied')

    def action_escalation_approval_effect(self):
        if self.request_stage == 'Pending Drawing':
            self.drawing_deadline = self.escalation_date
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been approved.<br>' \
                         f'New Drawing Deadline: {self.escalation_date + timedelta(hours=3)}.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod1@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Approved',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)
        elif self.request_stage == 'Pending Production' or self.request_stage == 'In Production' or self.request_stage == 'Client Testing':
            self.production_deadline = self.escalation_date
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been approved.<br>' \
                         f'New Production Deadline: {self.escalation_date + timedelta(hours=3)}.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Approved',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)
        elif self.request_stage == 'Pending Drawing':
            self.as_built_deadline = self.escalation_date
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been approved.<br>' \
                         f'New Drawing Deadline: {self.escalation_date + timedelta(hours=3)}.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod1@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Approved',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)

    def action_escalation_request_rejection(self):
        if self.request_stage == 'Pending Drawing':
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been rejected.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod1@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Rejected',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)
        elif self.request_stage == 'Pending Production':
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been rejected.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Rejected',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)
        elif self.request_stage == 'Pending Drawing':
            template = self.env.ref('projects.project_tasks_email_template')
            email_body = f'Dear Team,<br>' \
                         f'Please note an escalation request for {self.name} project (Ref: {self.project_number}),' \
                         f'you raised has been rejected.<br>' \
                         f'<br>Project Details:<br>' \
                         f'Client: {self.client_name.name}<br>' \
                         f'Project Complexity: {self.complexity_integer}%<br>' \
                         f'<br>Click the link below to upload the drawing:<br>' \
                         f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                         f'View Project</a><br>'
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'npslprod1@neiltd.com',
                'email_cc': '',
                'subject': f'{self.name} Escalation Request Rejected',
                'body_html': email_body,
            })
            template.send_mail(self.id, force_send=True)

    # -----------------------------------------------NPSL Tool Transfer -------------------------------
    def npsl_tool_transfer(self):
        if self.tools_tracking:
            picking = self.env['stock.picking.type'].search([('name', '=', 'Tools To NPSL Projects'),
                                                             ('sequence_code', '=', 'TOTONP')])
            to_location = self.env['stock.location'].search(
                [('name', '=', 'NPSL Project'), ('usage', '=', 'internal')])
            source_location = self.env['stock.location'].search(
                [('name', '=', 'Stock'), ('usage', '=', 'internal')])
            # Checking if there is a transfer
            transfer = self.env['stock.picking'].search([('project_id', '=', self.id), ('origin', '=', 'TOTONP'),
                                                         ('state', '!=', 'done'), ('backorder_id', '=', False),
                                                         ('state', '!=', 'cancel')])
            self.transfer_created = 'yes'
            if transfer:
                moves = self.tools_tracking
                for line in moves:
                    picking = self.env['stock.move'].search([('product_id', '=', line.product_name.id),
                                                             ('picking_id', '=', transfer.id),
                                                             ('picking_id.origin', '=', 'TOTONP')])
                    if line.is_done == 'done' and picking:
                        print('There is a picking')
                        # Adjusting quantity of a line item
                        for each in picking:
                            if line.qty != each.product_uom_qty and line.id == each.tool_id_field:
                                each.product_uom_qty = line.qty
                                transfer.action_confirm()
                                print('We dont care if it is a kit we add')
                            else:
                                print('Done')
                    elif line.product_name.bom_ids.type != 'phantom':
                        print('adding a line')
                        self.env['stock.move'].create({
                            'name': line.product_name.name,
                            'product_id': line.product_name.id,
                            'product_uom_qty': line.qty,
                            'picking_id': transfer.id,
                            'product_uom': line.product_name.uom_id.id,
                            'location_id': source_location.id,
                            'location_dest_id': to_location.id,
                            'tool_id_field': line.id,
                        })
                    elif line.product_name.bom_ids.type == 'phantom':
                        print('Do the ration here')
                        first_bom = line.product_name.bom_ids[0]
                        quantity_produced = first_bom.product_qty
                        for each in first_bom.bom_line_ids:
                            quantity_consumed = each.product_qty
                            to_transfer = (quantity_consumed / quantity_produced) * line.qty
                            picking_bom = self.env['stock.move'].search([('product_id', '=', each.product_id.id),
                                                                         ('picking_id', '=', transfer.id),
                                                                         ('picking_id.origin', '=', 'TOTONP')])
                            for amount_moved in picking_bom:
                                if to_transfer != amount_moved.product_uom_qty and amount_moved.product_id.id == each.product_id.id:
                                    amount_moved.product_uom_qty = to_transfer
                                    transfer.action_confirm()
                                else:
                                    print('Done')
                    else:
                        print('Failed All')
                    line.is_done = 'done'
                    transfer.action_confirm()
                return {
                    'name': 'Tool Request',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'stock.picking',
                    'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTONP')],
                }

            else:
                if any(item.is_done == 'new' for item in self.tools_tracking):
                    for bom_item in self:
                        stock_picking = self.env['stock.picking'].create({
                            'picking_type_id': picking.id,
                            'location_id': source_location.id,
                            'location_dest_id': to_location.id,
                            'project_id': self.id,
                            'origin': 'TOTONP',
                        })
                        for line in bom_item.tools_tracking:
                            if line.is_done == 'new':
                                self.env['stock.move'].create({
                                    'name': line.product_name.name,
                                    'product_id': line.product_name.id,
                                    'product_uom_qty': line.qty,
                                    'picking_id': stock_picking.id,
                                    'product_uom': line.product_name.uom_id.id,
                                    'location_id': source_location.id,
                                    'location_dest_id': to_location.id,
                                    'tool_id_field': line.id,
                                })
                                line.is_done = 'done'
                        stock_picking.action_confirm()
                    return {
                        'name': 'Tool Request',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'stock.picking',
                        'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTONP')],
                    }
                else:
                    return {
                        'name': 'Tool Request',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'stock.picking',
                        'domain': [('project_id', '=', self.id), ('origin', '=', 'TOTONP')],
                    }
        else:
            raise ValidationError("please add some tools!! ")

    # -----------------------------------------Action Set Complexity ------------------------------------------------
    def action_set_complexity(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'npslprod1@neiltd.com':
            return {
                'name': 'Set Project Complexity',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'production.stages.slave',
                'view_id': self.env.ref('projects.set_project_complexity').id,
                'target': 'new',
                'context': {
                    'complexity_id': self.id,
                },
            }
        else:
            raise ValidationError('Access denied')

    def send_product_creation_request(self):
        """Button action to split and process product_name field and send an email."""
        for record in self:
            if record.product_name:
                # Split the product names by comma and strip any extra spaces
                product_array = [name.strip() for name in record.product_name.split(',')]

                # Construct the product list dynamically
                product_details = ""
                for i, product in enumerate(product_array):
                    product_details += f"{i + 1}. {product} - {self.project_number}<br>"

                # Create the email body
                email_body = f"""
                Dear ERP Admin,<br><br>
                Please create the following products for the <b>{record.name}</b> project (Reference: {record.project_number}):<br>
                {product_details}<br>
                Creating these products will enable other processes to proceed smoothly.<br><br>
                Thank you!<br>
                """

                # Get the email template
                template = self.env.ref('projects.project_tasks_email_template')
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'itadmin@neiltd.com, accounts02@neiltd.com',
                    'email_cc': '',
                    'subject': f'{record.name} Project Product Creation Request',
                    'body_html': email_body,
                })

                # Send the email
                template.send_mail(record.id, force_send=True)

    def action_client_improvement_request(self):
        return {
            'name': 'Quotation Improvement Proposal',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.wizards',
            'view_id': self.env.ref('projects.action_improvement_proposal').id,
            'target': 'new',
            'context': {
                'improvement_id': self.id,
            },
        }

    def send_improvement_notice(self):
        stage = self.env['project.task.type'].search([('name', '=', 'Quotation')])
        self.stage_id = stage.id
        template = self.env.ref('projects.project_tasks_email_template')
        email_body = f'Dear Team,<br>' \
                     f'Please note that {self.client_name.name} is requesting quotation for {self.name}' \
                     f' project (Ref: {self.project_number}), ' \
                     f'to be revised.<br>' \
                     f'Improvement Details: <b>{self.point_of_improvement}</b><br>' \
                     f'<br>Click the link below to upload the drawing:<br>' \
                     f'<a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=project.task">' \
                     f'View Project</a><br>'
        template.write({
            'email_from': 'info@neiltd.com',
            'email_to': 'panelest1@neiltd.com',
            'email_cc': '',
            'subject': f'{self.name} Quotation Revision Request',
            'body_html': email_body,
        })
        template.send_mail(self.id, force_send=True)

