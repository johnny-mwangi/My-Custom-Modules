from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class MainProductsForBom(models.Model):
    _name = "npsl.bom.products"
    _description = 'NPSL BOM Main Products'

    product = fields.Many2one('product.template', string='Product Name')
    quantity = fields.Float(string='QTY', default=1)
    product_cost = fields.Float(string='Product Cost', related='product.standard_price')
    product_code = fields.Char(string='Product Code', related='product.default_code')
    bom_products = fields.Many2one('project.task', string='BOM Products')
    description = fields.Text(string='Description', required=True)
    total_costing = fields.Float(string='Total Costing', compute='get_the_total_costing')
    complexity = fields.Selection(
        [(str(num), str(num)) for num in range(30, 101, 5)],
        string='Project Complexity'
    )
    complexity_integer = fields.Integer(string='Integer complexity', compute='get_complexity_integer')
    total_material_costing = fields.Float(string='Total Material Costing', compute='get_the_total_material_costing')

    @api.depends('product')
    @api.onchange('product')
    def getting_a_default_description(self):
        if self.product:
            self.description = self.product.name
        # Calculation bom cost
        if self.product.bom_ids:
            self.product.button_bom_cost()


    def get_complexity_integer(self):
        for record in self:
            if record.complexity:
                record.complexity_integer = int(record.complexity)
            else:
                record.complexity_integer = 0

    def action_ensure_total_complexity(self):
        if self.bom_products.total_for_boards_used < 100:
            raise ValidationError(f'Total boards complexity should add up to 100% your are currently at {self.bom_products.total_for_boards_used}% !')
        # create a record based on the timelines
        parent_sub_guide = self.env['guidelines'].create({
            'parent_board': self.id,
        })
        for each in self.bom_products.production_ids:
            time = (self.complexity_integer / 100) * each.stage_time
            self.env['production.stages.slave'].create({
                'operation': each.operation,
                'stage_time': time,
                'board_ids': parent_sub_guide.id,
            })
        return {
            'name': 'Board Productions Guide',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'guidelines',
            'res_id': parent_sub_guide.id,
            'target': 'new',
        }


    # checking complexity to ensure it is 100
    # @api.depends('complexity')
    # @api.onchange('complexity')
    # def action_ensure_total_complexity_function(self):
    #     if self.complexity:
    #         print(self.complexity)
    #         print(self.bom_products.total_for_boards_used)
    #         total_percent = self.complexity_integer + self.bom_products.total_for_boards_used
    #         print(total_percent)
    #         print('This is it')
    #         if total_percent > 100:
    #             self.complexity = None
    #             raise ValidationError('The total complexity for all the boards should add up to 100% you know')
    #         else:
    #             return

    # ----------------------------------------Calculating Material Cost --------------------------------------
    def get_the_total_material_costing(self):
        # Get the first bom
        for record in self:
            first_bom = self.env['mrp.bom'].search([('product_tmpl_id', '=', record.product.id),
                                                    ('product_tmpl_id.default_code', '=', record.product.default_code)],
                                                   limit=1)
            if first_bom:
                for each in first_bom:
                    bom_cost = [record.material_cost for record in first_bom]
                    sum_of_cost = sum(bom_cost)
                    general_total = record.quantity * sum_of_cost
                    record.total_material_costing = general_total
            else:
                record.total_material_costing = 0.00

    def get_the_total_costing(self):
        for record in self:
            cost = record.quantity * record.product_cost
            record.total_costing = cost

    def action_create_bom(self):
        bom_id = self.env['mrp.bom'].create({
            'product_tmpl_id': self.product.id
        })
        return {
            'name': 'Product BOM',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_id': bom_id.id,
            'res_model': 'mrp.bom',
        }

    def action_open_bom(self):
        return {
            'name': 'Product BOM',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'mrp.bom',
            'domain': [('product_tmpl_id', '=', self.product.id)],
        }


