from odoo import models, fields


class CertRequirements(models.Model):
    _name = "legal.certificate.requirements"
    _description = "Keep all requirements for each certificate updated"

    certificate_name = fields.Many2one('legal.certificate', required=True, string="Certificate")
    requirement = fields.Char("Requirement", required=True)
    requirement_details = fields.Char("Requirement Details", required=False)
    requirement_status = fields.Selection([('A', 'Achieved'), ('Y', 'Pending'), ('F', 'UnAchieved')],
                                          string="Requirement Status")

    def requirement_achieved(self):
        self.write({'requirement_status': 'A'})

    def requirement_unachieved(self):
        self.write({'requirement_status': 'F'})

