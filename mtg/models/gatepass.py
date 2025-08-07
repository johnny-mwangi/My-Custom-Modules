from odoo.exceptions import ValidationError

from odoo import api, fields, models, http


class GatePass(models.Model):
    _name = "gate.pass"
    _description = 'Material Gate Pass Record'
    _rec_name = 'Req'

    VehicleNumber = fields.Char(string="Vehicle Number")
    GatePassDate = fields.Date(string="Date", required=False, default=lambda self: fields.Date.today())
    Name = fields.Char(string="Recipient Name", required=True)
    Id_No = fields.Char(string="ID Number", required=True)
    Reason = fields.Text(string="Comments")
    phone_no = fields.Char('Phone Number')
    invoice = fields.Many2one('account.move', string='Invoice No')
    lpo = fields.Many2one('purchase.order', string='LPO')
    lang = fields.Char(string='English (US)')
    Req = fields.Many2one('hr.employee', string='Requester', required=True)
    Dept = fields.Many2one('res.users', string="To Be Authorized By", required=True)
    repeating_item_ids = fields.One2many('materials.repeating_items', 'gate_pass_id', string='Material Items')
    status = fields.Selection([
        ('draft', 'New'),
        ('req', 'Pending Approval'),
        ('Reject', 'Rejected'),
        ('sec', 'Approved By HOD'),
        ('open', 'Open'),
        ('closed', 'Closed'),
        ('check', 'Fully Approved')
    ], string='Status', default='draft')
    state = fields.Selection(
        [('new', 'New'), ('Pending Authorization', 'Pending Approval'), ('hod', 'Pending check'),
         ('Approved', 'Approved'),
         ('Rejected', 'Rejected')], string="stating", default='new')

    def action_change_status(self):
        if self.env.user.id == self.Dept.id:
            for record in self:
                req_count = self.env['materials.repeating_items'].search(
                    [('gate_pass_id', '=', self.id)])
                print(req_count)
                if req_count:
                    record.update({'status': 'sec'})
                    record.update({'state': 'hod'})
                else:
                    raise ValidationError('The material list is empty!!')
        else:
            raise ValidationError('Only the selected person to authorize'
                                  ' this request has the authority to approve or reject it.')

    def action_reject_status(self):
        if self.env.user.id == self.Dept.id:
            for record in self:
                record.update({'status': 'Reject'})
                record.update({'state': 'Rejected'})
        else:
            raise ValidationError('Only the selected person to authorize'
                                  ' this request has the authority to approve or reject it.')

    @api.depends('repeating_item_ids.Returnable')
    def gate_pass_return(self):
        if self.env.user.id == self.Dept.id:
            for record in self:
                record.update({'state': 'Approved'})
            for gate_pass in self:
                if any(item.Returnable == 'Returnable' for item in gate_pass.repeating_item_ids):
                    gate_pass.status = 'open'
                    raise ValidationError('Please ensure that all materials are returned before approving')
                else:
                    gate_pass.status = 'closed'
        else:
            raise ValidationError('Only the selected person to authorize this request can approve Return!!')

    def gate_pass_approval(self):
        req_count = self.env['materials.repeating_items'].search(
            [('gate_pass_id', '=', self.id)])
        print(req_count)
        if req_count:
            template_id = self.env.ref('mtg.mail_template_approval')
            print("Sending Mail")
            template = self.env['mail.template'].browse(template_id)
            template_id.send_mail(self.id, force_send=True)
            self.status = 'req'
            self.state = 'Pending Authorization'
        else:
            raise ValidationError('The material list is empty!!')

    def check_gate_pass(self):
        test_view = self.env.ref('mtg.view_material_security_pin')
        return {
            'type': 'ir.actions.act_window',
            'name': 'Security PIN',
            'res_model': 'security.pin',
            'view_mode': 'form',
            'target': 'new',
            'view_id': test_view.id,
            'context': {
                'gate_pass_id': self.id,  # Pass the current record's ID to the wizard
            },
        }

    def unlink(self):
        # Check for a condition that prevents deletion
        for record in self:
            if record.condition_to_prevent_deletion:
                raise ValidationError("This record cannot be deleted.")
        return super('gate.pass', self).unlink()



class GatePassLocky(models.Model):
    _name = "gate.passloc"
    _description = 'My Transfer Trial'

    Requester = fields.Char(string="Requester", required=True)
    AuthorizedBy = fields.Char(string="Authorized By", required=True)
    CheckedBy = fields.Char(string="Checked By", required=True)
    Name = fields.Char(string="Name", required=True)
    Company = fields.Char(string="Company", required=True)
    GatePassDate = fields.Char(string="Date", required=True)
    VehicleNumber = fields.Char(string="Vehicle Number")
    Reason = fields.Char(string="Reason")
    repeating_item_ids = fields.One2many('materials.repeating_items', 'gate_pass_id', string='Material Items')
    status = fields.Selection([
        ('draft', 'Pending Approval'),
        ('Approved', 'Approved'),
        ('Reject', 'Rejected'),
        ('RejCheck', 'Rejected'),
        ('check', 'Allowed')
    ], string='Status', default='draft')


source_location_id = fields.Many2one('gate.pass', string='Source Location')
destination_location_id = fields.Many2one('stock.picking', string='Destination Location')
quantity = fields.Float(string='Quantity')
