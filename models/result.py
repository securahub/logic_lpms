from odoo import models, fields

class LpmsResult(models.Model):
    _name = 'logic.lpms.result'
    _description = 'LPMS Result'

    name = fields.Char(string='Result', required=True)
    course_id = fields.Many2one('logic.lpms.course', string='Course', required=True)
