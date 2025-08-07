from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import timedelta
from datetime import datetime, date, timedelta


class DndApprovalModel(models.TransientModel):
    _name = 'approval'
    _description = 'DND Process Approval'

    # -----------approval fields.-------------
    pin = fields.Char('Enter Your ID Number')
    # Three D
    three = fields.Text('3D Model Approval Comments')

    # 3D Image
    image_approval = fields.Text('Image Approval Comments')

    # cam/cad
    cam_approval = fields.Text('CAM Approval Comments')
    # prototype Approval
    prototype_approve = fields.Text('Prototype Approval Comments')
    point_failed = fields.Selection([('3d', '3D Model'),
                                     ('cam', 'CAM'),
                                     ('punching', 'Punching'),
                                     ('shearing', 'Shearing'),
                                     ('spot', 'Sport_welding'),
                                     ('bending', 'Bending'),
                                     ('mig', 'Mig Welding'),
                                     ('powder', 'Powder Coating')], string='Point(s) Of Failure')

    # Cad/cam mass
    approval_comments = fields.Text(string='Approval Comments')
    reject_reason = fields.Selection([('improvement', 'Need some Improvement'), ('rework', 'Rework')],
                                     string='Reject Reason')
    reason = fields.Selection([('cost_high', 'High Cost'), ('not_interested', 'Not Interested')],
                              string='Costing rejection Reason')
    # Escalation Request and input request
    input_remarks = fields.Text(string='Remarks')
    escalation_remarks = fields.Text(string='Justification of Escalation')
    delay_reason = fields.Text(string='Delay Reason')
    escalation_time_request = fields.Datetime(string='Set Deadline')

    # Approve escalation
    escalation_comments = fields.Text(string='Remarks')
    budget_approval_comments = fields.Text(string='Approval Comments')
    budget_costing = fields.Binary(string='Budgetary Document')
    budget_attachment = fields.Binary(string='Client Approval Attachment')

    # -----------------------------------On approval of budgetary costing-------------------------------------
    def action_approve_budget(self):
        main_id = self.env.context['budget_id']
        main_record = self.env['dnd.main'].browse(main_id)
        main_record.budget_approval_comments = self.budget_approval_comments
        main_record.state = 'client_bdgt_approval'
        for activity in main_record:
            deadline_log = {
                'dnd_number': activity.dnd_no,
                'deadline': activity.budgetary_approval_deadline,
                'submit_time': datetime.now(),
                'state': 'costing_approval',
            }
            deadline_logged = self.env['activity.log'].create(deadline_log)
            deadline_logged.calculate_delay_time()
        main_record.approval_delay = (datetime.now() - main_record.input_time).total_seconds() / 3600.0
        main_record.time_adjustment_on_costing_approval()
        main_record.management_approve_budgetary_effect()

    # -------------------------------------- On reject of the -------------------------------------------------
    def action_reject_budget(self):
        main_id = self.env.context['budget_id']
        main_record = self.env['dnd.main'].browse(main_id)
        main_record.budget_approval_comments = self.budget_approval_comments
        for activity in main_record:
            deadline_log = {
                'dnd_number': activity.dnd_no,
                'deadline': activity.budgetary_approval_deadline,
                'submit_time': datetime.now(),
                'state': 'costing_approval',
            }
            deadline_logged = self.env['activity.log'].create(deadline_log)
            deadline_logged.calculate_delay_time()
        main_record.state = 'inputs'
        dnd_input = self.env['dnd.inputs'].search([('parent_dnd', '=', main_record.dnd_no)], limit=1)
        dnd_input.state = 'new'
        main_record.reject_budgetary_costing()

    # ------------------------------------ Client Approval Budgetary Costing Effect -------------------------------
    def action_client_approve_budget(self):
        if self.budget_attachment:
            main_id = self.env.context['budget_id']
            main_record = self.env['dnd.main'].browse(main_id)
            main_record.state = 'assign_task'
            main_record.budget_approval_attachment = self.budget_attachment
            main_record.client_budgetary_comments = self.budget_approval_comments
            main_record.budget_approval_time = datetime.now()
            main_record.three_d_task_email()
        else:
            raise ValidationError('Please client approval attachment')

    def approve_escalation_request(self):
        main_id = self.env.context['dnd_id']
        main_record = self.env['dnd.main'].browse(main_id)
        main_record.escalation_comments = self.escalation_comments
        main_record.action_approve_escalation_effect()

    def reject_escalation_request(self):
        main_id = self.env.context['dnd_id']
        main_record = self.env['dnd.main'].browse(main_id)
        main_record.escalation_comments = self.escalation_comments
        main_record.escalation_rejection_effect()

    # Request for inputs
    def action_input_request(self):
        main_id = self.env.context['input_ids']
        main_record = self.env['dnd.main'].browse(main_id)
        if datetime.now() > main_record.input_deadline and not self.delay_reason:
            raise ValidationError('please indicate reason for delay')
        main_record.input_remarks = self.input_remarks
        main_record.state = 'new'
        main_record.delay_reason = self.delay_reason
        main_record.action_send_input_request()

    def action_submit_escalation_request(self):
        if self.escalation_time_request and self.escalation_remarks:
            main_id = self.env.context['input_ids']
            main_record = self.env['dnd.main'].browse(main_id)
            main_record.escalation_time_request = self.escalation_time_request
            main_record.escalation_remarks = self.escalation_remarks
            main_record.action_send_escalation_request_email()
        else:
            raise ValidationError('Make sure to fill in justification of request and the deadline')

    # ------------3D Approval / Rejection-----------------------------------------------------------
    def approve_3d_model_btn(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['dnd.stages'].browse(threed_id)
        three_d.approval_comments = self.three
        three_d.state = 'approved'
        print('try calling')

        three_d.approval_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_3d_model_btn(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['dnd.stages'].browse(threed_id)
        three_d.approval_comments = self.three
        three_d.reject_reason = self.reject_reason
        three_d.reject_email()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    # ------------------3D Image Approval / Reject -------------------------------
    def approve_3d_image_btn(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['three.image'].browse(threed_id)
        three_d.approval_comments = self.image_approval
        three_d.state = 'approved'
        three_d.image_approval_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_image_model_btn(self):
        for doc_change in self:
            threed_id = self.env.context.get('approval_id')
            doc_vals = {
                'parent_id': threed_id,
                'comments': doc_change.image_approval,
            }
            new_change_request = self.env['rejection.reason'].create(doc_vals)
            self.ensure_one()
            return {
                'name': 'Rejection Reason',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'rejection.reason',
                'res_id': new_change_request.id,
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.image_reject_reason').id,
            }

    # Effect of rejecting
    def cation_reject_effect(self):
        threed_id = self.env.context.get('reject_id')
        three_d = self.env['three.image'].browse(threed_id)
        # three_d.approval_comments = self.three
        three_d.rejection_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    # ---------------CAM CAD -------------------------------------------------------------------
    def verify_cam_dad(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['cad.cam'].browse(threed_id)
        three_d.approval_comments = self.cam_approval
        three_d.state = 'approved'
        three_d.cam_card_approval_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_cam_cad(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['cad.cam'].browse(threed_id)
        three_d.approval_comments = self.cam_approval
        three_d.reject_cam_cad_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        home.cam_done = False
        home.cam_drawing_rejected = True
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    # ----------------------------------------reject drawing ----------------------------------
    def reject_drawing(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['cad.cam'].browse(threed_id)
        three_d.state = 'submit'
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        home.state = 'cad_in'
        home.drawing_state = 'upload'
        home.drawing_rejection = self.cam_approval
        home.drawing_rejected()
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_both_drawing_and_cam(self):
        self.reject_drawing()
        self.reject_cam_cad()

    # ---------------Prototype-------------------------------------------------------------------
    def approve_prototype(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['prototype'].browse(threed_id)
        three_d.approval_comments = self.prototype_approve
        three_d.state = 'approved'
        three_d.prototype_approval_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        home.available_cad_cam_mass_task()
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_prototype(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['prototype'].browse(threed_id)
        three_d.approval_comments = self.prototype_approve
        three_d.reject_reason = self.reject_reason
        three_d.prototype_rejection_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def confirm_the_redo(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['prototype'].browse(threed_id)
        three_d.point_failed = self.point_failed
        three_d.failure_reason = self.prototype_approve
        three_d.qc_failure_thing()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def submit_comments(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['prototype'].browse(threed_id)
        three_d.qc_comments = self.prototype_approve
        three_d.qc_thing()

    # Approve Cad/cam mass production
    def approve_cad_mass(self):
        if self.approval_comments:
            threed_id = self.env.context.get('approval_id')
            three_d = self.env['cad_cam.mass'].browse(threed_id)
            login_user = self.env.context.get('user_name')
            employee = self.env['hr.employee'].search([('name', '=', login_user)])
            if employee.job_title == 'QC & QHSE COORDINATOR':
                three_d.qc_comments = self.approval_comments
                three_d.approval_effects_mass()
                home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
                return {
                    'name': 'D&D Home',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.main',
                    'res_id': home.id,
                }
            elif employee.job_title == 'DESIGN & DEVELOPMENT COORDINATOR':
                three_d.prod_comments = self.approval_comments
                three_d.approval_effects_mass()
                home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
                return {
                    'name': 'D&D Home',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'dnd.main',
                    'res_id': home.id,
                }
        else:
            raise ValidationError('You need to comment')

    def reject_cad_mass(self):
        if self.approval_comments:
            threed_id = self.env.context.get('approval_id')
            three_d = self.env['cad_cam.mass'].browse(threed_id)
            three_d.approval_comments = self.approval_comments
            three_d.reject_final_reaction()
            home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
            return {
                'name': 'D&D Home',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'dnd.main',
                'res_id': home.id,
            }
        else:
            raise ValidationError('You need to comment')

    # --------------- Costing Approval --------------------------------------------
    # -----md -------
    def approve_costing(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['costing'].browse(threed_id)
        three_d.state = 'client'
        three_d.md_comments = self.approval_comments
        three_d.costing_approval_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_costing(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['costing'].browse(threed_id)
        three_d.state = 'new'
        three_d.md_comments = self.approval_comments
        three_d.costing_rejection_md_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    # ----client -----
    def approve_costing_client(self):
        threed_id = self.env.context.get('approval_id')
        three_d = self.env['costing'].browse(threed_id)
        three_d.state = None
        three_d.client_comments = self.approval_comments
        three_d.costing_approval_client_effect()
        home = self.env['dnd.main'].search([('dnd_no', '=', three_d.parent_dnd)])
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': home.id,
        }

    def reject_costing_client(self):
        for doc_change in self:
            threed_id = self.env.context.get('approval_id')
            doc_vals = {
                'parent_id': threed_id,
                'comments': doc_change.approval_comments,
            }
            new_change_request = self.env['rejection.reason'].create(doc_vals)
            self.ensure_one()
            return {
                'name': 'Rejection Reason',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'rejection.reason',
                'res_id': new_change_request.id,
                'target': 'new',
                'view_id': self.env.ref('nei-dnd.client_rejection_reason').id,
            }

    # ------------------------------------ Client Reject Budgetary Costing Effect -------------------------------
    def action_client_reject_budget(self):
        main_id = self.env.context['budget_id']
        main_record = self.env['dnd.main'].browse(main_id)
        doc_vals = {
            'parent_id': main_record.dnd_no,
        }
        budgetary = self.env['rejection.reason'].create(doc_vals)
        self.ensure_one()
        return {
            'name': 'Rejection Reason',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'rejection.reason',
            'res_id': budgetary.id,
            'target': 'new',
            'view_id': self.env.ref('nei-dnd.budgetary_rejection_reason').id,
        }
        # main_id = self.env.context['budget_id']
        # main_record = self.env['dnd.main'].browse(main_id)
        # main_record.state = 'rejected'
        # main_record.client_budgetary_comments = self.budget_approval_comments
        # Send an approval email. for DND Pending assign

    def reject_costing_effect(self):
        print(self.id)

