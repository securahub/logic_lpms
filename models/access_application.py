from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class LpmsAccessApplication(models.Model):
    _name = 'lpms.access.application'
    _description = 'LPMS Access Application'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char(string='Full Name', required=True)
    phone_number = fields.Char(string='Phone Number', required=True)
    email = fields.Char(string='Email ID', required=True)
    parent_name = fields.Char(string='Parent Name')
    parent_phone_number = fields.Char(string='Parent Phone Number')
    place = fields.Char(string='Place')

    student_photo = fields.Binary(string="Student Photo")
    student_photo_name = fields.Char(string="Photo Name")
    approval_remark = fields.Text(string='Approval Remark', tracking=True)
    logic_branch = fields.Selection([
        ('kochi', 'Kochi'),
        ('kottayam', 'Kottayam'),
        ('trivandrum', 'TVM'),
        ('malappuram', 'Malappuram'),
        ('kozhikode', 'Kozhikode')
    ], string='Logic Branch Studied')

    year_course_studied = fields.Char(string='Year & Course Studied')

    course_id = fields.Many2one('logic.lpms.course', string='Course')
    result_id = fields.Many2one('logic.lpms.result', string='Result', domain="[('course_id', '=', course_id)]")

    state = fields.Selection([
        ('applied', 'Applied'),
        ('verified', 'Verified'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='applied', tracking=True)

    job_access_allowed = fields.Boolean(string='Job Access Allowed', default=False, tracking=True)
    video_access_allowed = fields.Boolean(string='Video Access Allowed', default=False, tracking=True)
    learning_material_access_allowed = fields.Boolean(string='Learning Material Access Allowed', default=False, tracking=True)

    def action_allow_job_access(self):
        for record in self:
            record.job_access_allowed = True

    def action_revoke_job_access(self):
        for record in self:
            record.job_access_allowed = False

    def action_allow_video_access(self):
        for record in self:
            record.video_access_allowed = True

    def action_revoke_video_access(self):
        for record in self:
            record.video_access_allowed = False

    def action_allow_learning_material_access(self):
        for record in self:
            record.learning_material_access_allowed = True

    def action_revoke_learning_material_access(self):
        for record in self:
            record.learning_material_access_allowed = False

    year_of_pass = fields.Selection([
        ('2023', '2023'),
        ('2024', '2024'),
        ('2025', '2025'),
        ('2026', '2026'),
        ('2027', '2027'),
        ('2028', '2028'),
        ('2029', '2029'),
        ('2030', '2030'),
    ], string='Year of Pass', tracking=True)

    @api.constrains('year_of_pass', 'proof_document')
    def _check_proof_document(self):
        for record in self:
            if record.year_of_pass == '2023' and not record.proof_document:
                raise ValidationError(_(
                    "Please upload a Proof Document (Bill or ID Card) for students who passed in 2023."
                ))

    proof_document = fields.Binary(string="Proof Document (Bill / ID Card)", attachment=True)
    proof_document_name = fields.Char(string="Proof Document Name")

    # CV & Mock Interview Fields
    student_resume = fields.Binary(string="Student Resume (CV)", attachment=True)
    student_resume_name = fields.Char(string="Resume Name")
    cv_status = fields.Selection([
        ('not_uploaded', 'Not Uploaded'),
        ('submitted', 'CV Submitted'),
        ('approved', 'CV Approved'),
        ('rejected', 'CV Rejected')
    ], string='CV Status', default='not_uploaded', tracking=True)

    mock_interview_date = fields.Datetime(string="Mock Interview Date", tracking=True)
    mock_interview_remarks = fields.Text(string="Mock Interview Remarks", tracking=True)

    interview_status = fields.Selection([
        ('pending', 'Pending Approval'),
        ('scheduled', 'Scheduled'),
        ('reschedule_suggested', 'Reschedule Suggested')
    ], string='Interview Status', default='pending', tracking=True)

    suggested_interview_date = fields.Datetime(string="Suggested Date", tracking=True)
    interview_link = fields.Char(string="Interview Link", tracking=True)

    placement_test_link = fields.Char(string='Placement Test Link', tracking=True)

    def action_confirm_interview(self):
        for record in self:
            record.interview_status = 'scheduled'
            record.message_post(body="Mock Interview Confirmed.")

    def action_suggest_date(self):
        for record in self:
            if not record.suggested_interview_date:
                raise ValidationError(_("Please set a Suggested Date first."))
            record.interview_status = 'reschedule_suggested'
            record.message_post(body=f"Interview Reschedule Suggested: {record.suggested_interview_date}")

    eligibility_status = fields.Selection([
        ('eligible', 'Eligible'),
        ('not_eligible', 'Not Eligible')
    ], string='Eligibility Status', compute='_compute_eligibility_status', store=True)

    student_id = fields.Many2one('op.student', string='Matched Student')
    user_id = fields.Many2one('res.users', string='Created User')

    def action_approve_cv(self):
        for record in self:
            record.cv_status = 'approved'
            record.message_post(body="CV Approved by Placement Officer.")

    def action_reject_cv(self):
        for record in self:
            record.cv_status = 'rejected'
            record.message_post(body="CV Rejected.")

    skill_ids = fields.One2many('lpms.student.skill', 'application_id', string="Skills")



    @api.model
    def create(self, vals):
        if vals.get('phone_number'):
            vals['phone_number'] = vals['phone_number'].replace(' ', '')
        return super(LpmsAccessApplication, self).create(vals)

    def write(self, vals):
        if vals.get('phone_number'):
            vals['phone_number'] = vals['phone_number'].replace(' ', '')
        return super(LpmsAccessApplication, self).write(vals)

    @api.depends('phone_number')
    def _compute_eligibility_status(self):
        for record in self:
            if record.phone_number:
                # Sanitize phone number to match op.student format (no spaces)
                clean_phone = record.phone_number.replace(' ', '')
                # Search in op.student (checking mobile field)
                student = self.env['op.student'].search([
                    ('mobile', '=', clean_phone)
                ], limit=1)

                if student:
                    record.eligibility_status = 'eligible'
                    record.student_id = student.id
                    # Auto-verify if eligible
                    if record.state == 'applied':
                        record.state = 'verified'
                else:
                    record.eligibility_status = 'not_eligible'
                    record.student_id = False
            else:
                record.eligibility_status = 'not_eligible'
                record.student_id = False

    # def action_approve(self):
    #     for record in self:
    #         if record.eligibility_status != 'eligible':
    #             raise ValidationError(_("Cannot approve ineligible application."))
    #
    #         # Create Portal User
    #         user_vals = {
    #             'name': record.name,
    #             'login': record.email,
    #             'email': record.email,
    #             'password': 'Lgpl@2026',
    #             'groups_id': [(6, 0, [self.env.ref('logic_lpms.group_lpms_student').id])],
    #         }
    #
    #         # Check if user already exists
    #         existing_user = self.env['res.users'].sudo().search([('login', '=', record.email)], limit=1)
    #
    #         user = False
    #         if existing_user:
    #              # Link matched student if not linked
    #             record.user_id = existing_user.id
    #             user = existing_user
    #             # raise ValidationError(_("User with this email already exists."))
    #         else:
    #             # Context no_reset_password prevents Odoo from sending the standard invite email
    #             user = self.env['res.users'].with_context(no_reset_password=True).sudo().create(user_vals)
    #             record.user_id = user.id
    #
    #         record.state = 'approved'
    #
    #         if user:
    #              user.sudo().write({'password': 'Lgpl@2026'})
    #
    #              # Ensure user is in student group even if they existed before
    #              group_student = self.env.ref('logic_lpms.group_lpms_student')
    #              if group_student not in user.groups_id:
    #                  user.sudo().write({'groups_id': [(4, group_student.id)]})
    #              # Send Email
    #              template = self.env.ref('logic_lpms.email_template_lpms_access_approval', raise_if_not_found=False)
    #              if template:
    #                  template.send_mail(record.id, force_send=True)
    def action_approve(self):
        for record in self:
            if record.eligibility_status != 'eligible':
                if not record.approval_remark:
                    raise ValidationError(_(
                        "This applicant is not eligible. Please provide an Approval Remark explaining why this application is being approved."
                    ))

            # Create Portal User
            user_vals = {
                'name': record.name,
                'login': record.email,
                'email': record.email,
                'password': 'Lgpl@2026',
                'groups_id': [(6, 0, [self.env.ref('logic_lpms.group_lpms_student').id])],
            }

            existing_user = self.env['res.users'].sudo().search([('login', '=', record.email)], limit=1)

            user = False
            if existing_user:
                record.user_id = existing_user.id
                user = existing_user
            else:
                user = self.env['res.users'].with_context(no_reset_password=True).sudo().create(user_vals)
                record.user_id = user.id

            record.state = 'approved'

            if user:
                user.sudo().write({'password': 'Lgpl@2026'})
                group_student = self.env.ref('logic_lpms.group_lpms_student')
                if group_student not in user.groups_id:
                    user.sudo().write({'groups_id': [(4, group_student.id)]})
                template = self.env.ref('logic_lpms.email_template_lpms_access_approval', raise_if_not_found=False)
                if template:
                    template.send_mail(record.id, force_send=True)
class LpmsStudentSkill(models.Model):
    _name = 'lpms.student.skill'
    _description = 'LPMS Student Skill'

    name = fields.Char(string="Skill Name", required=True)
    skill_level = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ], string="Level", default='beginner')
    application_id = fields.Many2one('lpms.access.application', string="Application")
