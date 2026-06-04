from odoo import models, fields

class LpmsLink(models.Model):
    _name = 'lpms.link'
    _description = 'LPMS Useful Links'
    _order = 'sequence, id'

    name = fields.Char(string='Title', required=True)
    url = fields.Char(string='URL', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