class NpowerQuotationModel(models.Model):
    _name = 'n_power.quotation'
    _description = 'Nationwide Power System Quotation Model'
    _rec_name = 'project_name'

    parent_project = fields.Many2one('project.task', string='Parent Project', readonly=True)
    project_name = fields.Char(string='Project Name', related='parent_project.name')
    quotation = fields.Html(string='Quotation')
    costing_value = fields.Float(string='System Costing', readonly=True)
    quotation_attachment = fields.Binary(string='Attach Quotation')
    drawing_attachment = fields.Binary(string='Attach Drawing')
    state = fields.Selection([('new', 'New'), ('p_approval', 'Pending Approval'), ('done', 'Done')],
                             default='new', string='Status')
    drawing_state = fields.Selection([('new', 'New'), ('p_approval', 'Pending Approval'),
                                      ('p_c_approval', 'Pending Client Approval'),
                                      ('approved', 'Approved')],
                                     string='Drawing State')
    comments = fields.Text(string='Remarks')
    drawing_approval_attachment = fields.Binary(string='Drawing Approval Attachment',
                                                help="Proof of client approval")
    rejection_reason = fields.Selection([('Quotation', 'Design Improvement'), ('Pending Drawing', 'Drawing Issue')])
    complexity = fields.Selection(
        [(str(num), str(num)) for num in range(30, 101, 5)],
        string='Project Complexity'
    )
    hand_drawing = fields.Binary(string='Design Concept')
    quotation_file_name = fields.Char("Quotation File Name")
    drawing_file_name = fields.Char("Drawing File Name")
    sales_quotation_amount = fields.Float('System Quotation Total incl. VAT', readonly=True)
    rejection_reason = fields.Selection([('scope_change', 'Change In Scope'),
                                         ('drawing_improvement', 'Drawing Improvement')], string='Rejection Reason')
    as_drawing_attachment = fields.Binary(string='As Built Drawing')
    asbuilt_file_name = fields.Char(string='As Built Drawing FIle Name', store=True)

    as_built_new_name = fields.Char(string='As built file name', store=True)

    # @api.depends('as_drawing_attachment')
    @api.onchange('as_drawing_attachment')
    def set_the_drawing_file_name(self):
        item_id = self.env.context.get('drawing_id')
        item = self.env['project.task'].browse(item_id)
        for record in self:
            if not record.as_built_new_name:
                print(item.name)
                record.as_built_new_name = record.asbuilt_file_name
                item.asbuilt_file_name = record.as_built_new_name
            else:
                print('There is a name already')

    # ---------------------------------------------Upload As Built Drawing --------------------------------------------
    def confirm_drawing_upload(self):
        print(self.asbuilt_file_name)
        next_stage = self.env['project.task.type'].search([('name', '=', 'As Built Drawing Approval')])
        item_id = self.env.context.get('drawing_id')
        item = self.env['project.task'].browse(item_id)
        item.as_built = self.as_drawing_attachment
        item.stage_id = next_stage.id
        item.asbuilt_approval_request()
        item.as_built_submit_time = datetime.now()
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                             limit=1)
        time_to_consume = ((int(self.complexity) / 100) * 180) * 0.044
        as_built_approval_deadline = working_hours.plan_hours(time_to_consume, fields.Datetime.now(),
                                                              compute_leaves=True)
        if datetime.now() > item.as_built_approval_deadline:
            as_built_drawing_time_spent = working_hours.get_work_hours_count(item.as_built_approval_deadline,
                                                                             datetime.now(),
                                                                             compute_leaves=True)
        else:
            as_built_drawing_time_spent = -working_hours.get_work_hours_count(datetime.now(),
                                                                             item.as_built_approval_deadline,
                                                                             compute_leaves=True)
        new_projected_date = working_hours.plan_hours(as_built_drawing_time_spent, item.projected_deadline,
                                                      compute_leaves=True)
        item.projected_deadline = new_projected_date
        item.as_built_approval_deadline = as_built_approval_deadline
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': item.id,
        }

    def action_submit_quotation(self):
        if not self.quotation_attachment or not self.hand_drawing:
            raise ValidationError('Please fill in all the fields')
        # Calling the Main product code
        main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
        main_record.npsl_quotation = self.quotation_attachment
        main_record.design_concept = self.hand_drawing
        # main_record.complexity_integer = int(self.complexity)
        main_record.quotation_file_name = self.quotation_file_name
        main_record.submit_costing()
        if main_record.total_costing > 1000000:
            self.state = 'p_approval'
        else:
            self.state = 'done'

        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': main_record.id,
        }

    def action_approve_quotation(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            self.state = 'done'
            main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
            main_record.approval_remarks = self.comments
            main_record.quotation_approval_effect()
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': main_record.id,
            }
        else:
            raise ValidationError('Your are not allowed to approve quotation !!')

    def action_decline_quotation(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            # self.state = 'new'
            main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
            return {
                'name': 'Reject Quotation',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.action_reject_npsl_quotation').id,
                'target': 'new',
                'context': {
                    'quotation_id': main_record.id,
                },
            }
        else:
            raise ValidationError('Sorry something went wrong')

    def action_submit_drawing(self):
        # Calling the Main product code
        main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
        main_record.attached_drawing = self.drawing_attachment
        main_record.drawing_actual_name = self.drawing_file_name
        main_record.submit_drawing()
        self.drawing_state = 'p_approval'
        # Setting approval deadline
        main_record.drawing_submit_time = datetime.now()
        working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')], limit=1)
        time_to_consume = ((int(self.complexity) / 100) * 180) * 0.044
        drawing_approval_deadline = working_hours.plan_hours(time_to_consume, fields.Datetime.now(),
                                                             compute_leaves=True)
        if datetime.now() > main_record.drawing_deadline:
            print('Wn=ent to if')
            drawing_time_spent = working_hours.get_work_hours_count(main_record.drawing_deadline, datetime.now(),
                                                                    compute_leaves=True)
        else:
            print('went to else')
            drawing_time_spent = -working_hours.get_work_hours_count(datetime.now(), main_record.drawing_deadline,
                                                                    compute_leaves=True)
        print(drawing_time_spent)
        new_projected_date = working_hours.plan_hours(drawing_time_spent, main_record.projected_deadline,
                                                      compute_leaves=True)
        main_record.projected_deadline = new_projected_date
        main_record.drawing_approval_deadline = drawing_approval_deadline
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': main_record.id,
        }

    # -----------------------------------------Management Action On Drawing ---------------------------------------
    def action_approve_drawing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            self.drawing_state = 'p_c_approval'
            main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
            main_record.drawing_approval_remarks = self.comments
            main_record.drawing_approval_effect()

            main_record.drawing_approval_time = datetime.now()
            working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                                 limit=1)
            if datetime.now() > main_record.drawing_approval_deadline:
                drawing_approval_time_spent = working_hours.get_work_hours_count(main_record.drawing_approval_deadline,
                                                                                 datetime.now(),
                                                                                 compute_leaves=True)
            else:
                drawing_approval_time_spent = -working_hours.get_work_hours_count(datetime.now(),
                                                                                 main_record.drawing_approval_deadline,
                                                                                 compute_leaves=True)
            new_projected_date = working_hours.plan_hours(drawing_approval_time_spent, main_record.projected_deadline,
                                                          compute_leaves=True)
            main_record.projected_deadline = new_projected_date
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': main_record.id,
            }
        else:
            raise ValidationError('You can not approve drawing')

    def action_decline_drawing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
            main_record.drawing_rejection_reason = self.comments
            main_record.drawing_rejection_effect()
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': main_record.id,
            }
        else:
            raise ValidationError('Access denied')

    # ----------------------------------------Client Action On Drawing _----------------------------------
    def action_client_approve_drawing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'sales5@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            if not self.drawing_approval_attachment:
                raise ValidationError('Please attach an approval attachment')
            self.drawing_state = 'approved'
            main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
            main_record.drawing_approval_remarks = self.comments
            main_record.drawing_approval_attachment = self.drawing_approval_attachment
            main_record.drawing_client_approval_effect()
            if main_record.down_payment:
                working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                                     limit=1)
                time_to_consume = ((int(self.complexity) / 100) * 180) * 0.556
                production_deadline = working_hours.plan_hours(time_to_consume, fields.Datetime.now(),
                                                               compute_leaves=True)
                main_record.production_deadline = production_deadline
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': main_record.id,
            }
        else:
            raise ValidationError('Only NPSL Admin can approve on behalf of the client')

    def action_client_decline_drawing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'sales5@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            if not self.drawing_approval_attachment:
                raise ValidationError('Please attach an approval attachment')
            if not self.comments:
                raise ValidationError('Please add some remarks')
            return {
                'name': 'Reason For Rejection',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.wizards',
                'view_id': self.env.ref('projects.action_reject_drawing_with_a_reason').id,
                'target': 'new',
                'context': {
                    'drawing_id': self.id,
                },
            }
        else:
            raise ValidationError('Only NPSL Admin can approve on behalf of the client')

    def action_drawing_rejection_effect(self):
        main_record = self.env['project.task'].search([('id', '=', self.parent_project.id)])
        main_record.drawing_rejection_reason = self.comments
        main_record.drawing_approval_attachment = self.drawing_approval_attachment
        main_record.rejection_reason_set = self.rejection_reason
        main_record.drawing_rejection_effect()
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': main_record.id,
        }
