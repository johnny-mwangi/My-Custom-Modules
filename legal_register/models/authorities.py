from odoo import models, fields


class Authorities(models.Model):
    _name = "legal.authority"
    _description = "Keeps a list of all authorities"
    _rec_name = 'authority_name'

    authority_name = fields.Char('Authority', required=True, help='Full authority name')
    authority_name_short_name = fields.Char('Authority Initials', required=True, help='Authority initials')
    authority_details = fields.Text('Authority Details')
    authority_image = fields.Image(widget='image')
    authority_certificate_ids = fields.One2many('legal.certificate', 'authority_name', invisible=False)

    def name_get(self):
        my_authority_visible_name = []
        for rec in self:
            name = f'{rec.authority_name_short_name} : {rec.authority_name}'
            my_authority_visible_name.append((rec.id, name))
        return my_authority_visible_name


