from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class ProjectManagementTransientModel(models.TransientModel):
    _name = "project.wizards"
    _description = 'Project Wizard Model'

    assigned_to = fields.Many2one('hr.employee', string='Assigned To')
    pin = fields.Char(string='ID Number')
    load_list = fields.Binary(string='Load List')
    analyzer_report = fields.Binary(string='Analyzer Report')
    quotation_attachment = fields.Binary(string='Quotation Attachment')
    drawing_attachment = fields.Binary(string='Drawing Attachment')
    approval_comments = fields.Text(string='Comments')
    information_details = fields.Text(string='Information Request Details')
    testing_approval_attachment = fields.Binary(string='Testing Approval Attachment',
                                                help="Proof of client approval")
    as_built_drawing = fields.Binary(string='As Built Drawing', readonly=True)
    rejection_reason = fields.Selection([('scope_change', 'Change In Scope'),
                                         ('drawing_improvement', 'Drawing Improvement')], string='Rejection Reason')
    escalation_reason = fields.Text(string='Escalation Justification', readonly=False)
    escalation_date = fields.Datetime(steing='Expected Deadline', readonly=False)
    point_of_improvement = fields.Text(string='Client Remarks')

    # as_built_drawing = fields.Binary(string='As Built Drawing', readonly=True)

    # ------------------------Action grab task if we go the employee way -----------------------------------------
    def action_assign_task(self):
        if self.pin == self.assigned_to.identification_id:
            next_stage = self.env['project.task.type'].search([('name', '=', 'Survey')])
            item_id = self.env.context.get('task_id')
            item = self.env['project.task'].browse(item_id)
            item.assigned_to = self.assigned_to
            item.stage_id = next_stage.id
            item.solar_status = 'survey'
        else:
            raise ValidationError('Sorry invalid ID Number!!')

    # ---------------------action submit survey once it is done and set the time taken -----------------
    def action_confirm_survey(self):
        if self.load_list and self.analyzer_report:
            next_stage = self.env['project.task.type'].search([('name', '=', 'Quotation'), ('sequence', '=', 3)])
            item_id = self.env.context.get('task_id')
            item = self.env['project.task'].browse(item_id)
            item.load_list = self.load_list
            item.analyzer_report = self.analyzer_report
            item.stage_id = next_stage.id
            item.solar_status = 'quotation'
            item.survey_state = None
            item.end_survey = datetime.now()
            item.survey_time = (item.end_survey - item.start_survey).total_seconds() / 3600.0
        else:
            raise ValidationError('Both attachments are required')

    # ------------------action submit quotation ----------------------------------------------------------------
    def action_submit_quotation(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Proposition')])
        item_id = self.env.context.get('task_id')
        item = self.env['project.task'].browse(item_id)
        item.quotation_attachment = self.quotation_attachment
        item.stage_id = next_stage.id
        item.solar_status = 'proposition'
        item.action_send_quotation_email()

    # ------------------- action project verification ---------------------------------------------------------
    # Approval
    def action_approve_project(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Completed')])
        item_id = self.env.context.get('task_id')
        item = self.env['project.task'].browse(item_id)
        item.approval_comments = self.approval_comments
        item.stage_id = next_stage.id
        item.solar_status = 'complete'
        item.finish_project_email()

    # Rejection
    def action_reject_project(self):
        print(self.approval_comments)
        print('We will have to know what happens')

    def finance_approval(self):
        item_id = self.env.context.get('task_id')
        item = self.env['project.task'].browse(item_id)
        item.finance_approval = 'approved'
        item.finance_comment = self.approval_comments
        item.finance_approval_time = datetime.now()
        item.send_approve_email()

    def action_finance_reject_project(self):
        item_id = self.env.context.get('task_id')
        item = self.env['project.task'].browse(item_id)
        item.finance_comment = self.approval_comments
        item.send_followup_email()

    def action_start_project(self):
        if self.drawing_attachment:
            item_id = self.env.context.get('task_id')
            item = self.env['project.task'].browse(item_id)
            item.drawing_attachment = self.drawing_attachment
            item.action_start_project_pro()

    # ---------------------------------------------------------------------------------------------------------------
    # --------------------------------------------NPSL Project------------------------------------------------------
    # -----------------------------------------------------------------------------------------------------------------

    # -------------------------------------------------Reject Quotation --------------------------------------------
    def action_reject_npsl_quotation(self):
        item_id = self.env.context.get('quotation_id')
        item = self.env['project.task'].browse(item_id)
        item.rejection_reason = self.approval_comments
        item.quotation_rejection_effect()
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': item.id,
        }

    # ------------------------------------------Requesting For More Information ---------------------------------
    def action_submit_information_request(self):
        item_id = self.env.context.get('information_id')
        item = self.env['project.task'].browse(item_id)
        item.information_details = self.information_details
        item.sent_the_information_request()
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': item.id,
        }

    # ---------------------------------------- Approving Testing ---------------------------------------------------
    def action_mark_as_done(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'sales5@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            if not self.testing_approval_attachment:
                raise ValidationError('Please attach an approval attachment')
            item_id = self.env.context.get('testing_id')
            item = self.env['project.task'].browse(item_id)
            item.testing_comments = self.approval_comments
            item.testing_approval_attachment = self.testing_approval_attachment
            item.action_mark_project_as_done()
            working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                                 limit=1)
            time_to_consume = ((item.complexity_integer / 100) * 180) * 0.1778
            as_built_deadline = working_hours.plan_hours(time_to_consume, fields.Datetime.now(),
                                                         compute_leaves=True)
            if datetime.now() > item.production_deadline:
                production_time_spent = working_hours.get_work_hours_count(
                    item.production_deadline,
                    datetime.now(),
                    compute_leaves=True)
            else:
                production_time_spent = -working_hours.get_work_hours_count(datetime.now(),
                                                                           item.production_deadline,
                                                                           compute_leaves=True)
            new_projected_date = working_hours.plan_hours(production_time_spent, item.projected_deadline,
                                                          compute_leaves=True)
            item.projected_deadline = new_projected_date

            item.as_built_deadline = as_built_deadline
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': item.id,
            }
        else:
            raise ValidationError('Only NPSL admin can approve on behalf of the client')

    # -------------------------------------Reject Testing -----------------------------------------------------------
    def action_reject_project_testing(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'sales5@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            if not self.testing_approval_attachment:
                raise ValidationError('Please attach an approval attachment')
            item_id = self.env.context.get('testing_id')
            item = self.env['project.task'].browse(item_id)
            item.testing_comments = self.approval_comments
            item.testing_approval_attachment = self.testing_approval_attachment
            item.project_testing_rejected()
            return {
                'name': 'Projects',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'project.task',
                'res_id': item.id,
            }
        else:
            raise ValidationError('Only NPSL admin can reject on behalf of the client')


    def action_confirm_drawing_rejection(self):
        item_id = self.env.context.get('drawing_id')
        item = self.env['n_power.quotation'].browse(item_id)
        item.rejection_reason = self.rejection_reason
        item.action_drawing_rejection_effect()
        main_record = self.env['project.task'].search([('id', '=', item.parent_project.id)])
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': main_record.id,
        }

    def approve_as_drawing(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'Complete')])
        item_id = self.env.context.get('as_id')
        item = self.env['project.task'].browse(item_id)
        item.stage_id = next_stage.id
        item.sent_as_built_drawing_to_client()
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': item.id,
        }

    def action_reject_as_drawing(self):
        next_stage = self.env['project.task.type'].search([('name', '=', 'As Built Drawing')])
        item_id = self.env.context.get('as_id')
        item = self.env['project.task'].browse(item_id)
        item.stage_id = next_stage.id
        item.as_built_rejected()
        return {
            'name': 'Projects',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'project.task',
            'res_id': item.id,
        }

    def action_submit_escalation_request(self):
        if self.escalation_reason and self.escalation_date:
            item_id = self.env.context.get('escalation_id')
            item = self.env['project.task'].browse(item_id)
            item.escalation_requested = True
            item.escalation_reason = self.escalation_reason
            item.escalation_date = self.escalation_date
            item.request_stage = item.stage_id.name
            item.send_escalation_request()
        else:
            raise ValidationError('Please fill in all the details!!')

    def approve_the_escalation_request(self):
        item_id = self.env.context.get('escalation_id')
        item = self.env['project.task'].browse(item_id)
        item.escalation_requested = False
        item.action_escalation_approval_effect()

    def reject_escalation_request(self):
        item_id = self.env.context.get('escalation_id')
        item = self.env['project.task'].browse(item_id)
        item.escalation_requested = False
        item.action_escalation_request_rejection()

    def action_confirm_improvement_request(self):
        item_id = self.env.context.get('improvement_id')
        item = self.env['project.task'].browse(item_id)
        quotation_record = self.env['n_power.quotation'].search([('parent_project', '=', item.id)])
        quotation_record.state = 'new'
        if not self.point_of_improvement:
            raise ValidationError('Please add some remarks')
        item.point_of_improvement = self.point_of_improvement
        item.send_improvement_notice()

