from odoo import models, fields, api, _

class LpmsReferral(models.Model):
    _name = 'lpms.referral'
    _description = 'LPMS Student Referral'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    referrer_id = fields.Many2one('lpms.access.application', string='Referred By (Student)', required=True)
    name = fields.Char(string='Candidate Name', required=True)
    phone_number = fields.Char(string='Phone Number', required=True)
    email = fields.Char(string='Email')
    note = fields.Text(string='Note')
    
    status = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='submitted', tracking=True)
    
    lead_id = fields.Many2one('leads.logic', string='Created Lead')
    referral_earning = fields.Float(string='Referral Earning', help="Amount earned by the student for this referral")
    lead_admission_status = fields.Boolean(related='lead_id.admission_status', store=True, string='Admission Confirmed')

    def action_approve(self):
        for record in self:
            # Create Logic Lead
            lead_vals = {
                'name': record.name,
                'phone_number': record.phone_number,
                'email_address': record.email,
                'remarks': f"Referred by Student: {record.referrer_id.name} (User ID: {record.referrer_id.user_id.id}). Note: {record.note or ''}",
                'leads_source': self.env.ref('custom_leads.source_referral', raise_if_not_found=False) or False, 
                'referred_by': 'student',
                'referred_by_name': record.referrer_id.name,
                # 'lead_quality': 'new'
            }
            
            # If 'Student Referral' source doesn't exist, try to find by name or create
            if not lead_vals['leads_source']:
                source = self.env['leads.sources'].search([('name', 'ilike', 'Student Referral')], limit=1)
                if not source:
                    source = self.env['leads.sources'].create({'name': 'Student Referral'})
                lead_vals['leads_source'] = source.id
                
            lead = self.env['leads.logic'].create(lead_vals)
            record.lead_id = lead.id
            record.status = 'approved'
            
    def action_check_admission(self):
        for record in self:
            if record.lead_id and record.lead_id.admission_status and record.status == 'approved':
                # Automate earning if configured, or just flag it
                # record.status = 'paid' # If we had a paid status
                pass

    def action_reject(self):
        for record in self:
            record.status = 'rejected'
