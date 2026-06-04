from odoo import models, fields

class LpmsCourse(models.Model):
    _name = 'logic.lpms.course'
    _description = 'LPMS Course'

    name = fields.Char(string='Course Name', required=True)
    teacher_ids = fields.Many2many('res.users', string='Teachers')
