from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError

class MarkingAsLost(models.TransientModel):
    _inherit = 'crm.lead.lost'

    def confirm_lost_button(self):
        # Marking Project as lost
        item = self.env['crm.lead'].search([('id', '=', self.lead_ids.id)])
        if item.is_project and item.project_name == 'NPSL Projects':
            stage = self.env['project.task.type'].search([('name', '=', 'Terminated')])
            item_created = self.env['project.task'].search([('project_id', '=', item.project_type.id),
                                                            ('crm_ids', '=', item.id)])
            if item_created:
                item_created.stage_id = stage.id
                template = self.env.ref('projects.mail_template_for_crm_inheritance_lost')
                email_body = f'Dear NPSL Team,<br>' \
                             f'We regret to inform you that the {item.name} project, requested by ' \
                             f'{item.partner_id.name}, has been lost.<br>' \
                             f'Lost Reason: {item.lost_reason_id.name}' \
                             f'Click the link below to view the project details:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Project</a>'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'panelest1@neiltd.com',  # Email to solar team
                    'email_cc': ','.join(['npsladmin@neiltd.com', self.env.user.login]),
                    'subject': f'{item.name} Project Lost',
                    'body_html': email_body
                })
                template.send_mail(item.id, force_send=True)
        elif item.is_project and item.project_name == 'Solar Projects':
            stage = self.env['project.task.type'].search([('name', '=', 'Lost')])
            item_created = self.env['project.task'].search([('project_id', '=', item.project_type.id),
                                                            ('crm_ids', '=', item.id)])
            if item_created:
                item_created.stage_id = stage.id
                item_created.solar_status = 'lost'
                for each in item_created.user_ids:
                    template = self.env.ref('projects.mail_template_for_crm_inheritance_lost')
                    email_body = f'Dear Solar Team,<br>' \
                                 f'We regret to inform you that the {item.name} project, located at ' \
                                 f'{item.location}, has been lost.<br>' \
                                 f'Click the link below to view the project details:<br>' \
                                 f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">' \
                                 f'View Project</a>'

                    template.write({
                        'email_from': 'info@neiltd.com',
                        'email_to': each.login,  # Email to solar team
                        'email_cc': 'alpesh@neiltd.com, mayur@neiltd.com',
                        'subject': f'{item.name} Project Lost',
                        'body_html': email_body
                    })

                    template.send_mail(item.id, force_send=True)
        self.action_lost_reason_apply()
        print('Executing my code')




