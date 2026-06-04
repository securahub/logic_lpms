from odoo import http, _
import base64
from odoo.http import request
from odoo.addons.web.controllers.home import Home

class LpmsHome(Home):
    def _login_redirect(self, uid, redirect=None):
        user = request.env['res.users'].sudo().browse(uid)
        
        # Check if Employer
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        if employer:
            return '/lpms/employer/dashboard'
            
        return super()._login_redirect(uid, redirect=redirect)

class LpmsAccessController(http.Controller):

    @http.route(['/lpms/apply'], type='http', auth='public', website=True)
    def lpms_apply(self, **post):
        if post and request.httprequest.method == 'POST':
            vals = {
                'name': post.get('name'),
                'phone_number': post.get('phone_number'),
                'email': post.get('email'),
                'parent_name': post.get('parent_name'),
                'parent_phone_number': post.get('parent_phone_number'),
                'place': post.get('place'),
                'logic_branch': post.get('logic_branch'),
                'year_course_studied': post.get('year_course_studied'),
                'course_id': int(post.get('course_id')) if post.get('course_id') else False,
                'result_id': int(post.get('result_id')) if post.get('result_id') else False,
                'year_of_pass': post.get('year_of_pass'),  # ADD THIS
                'state': 'applied',
            }

            # Student Photo
            if post.get('student_photo'):
                photo = post.get('student_photo')
                vals['student_photo'] = base64.b64encode(photo.read())
                vals['student_photo_name'] = photo.filename

            # Proof Document - only if year is 2023
            proof_file = request.httprequest.files.get('proof_document')
            if post.get('year_of_pass') == '2023' and proof_file and proof_file.filename:
                vals['proof_document'] = base64.b64encode(proof_file.read())
                vals['proof_document_name'] = proof_file.filename

            request.env['lpms.access.application'].sudo().create(vals)
            return request.render('logic_lpms.lpms_application_thank_you')

        courses = request.env['logic.lpms.course'].sudo().search([])
        results = request.env['logic.lpms.result'].sudo().search([])

        return request.render('logic_lpms.lpms_application_form', {
            'courses': courses,
            'results': results,
        })

    @http.route(['/my/lpms/dashboard'], type='http', auth='user', website=True)
    def lpms_dashboard(self, **kw):
        user = request.env.user
        
        # Check if Employer -> Redirect to Employer Dashboard
        if request.env['lpms.employer'].sudo().search_count([('user_id', '=', user.id)]):
             return request.redirect('/lpms/employer/dashboard')

        # Find the application for this user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        # Check Job Access Logic
        job_access_allowed = False
        if application and application.job_access_allowed:
            job_access_allowed = True
            
        job_count = request.env['lpms.job.opening'].sudo().search_count([('active', '=', 'True'), ('locked', '=', False)])
        
        if application:
            applications = request.env['lpms.job.application'].sudo().search([('student_id', '=', application.id)])
            applied_count = len(applications.filtered(lambda a: a.status == 'applied'))
            shortlisted_count = len(applications.filtered(lambda a: a.status == 'shortlisted'))
            placed_count = len(applications.filtered(lambda a: a.status == 'placed'))
        else:
            applied_count = 0
            shortlisted_count = 0
            placed_count = 0
            
        # Fetch Notifications
        notifications = request.env['lpms.notification'].sudo().search([('active', '=', True)], limit=5)

        # Fetch Videos
        video_access_allowed = application.video_access_allowed if application else False
        videos = request.env['lpms.learning.video'].sudo().search([('active', '=', True)]) if video_access_allowed else []

        # Fetch Learning Materials
        learning_material_access_allowed = application.learning_material_access_allowed if application else False
        learning_materials_count = request.env['logic.learning.material'].sudo().search_count([('active', '=', True)]) if learning_material_access_allowed else 0
            
        values = {
            'user': user,
            'application': application,
            'job_count': job_count,
            'applied_count': applied_count,
            'shortlisted_count': shortlisted_count,
            'placed_count': placed_count,
            'job_access_allowed': job_access_allowed,
            'video_access_allowed': video_access_allowed,
            'learning_material_access_allowed': learning_material_access_allowed,
            'notifications': notifications,
            'videos': videos,
            'learning_materials_count': learning_materials_count
        }
        return request.render('logic_lpms.lpms_student_dashboard', values)
    
    @http.route(['/lpms/jobs'], type='http', auth='user', website=True)
    def lpms_jobs(self, **kw):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        # Enforce Access Control
        if not application or not application.job_access_allowed:
            return request.redirect('/my/lpms/dashboard')
            
        job_openings = request.env['lpms.job.opening'].sudo().search([('active', '=', True), ('locked', '=', False)])
        
        # Get list of job IDs user applied to
        applied_job_ids = []
        if application:
            applications = request.env['lpms.job.application'].sudo().search([('student_id', '=', application.id)])
            applied_job_ids = applications.mapped('job_id.id')
            
        return request.render('logic_lpms.lpms_job_list', {
            'job_openings': job_openings,
            'application_id': application.id, # Keeping mainly for other checks
            'applied_job_ids': applied_job_ids
        })

    @http.route(['/lpms/apply_job/<int:job_id>'], type='http', auth='user', website=True)
    def lpms_apply_job(self, job_id, **kw):
        user = request.env.user
        job = request.env['lpms.job.opening'].sudo().browse(job_id)
        
        if not job.exists():
            return request.redirect('/lpms/jobs')

        if job.application_link:
            return request.redirect(job.application_link)
        
        # Internal Application
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        if application:
            # Check if already applied
            existing = request.env['lpms.job.application'].sudo().search([
                ('student_id', '=', application.id),
                ('job_id', '=', job.id)
            ])
            if not existing:
                request.env['lpms.job.application'].sudo().create({
                    'student_id': application.id,
                    'job_id': job.id,
                    'status': 'applied'
                })
        
        return request.redirect('/lpms/jobs')

    @http.route(['/lpms/my_applications'], type='http', auth='user', website=True)
    def lpms_my_applications(self, **kw):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        applications = []
        if application:
            applications = request.env['lpms.job.application'].sudo().search([('student_id', '=', application.id)])
            
        return request.render('logic_lpms.lpms_my_applications', {
            'applications': applications
        })

    @http.route(['/lpms/update_status'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_update_status(self, **post):
        user = request.env.user
        student_app = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        app_id = post.get('app_id')
        new_status = post.get('status')
        
        if app_id and new_status and student_app:
            job_app = request.env['lpms.job.application'].sudo().browse(int(app_id))
            # Security check: Ensure this application belongs to the logged-in student
            if job_app.student_id.id == student_app.id:
                vals = {'status': new_status}
                
                # Handle Offer Letter Upload
                if new_status == 'placed' and post.get('offer_letter'):
                    file = post.get('offer_letter')
                    vals['offer_letter'] = base64.b64encode(file.read())
                    vals['offer_letter_name'] = file.filename
                
                job_app.sudo().write(vals)

        return request.redirect('/lpms/my_applications')

    @http.route(['/lpms/upload_cv'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_upload_cv(self, **post):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if application and post.get('resume'):
            file = post.get('resume')
            application.sudo().write({
                'student_resume': base64.b64encode(file.read()),
                'student_resume_name': file.filename,
                'cv_status': 'submitted'
            })
        
        return request.redirect('/my/lpms/dashboard')

    @http.route(['/lpms/fix_interview'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_fix_interview(self, **post):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if application and post.get('interview_date'):
            # Convert HTML datetime-local (YYYY-MM-DDTHH:MM) to Odoo format (YYYY-MM-DD HH:MM:SS)
            date_str = post.get('interview_date').replace('T', ' ')
            application.sudo().write({
                'mock_interview_date': date_str,
                'mock_interview_remarks': post.get('remarks'),
                'interview_status': 'pending'
            })
        
        return request.redirect('/my/lpms/dashboard')

    @http.route(['/lpms/approve_interview_date'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_approve_interview_date(self, **post):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if application and application.interview_status == 'reschedule_suggested' and application.suggested_interview_date:
            application.sudo().write({
                'mock_interview_date': application.suggested_interview_date,
                'interview_status': 'scheduled'
            })
        
        return request.redirect('/my/lpms/dashboard')

        return request.redirect('/my/lpms/dashboard')

    @http.route(['/lpms/referrals'], type='http', auth='user', website=True)
    def lpms_referral_page(self, **kw):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        referrals = []
        if application:
            referrals = request.env['lpms.referral'].sudo().search([('referrer_id', '=', application.id)])
            
        return request.render('logic_lpms.lpms_referral_page', {
            'referrals': referrals,
            'application': application
        })

    @http.route(['/lpms/submit_referral'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_submit_referral(self, **post):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if application and post.get('name') and post.get('phone_number'):
            request.env['lpms.referral'].sudo().create({
                'referrer_id': application.id,
                'name': post.get('name'),
                'phone_number': post.get('phone_number'),
                'email': post.get('email'),
                'note': post.get('note'),
                'status': 'submitted'
            })
            
        return request.redirect('/lpms/referrals')

    @http.route(['/lpms/add_skill'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_add_skill(self, **post):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if application and post.get('skill_name'):
            request.env['lpms.student.skill'].sudo().create({
                'name': post.get('skill_name'),
                'skill_level': post.get('skill_level'),
                'application_id': application.id
            })
        
        return request.redirect('/my/lpms/dashboard')
    
    # Employer Registration
    @http.route(['/lpms/employer/register'], type='http', auth='public', website=True)
    def lpms_employer_register(self, **post):
        if post and request.httprequest.method == 'POST':
            existing = request.env['lpms.employer'].sudo().search([('company_email', '=', post.get('company_email'))], limit=1)
            if existing:
                 return request.render('logic_lpms.lpms_employer_thank_you', {'error': 'Email already registered.'})
                 
            request.env['lpms.employer'].sudo().create({
                'name': post.get('name'),
                'company_name': post.get('company_name'),
                'company_email': post.get('company_email'),
                'phone_number': post.get('phone_number'),
                'place': post.get('place'),
                'state': 'draft'
            })
            return request.render('logic_lpms.lpms_employer_thank_you')
        
        return request.render('logic_lpms.lpms_employer_registration_form')

    # --- Employer Dashboard Routes ---
    
    @http.route(['/lpms/employer/dashboard'], type='http', auth='user', website=True)
    def lpms_employer_dashboard(self, **kw):
        user = request.env.user
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if not employer:
            return request.render('logic_lpms.lpms_restricted_access')
            
        jobs = request.env['lpms.job.opening'].sudo().search([('employer_id', '=', employer.id)])
        
        values = {
            'employer': employer,
            'total_jobs': len(jobs),
            'pending_jobs': len(jobs.filtered(lambda j: j.state == 'pending')),
            'active_jobs': len(jobs.filtered(lambda j: j.state == 'approved')),
            'applications_received': sum(jobs.mapped('application_count')),
            'recent_jobs': jobs[:5] # Show 5 recent
        }
        return request.render('logic_lpms.lpms_employer_dashboard', values)

    @http.route(['/lpms/employer/post_job'], type='http', auth='user', website=True, methods=['GET', 'POST'])
    def lpms_employer_post_job(self, **post):
        user = request.env.user
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if not employer and not user.has_group('logic_lpms.group_lpms_admin'):
            return request.render('logic_lpms.lpms_restricted_access')
            
        if post and request.httprequest.method == 'POST':
            # Determine Company Name & Employer ID
            company_name = employer.company_name if employer else post.get('company_name')
            employer_id = employer.id if employer else False
            
            request.env['lpms.job.opening'].sudo().create({
                'name': post.get('name'),
                'company_name': company_name, # Auto-fill
                'employer_id': employer_id,
                'description': post.get('description'),
                'salary': post.get('salary'),
                'experience_required': post.get('experience_required'),
                'job_type': post.get('job_type'),
                'location': post.get('location'),
                'state': 'pending', # Default to pending
                'active': True,
                'locked': True # Locked until approved
            })
            return request.redirect('/lpms/employer/dashboard')
            
        return request.render('logic_lpms.lpms_post_job_form', {'employer': employer})
    
    @http.route(['/lpms/employer/my_jobs'], type='http', auth='user', website=True)
    def lpms_employer_my_jobs(self, **kw):
        user = request.env.user
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if not employer:
            return request.redirect('/')
            
        jobs = request.env['lpms.job.opening'].sudo().search([('employer_id', '=', employer.id)])
        return request.render('logic_lpms.lpms_employer_job_list', {'jobs': jobs})

    @http.route(['/lpms/employer/job/<int:job_id>/applicants'], type='http', auth='user', website=True)
    def lpms_employer_job_applicants(self, job_id, **kw):
        user = request.env.user
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if not employer:
            return request.redirect('/')

        job = request.env['lpms.job.opening'].sudo().browse(job_id)
        
        # Security: Ensure job belongs to this employer
        if job.employer_id.id != employer.id:
            return request.redirect('/lpms/employer/dashboard')
            
        applications = request.env['lpms.job.application'].sudo().search([('job_id', '=', job.id)])
        
        return request.render('logic_lpms.lpms_employer_job_applications', {
            'job': job,
            'applications': applications
        })

    @http.route(['/lpms/employer/update_applicant_status'], type='http', auth='user', website=True, methods=['POST'])
    def lpms_employer_update_applicant_status(self, **post):
        user = request.env.user
        employer = request.env['lpms.employer'].sudo().search([('user_id', '=', user.id)], limit=1)
        
        if not employer:
             return request.render('logic_lpms.lpms_restricted_access')

        app_id = post.get('app_id')
        new_status = post.get('status')
        job_id = post.get('job_id') # For redirect
        
        if app_id and new_status:
            application = request.env['lpms.job.application'].sudo().browse(int(app_id))
            
            # Security: Ensure the application is for a job owned by this employer
            if application.job_id.employer_id.id == employer.id:
                 application.sudo().write({'status': new_status})
        
        if job_id:
             return request.redirect(f'/lpms/employer/job/{job_id}/applicants')
        return request.redirect('/lpms/employer/dashboard')

    # --- Learning Materials ---
    @http.route(['/lpms/student/learning_materials'], type='http', auth='user', website=True)
    def lpms_learning_materials(self, **kw):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)

        if not application or not application.learning_material_access_allowed:
             return request.redirect('/my/lpms/dashboard')

        materials = request.env['logic.learning.material'].sudo().search([('active', '=', True)])

        return request.render('logic_lpms.lpms_learning_material_list', {
            'materials': materials,
            'application': application
        })

    @http.route(['/lpms/student/learning_material/<int:material_id>'], type='http', auth='user', website=True)
    def lpms_learning_material_detail(self, material_id, **kw):
        user = request.env.user
        application = request.env['lpms.access.application'].sudo().search([('user_id', '=', user.id)], limit=1)

        if not application or not application.learning_material_access_allowed:
             return request.redirect('/my/lpms/dashboard')
             
        material = request.env['logic.learning.material'].sudo().browse(material_id)
        if not material.exists():
             return request.redirect('/lpms/student/learning_materials')

        return request.render('logic_lpms.lpms_learning_material_detail', {
            'material': material,
            'application': application
        })

