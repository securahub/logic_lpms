from odoo import models, fields, api

class LpmsEmployer(models.Model):
    _name = 'lpms.employer'
    _description = 'LPMS Employer'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Contact Person', required=True, tracking=True)
    company_name = fields.Char(string='Company Name', required=True, tracking=True)
    company_email = fields.Char(string='Company Email', required=True, tracking=True)
    phone_number = fields.Char(string='Phone Number', required=True, tracking=True)
    place = fields.Char(string='Place', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Application'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='draft', tracking=True)
    
    user_id = fields.Many2one('res.users', string='Linked User', readonly=True)

    def action_approve(self):
        for record in self:
            record.state = 'approved'
            # Create Portal User (if not exists)
            # This logic can be expanded. For now, simple state change.
            # Ideally, we should check if a user with this email exists, if not create one.
            self._create_portal_user()

    def action_reject(self):
        self.state = 'rejected'

    def _create_portal_user(self):
        """ Creates a portal user for the employer to access the portal. """
        self.ensure_one()
        user = False
        if not self.user_id and self.company_email:
            # Check if user exists
            existing_user = self.env['res.users'].search([('login', '=', self.company_email)], limit=1)
            if existing_user:
                self.user_id = existing_user
                user = existing_user
            else:
                user_vals = {
                    'name': self.company_name, # Use Company Name for User
                    'login': self.company_email,
                    'email': self.company_email,
                    'password': 'Lm#ty678', # Default password for testing
                    'groups_id': [(6, 0, [self.env.ref('logic_lpms.group_lpms_employer').id])],
                }
                user = self.env['res.users'].create(user_vals)
                self.user_id = user
        else:
            user = self.user_id

        if user:
            # Ensure user is in employer group even if they existed before
            group_employer = self.env.ref('logic_lpms.group_lpms_employer')
            if group_employer not in user.groups_id:
                user.sudo().write({'groups_id': [(4, group_employer.id)]})

            # Ensure password is set to the default one communicated in email
            user.sudo().write({'password': 'Lm#ty678'})
            
            template = self.env.ref('logic_lpms.email_template_lpms_employer_approval', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
