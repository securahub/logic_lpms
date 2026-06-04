from odoo import models, fields, api
from datetime import date

class LpmsNotification(models.Model):
    _name = 'lpms.notification'
    _description = 'LPMS Dashboard Notification'
    _order = 'date desc, id desc'

    title = fields.Char(string='Title', required=True)
    message = fields.Text(string='Message', required=True)
    date = fields.Date(string='Date', default=fields.Date.context_today, required=True)
    priority = fields.Selection([
        ('normal', 'Normal'),
        ('high', 'High/Urgent')
    ], string='Priority', default='normal', required=True)
    active = fields.Boolean(string='Active', default=True)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, f"[{record.date}] {record.title}"))
        return result
