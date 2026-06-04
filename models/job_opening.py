from odoo import models, fields, api

class LpmsJobOpening(models.Model):
    _name = 'lpms.job.opening'
    _description = 'LPMS Job Opening'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Job Title', required=True, tracking=True)
    company_name = fields.Char(string='Company Name', required=True, tracking=True)
    description = fields.Html(string='Job Description')
    closing_date = fields.Date(string='Closing Date', tracking=True)
    active = fields.Boolean(string='Active', default=True)
    locked = fields.Boolean(string='Locked', default=True, tracking=True, help="If locked, this job is not visible to students.")
    
    # New Fields for Employer Dashboard
    salary = fields.Char(string='Salary Range', tracking=True)
    experience_required = fields.Selection([
        ('fresher', 'Fresher'),
        ('1_3', '1-3 Years'),
        ('3_5', '3-5 Years'),
        ('5_plus', '5+ Years')
    ], string='Experience Required', tracking=True)
    
    job_type = fields.Selection([
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('internship', 'Internship'),
        ('contract', 'Contract')
    ], string='Job Type', tracking=True, default='full_time')
    
    location = fields.Char(string='Location', tracking=True)
    employer_id = fields.Many2one('lpms.employer', string='Employer')
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('closed', 'Closed')
    ], string='Status', default='draft', tracking=True)

    application_link = fields.Char(string='External Application Link', help="If set, the 'Apply Now' button will redirect here.")

    def action_approve(self):
        for record in self:
            record.state = 'approved'
            record.locked = False # Automatically unlock
            
    def action_reject(self):
        for record in self:
            record.state = 'rejected'
            record.locked = True # Automatically lock
            
    def action_request_changes(self):
        # Optional: Send email
        pass
        
    def action_close(self):
        for record in self:
            record.state = 'closed'
            record.locked = True

    def action_unlock(self):
        for record in self:
            record.locked = False
            
    def action_lock(self):
        for record in self:
            record.locked = True
    application_ids = fields.One2many('lpms.job.application', 'job_id', string='Applications')
    
    application_count = fields.Integer(string='Applications', compute='_compute_application_count')
    
    
    def _compute_application_count(self):
        for record in self:
            record.application_count = len(record.application_ids)

    def action_view_applicants(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Applications',
            'view_mode': 'tree,form',
            'res_model': 'lpms.job.application',
            'domain': [('job_id', '=', self.id)],
            'context': {'default_job_id': self.id},
        }