class ProjectInQuirery(models.Model):
    _inherit = 'crm.lead'

    is_project = fields.Boolean(string='Project')
    project_type = fields.Many2one('project.project', string='Project Type')
    location = fields.Char(string='Location')
    mounting_type = fields.Selection([('Flat', 'Flat'), ('Angled', 'Angled'), ('Roof Tile', 'Roof Tile'),
                                      ('Corrugated Iren Sheets', 'Corrugated Iren Sheets'), ('Concrete', 'Concrete'),
                                      ('Waterproofing', 'Waterproofing'), ('Load Bearing', 'Load Bearing')],
                                     string='Type Of Mounting')
    solar_system = fields.Selection([('Grid Tie', 'Grid Tie'), ('Hybrid', 'Hybrid'), ('Off Grid', 'Off Grid'),
                                     ('Battery Back Up', 'Battery Back Up')], string='Type of Solar System')
    system_phase = fields.Selection([('Single Phase', 'Single Phase'), ('Three Phase', 'Three Phase')],
                                    string='System Phase')
    electricity_bill = fields.Binary(string='Electricity Bill')
    quotation_deadline = fields.Date(string='Quotation Deadline')
    email_tow = fields.Char(string='Email 2')
    email_three = fields.Char(string='Email 3')
    other_attachment = fields.Many2many('ir.attachment', string='Other Documents')

    # -----------------------------------------------------------------------------------------------------------------
    # --------------------------------- NPower Fields----------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------
    drawing_attachment = fields.Binary(string='Drawing')
    boq = fields.Binary(string='B.O.Q')
    load_schedule = fields.Binary(string='Load Schedule')
    project_name = fields.Char(string='Project Name', related='project_type.name')

    # @api.depends('partner_id')
    # @api.onchange('partner_id')
    # def update_email_field(self):
    #     if self.email_from:
    #         self.email_check = True
    #     else:
    #         self.email_check = False

    # ---------------------------Creating A Record In Inquiry---------------------------------------
    def action_create_project(self):
        if self.is_project and self.project_name == 'Solar Projects':
            stage = self.env['project.task.type'].search([('name', '=', 'Inquiry')])
            item_created = self.env['project.task'].search([('crm_ids', '=', self.id)])
            if not item_created:
                print('executing')
                # if solar
                project_id = self.env['project.task'].create({
                    'project_id': self.project_type.id,
                    'location': self.location,
                    'mounting_type': self.mounting_type,
                    'solar_system': self.solar_system,
                    'system_phase': self.system_phase,
                    'electricity_bill': self.electricity_bill,
                    'quotation_deadline': self.quotation_deadline,
                    'stage_id': stage.id,
                    'sales_person': self.env.user.id,
                    'name': self.name,
                    'crm_ids': self.id,
                    'user_ids': None,
                })
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = f'Dear Solar Team,<br>' \
                             f'Please be informed that a new solar project inquiry has been raised by ' \
                             f'{self.env.user.name}. The project is located at {self.location}.<br>' \
                             f'Click the link below to view the project request:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={project_id.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Project</a>'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'sales@neiltd.com',  # Email to solar team
                    'email_cc': 'alpesh@neiltd.com, mayur@neiltd.com',
                    'subject': 'Solar Project Request',
                    'body_html': email_body
                })

                template.send_mail(self.id, force_send=True)

            else:
                print('Already created')
        elif self.is_project and self.project_name == 'NPSL Projects':
            stage = self.env['project.task.type'].search([('name', '=', 'Quotation')])
            item_created = self.env['project.task'].search([('crm_ids', '=', self.id)])
            if not item_created:
                print('executing')
                # if NPSL
                project_id = self.env['project.task'].create({
                    'project_id': self.project_type.id,
                    'stage_id': stage.id,
                    'npsl_drawing_attachment': self.drawing_attachment,
                    'boq': self.boq,
                    'other_attachment': self.other_attachment,
                    'load_schedule': self.load_schedule,
                    'crm_ids': self.id,
                    'name': self.name,
                    'user_ids': None,
                    'request_time': datetime.now(),
                    'sales_person': self.user_id.id,
                })
                project_id.project_number = self.env['ir.sequence'].next_by_code('npsl.project')
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = f'Dear NPSL Team,<br>' \
                             f'Please be informed that a new NPSL project RE:{project_id.project_number}  inquiry ' \
                             f'{self.name} for {self.partner_id.name}' \
                             f' has been raised by ' \
                             f'{self.env.user.name}.<br>' \
                             f'Click the link below to view the project request:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={project_id.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Project</a>'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'panelest1@neiltd.com',  # Email to solar team
                    'email_cc': ','.join(['npsladmin@neiltd.com', self.env.user.login]),
                    'subject': 'NPSL Project Request',
                    'body_html': email_body
                })

                template.send_mail(self.id, force_send=True)

            else:
                print('Already created')
        else:
            pass

    # -------------------------Mark as Worn -----------------------------------------------------------------
    def action_set_won_rainbowman(self):
        res = super(ProjectInQuirery, self).action_set_won_rainbowman()
        if self.is_project and self.project_name == 'Solar Projects':
            item_created = self.env['project.task'].search([('project_id', '=', self.project_type.id),
                                                            ('crm_ids', '=', self.id)])
            if item_created:
                next_stage = self.env['project.task.type'].search([('name', '=', 'Project Start')])
                item_created.stage_id = next_stage.id
                item_created.solar_status = 'start'
                # Email To Finance Team
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = f'Dear Finance Team,<br>' \
                             f'We are pleased to inform you that the {self.name} project, located at ' \
                             f'{self.location}, has been won.<br>' \
                             f'The project is waiting your approval.<br>' \
                             f'Click the link below to view the project details:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Project</a>'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'accounts03@neiltd.com, accounts04@neiltd.com, accounts02@neiltd.com',
                    'email_cc': '',
                    'subject': f'{self.name} Project Won',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)
                # Drawing Request email
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = f'Please prepare drawing for a {self.name} solar project, ' \
                             f'located at ' \
                             f'{self.location}.<br>' \
                             f'Click the link below to view the project details:<br>' \
                             f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">' \
                             f'View Project</a>'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'npslprod1@neiltd.com',
                    'email_cc': '',
                    'subject': f'{self.name} Drawing ',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)
                # Email to solar team
                for each in item_created.user_ids:
                    template = self.env.ref('projects.mail_template_for_crm_inheritance')
                    email_body = f'Dear Solar Team,<br>' \
                                 f'We are pleased to inform you that the {self.name} project, located at ' \
                                 f'{self.location}, has been won.<br>' \
                                 f'You may now proceed with the project execution ' \
                                 f'once approved by the finance department.<br>' \
                                 f'Click the link below to view the project details:<br>' \
                                 f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">' \
                                 f'View Project</a>'

                    template.write({
                        'email_from': 'info@neiltd.com',
                        'email_to': each.login,  # Email to solar team
                        'email_cc': 'alpesh@neiltd.com, mayur@neiltd.com, niraj@neiltd.com',
                        'subject': f'{self.name} Project Won',
                        'body_html': email_body
                    })

                    template.send_mail(self.id, force_send=True)
        elif self.is_project and self.project_name == 'NPSL Projects':
            item_created = self.env['project.task'].search([('project_id', '=', self.project_type.id),
                                                            ('crm_ids', '=', self.id)])
            if item_created:
                next_stage = self.env['project.task.type'].search([('name', '=', 'Pending Drawing')])
                item_created.stage_id = next_stage.id
                item_created.quotation_win_time = datetime.now()
                item_created.down_payment = False
                working_hours = self.env['resource.calendar'].search([('name', '=', 'Standard 45 hours/week-POWER')],
                                                                     limit=1)
                # Updating the deadline
                hours_to_consume = item_created.complexity_integer * 1.8

                date_deadline = working_hours.plan_hours(hours_to_consume, fields.Datetime.now(), compute_leaves=True)
                complexity_x_hours = ((item_created.complexity_integer/100) * 180) * 0.178
                drawing_deadline = working_hours.plan_hours(complexity_x_hours, fields.Datetime.now(),
                                                            compute_leaves=True)
                # Drawing Deadline
                item_created.drawing_deadline = drawing_deadline

                # Drawing Approval Deadline
                complexity_for_drawing = ((item_created.complexity_integer/100) * 180) * 0.044
                drawing_approval_deadline = working_hours.plan_hours(complexity_for_drawing,
                                                                     item_created.drawing_deadline,
                                                                     compute_leaves=True)

                item_created.drawing_approval_deadline = drawing_approval_deadline
                item_created.date_deadline = date_deadline
                item_created.projected_deadline = date_deadline
                # Project Deadline
                complexity_for_production = ((item_created.complexity_integer/100) * 180) * 0.556
                production_deadline = working_hours.plan_hours(complexity_for_production,
                                                               item_created.drawing_approval_deadline,
                                                               compute_leaves=True)

                item_created.production_deadline = production_deadline

                # As Built Drawing Deadline
                complexity_for__as_drawing = ((item_created.complexity_integer/100) * 180) * 0.178
                production_deadline = working_hours.plan_hours(complexity_for__as_drawing,
                                                               item_created.production_deadline,
                                                               compute_leaves=True)

                item_created.as_built_deadline = production_deadline

                # As built_approval_deadline
                complexity_for__as_drawing_approval = ((item_created.complexity_integer/100) * 180) * 0.044
                as_built_approval_deadline = working_hours.plan_hours(complexity_for__as_drawing_approval,
                                                                      item_created.as_built_deadline,
                                                                      compute_leaves=True)

                item_created.as_built_approval_deadline = as_built_approval_deadline
                # Email To Finance Team
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = (
                    f'Dear Finance Team,<br><br>'
                    f'We are pleased to inform you that the <strong>{self.name}</strong> NPSL project'
                    f'(Re: {item_created.project_number}), '
                    f'for <strong>{self.partner_id.name}</strong>, has been won.<br><br>'
                    f'Please confirm if down payment has been made by the client for the project to proceed.<br><br>'
                    f'Click the link below to view the project details:<br>'
                    f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">'
                    f'View Project</a><br>'
                )

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'accounts03@neiltd.com, accounts04@neiltd.com, accounts02@neiltd.com',
                    'email_cc': '',
                    'subject': f'{self.name} NPSL Project Won',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)
                # Drawing Request email
                template = self.env.ref('projects.mail_template_for_crm_inheritance')
                email_body = (
                    f'Dear Team,<br><br>'
                    f'The <strong>{self.name}</strong> NPSL project  '
                    f'requested by <strong>{self.partner_id.name}</strong>has been won, '
                    f'you are kindly requested to prepare drawing.<br><br>'
                    f'Please click the link below to review the project details:<br>'
                    f'<a href="https://odoo.neiltd.com/web#id={item_created.id}&amp;view_type=form&amp;model=project.task">'
                    f'View Project</a><br>'
                )

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'npslprod1@neiltd.com',
                    'email_cc': '',
                    'subject': f'{self.name} NPSL Drawing Request',
                    'body_html': email_body
                })
                template.send_mail(self.id, force_send=True)
        else:
            return res

    def action_remind_client_of_confirmation(self):
        if self.is_project and self.project_name == 'NPSL Projects':
            item_created = self.env['project.task'].search([('project_id', '=', self.project_type.id),
                                                            ('crm_ids', '=', self.id)])
            item_created.client_reminder_email()
