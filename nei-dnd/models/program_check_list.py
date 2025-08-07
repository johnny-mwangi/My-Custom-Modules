from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import timedelta, datetime


class CadProgramChecklist(models.Model):
    _name = 'cam.checklist'
    _description = 'CAM Checklist Model'
    # Top Part
    program_name = fields.Char(string='Program Name')
    parent_dnd = fields.Char(string='Parent DND')
    program_no = fields.Char(string='Program N.O')
    date_done = fields.Date(string='Date')
    created_by = fields.Char(string='Created By', readonly=True)

    # Main Part
    check_1 = fields.Boolean(string='Import the CAD files')
    check_2 = fields.Boolean(string='Verify CAD Files')
    check_3 = fields.Boolean(string='Convert DXF Files')
    check_4 = fields.Boolean(string='Compare Dimensions')
    check_5 = fields.Boolean(string='Convert radan symbols')
    check_6 = fields.Boolean(string='Check Imported geo')
    check_7 = fields.Boolean(string='Ensure surfaces')
    check_8 = fields.Boolean(string='Define material')
    check_9 = fields.Boolean(string='Ensure Material Specification')
    check_10 = fields.Boolean(string='Compare material Thickness')
    check_11 = fields.Boolean(string='Check for material thickness')
    check_12 = fields.Boolean(string='Check nested part')
    check_13 = fields.Boolean(string='When Part is 2440')
    check_14 = fields.Boolean(string='Do shearing')
    check_15 = fields.Boolean(string='Check if-not shearing space')
    check_16 = fields.Boolean(string='Maintain 5 mm')
    check_17 = fields.Boolean(string='Check for floating scap')
    check_18 = fields.Boolean(string='micro joints')
    check_19 = fields.Boolean(string='Check for tooling')
    check_20 = fields.Boolean(string='Check for correct path')
    check_21 = fields.Boolean(string='Check for double tooling')
    check_22 = fields.Boolean(string='Ensure Measurable offcuts')
    check_23 = fields.Boolean(string='Appropriate Tool')
    check_24 = fields.Boolean(string='Biggest possible size')
    check_25 = fields.Boolean(string='Check1')
    check_26 = fields.Boolean(string='Check2')
    check_27 = fields.Boolean(string='Check3')
    check_28 = fields.Boolean(string='Check4')
    check_29 = fields.Boolean(string='Check5')
    check_30 = fields.Boolean(string='Check6')
    check_31 = fields.Boolean(string='Check7')
    check_32 = fields.Boolean(string='Check8')
    check_33 = fields.Boolean(string='Check9')
    check_34 = fields.Boolean(string='Check10')
    check_35 = fields.Boolean(string='Check11')
    check_36 = fields.Boolean(string='Check12')
    check_37 = fields.Boolean(string='Check13')
    check_38 = fields.Boolean(string='Check14')
    check_39 = fields.Boolean(string='Check15')
    check_40 = fields.Boolean(string='Check16')
    check_41 = fields.Boolean(string='Check17')
    check_42 = fields.Boolean(string='Check18')
    check_43 = fields.Boolean(string='Check19')
    check_44 = fields.Boolean(string='Check20')
    check_45 = fields.Boolean(string='Check21')
    check_46 = fields.Boolean(string='Check22')
    check_47 = fields.Boolean(string='Check23')
    check_48 = fields.Boolean(string='Check24')
    check_49 = fields.Boolean(string='Check25')
    check_50 = fields.Boolean(string='Check')
    check_51 = fields.Boolean(string='Check26')
    check_52 = fields.Boolean(string='Check27')
    check_53 = fields.Boolean(string='Check28')
    state = fields.Selection([('new', 'New'), ('done', 'Done')], default='new', string='State')

    def action_confirm_check(self):
        self.state = 'done'
        item = self.env['dnd.main'].search([('dnd_no', '=', self.parent_dnd)], limit=1)
        if item.drawing_state == 'uploaded':
            item.state = 'cad_approval'
            item.cam_done = True
            item.program_checklist_effect_on_deadlines()
            item.cad_cam_approval_email()
        else:
            item.cam_done = True
        return {
            'name': 'D&D Home',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dnd.main',
            'res_id': item.id,
        }
