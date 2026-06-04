from odoo import models, fields, api

class LogicLearningMaterial(models.Model):
    _name = 'logic.learning.material'
    _description = 'Learning Material'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Title', required=True, tracking=True)
    image = fields.Binary(string='Image')
    content = fields.Html(string='Content', required=True)
    active = fields.Boolean(string='Active', default=True, tracking=True)
