from odoo import models, fields, api

class LpmsJobApplication(models.Model):
    _name = 'lpms.job.application'
    _description = 'LPMS Job Application'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'student_id'

    student_id = fields.Many2one('lpms.access.application', string='Student', required=True, tracking=True)
    job_id = fields.Many2one('lpms.job.opening', string='Job Opening', required=True, tracking=True)
    date_applied = fields.Date(string='Date Applied', default=fields.Date.today, tracking=True)
    
    status = fields.Selection([
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('placed', 'Placed'),
        ('rejected', 'Rejected')
    ], string='Status', default='applied', tracking=True)
    
    offer_letter = fields.Binary(string='Offer Letter')
    offer_letter_name = fields.Char(string='File Name')
    
    user_id = fields.Many2one('res.users', related='student_id.user_id', store=True, string="Student User")

    _sql_constraints = [
        ('unique_application', 'unique(student_id, job_id)', 'This student has already applied for this job.')
    ]

    def action_shortlist(self):
        self.status = 'shortlisted'

    def action_place(self):
        self.status = 'placed'
    
    def action_reject(self):
        self.status = 'rejected'
