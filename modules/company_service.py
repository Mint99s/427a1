import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, CompanyProfile, Job, Application, StudentProfile, get_session
from config.config import Config
from utils.utils import to_dict, validate_phone
from datetime import datetime, timedelta
from sqlalchemy import or_


class CompanyService:
    def __init__(self):
        self.session = get_session()
    
    def get_company_profile(self, user_id: int) -> dict:
        profile = self.session.query(CompanyProfile).filter_by(user_id=user_id).first()
        if not profile:
            return {'success': False, 'message': '企业资料不存在'}
        
        return {'success': True, 'data': to_dict(profile)}
    
    def update_company_profile(self, user_id: int, **kwargs) -> dict:
        profile = self.session.query(CompanyProfile).filter_by(user_id=user_id).first()
        if not profile:
            return {'success': False, 'message': '企业资料不存在'}
        
        allowed_fields = [
            'company_name', 'industry', 'scale', 'address',
            'contact_person', 'contact_phone', 'description',
            'website', 'logo'
        ]
        
        if kwargs.get('contact_phone') and not validate_phone(kwargs['contact_phone']):
            return {'success': False, 'message': '联系电话格式不正确'}
        
        try:
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(profile, key, value)
            self.session.commit()
            return {'success': True, 'message': '企业资料更新成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'企业资料更新失败: {str(e)}'}
    
    def publish_job(self, company_user_id: int, **kwargs) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        if company.status != 'approved':
            return {'success': False, 'message': '企业未通过审核，无法发布岗位'}
        
        required_fields = ['title', 'description', 'requirements']
        for field in required_fields:
            if not kwargs.get(field):
                return {'success': False, 'message': f'{field}不能为空'}
        
        try:
            job = Job(
                company_id=company.id,
                title=kwargs.get('title'),
                description=kwargs.get('description'),
                requirements=kwargs.get('requirements'),
                major_required=kwargs.get('major_required'),
                degree_required=kwargs.get('degree_required'),
                skills_required=kwargs.get('skills_required'),
                city=kwargs.get('city'),
                salary_min=kwargs.get('salary_min'),
                salary_max=kwargs.get('salary_max'),
                job_type=kwargs.get('job_type'),
                work_experience_required=kwargs.get('work_experience_required', '不限'),
                positions=kwargs.get('positions', 1),
                status='pending',
                expires_at=kwargs.get('expires_at')
            )
            self.session.add(job)
            self.session.commit()
            return {'success': True, 'message': '岗位发布成功，等待审核', 'job_id': job.id}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'岗位发布失败: {str(e)}'}
    
    def update_job(self, company_user_id: int, job_id: int, **kwargs) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        job = self.session.query(Job).filter_by(id=job_id, company_id=company.id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在或无权修改'}
        
        allowed_fields = [
            'title', 'description', 'requirements', 'major_required',
            'degree_required', 'skills_required', 'city', 'salary_min',
            'salary_max', 'job_type', 'work_experience_required',
            'positions', 'expires_at'
        ]
        
        try:
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(job, key, value)
            if job.status == 'approved':
                job.status = 'pending'
            self.session.commit()
            return {'success': True, 'message': '岗位更新成功，需要重新审核'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'岗位更新失败: {str(e)}'}
    
    def delete_job(self, company_user_id: int, job_id: int) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        job = self.session.query(Job).filter_by(id=job_id, company_id=company.id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在或无权删除'}
        
        try:
            self.session.delete(job)
            self.session.commit()
            return {'success': True, 'message': '岗位删除成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'岗位删除失败: {str(e)}'}
    
    def get_company_jobs(self, company_user_id: int, page: int = 1, page_size: int = 10, status: str = None) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        query = self.session.query(Job).filter_by(company_id=company.id)
        
        if status:
            query = query.filter_by(status=status)
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        jobs = query.order_by(Job.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        job_list = []
        for job in jobs:
            job_data = to_dict(job)
            application_count = self.session.query(Application).filter_by(job_id=job.id).count()
            job_data['application_count'] = application_count
            job_list.append(job_data)
        
        return {
            'success': True,
            'data': {
                'jobs': job_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def get_job_applications(self, company_user_id: int, job_id: int, page: int = 1, page_size: int = 10, status: str = None) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        job = self.session.query(Job).filter_by(id=job_id, company_id=company.id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在或无权查看'}
        
        query = self.session.query(Application).filter_by(job_id=job_id)
        
        if status:
            query = query.filter_by(status=status)
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        applications = query.order_by(Application.applied_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        application_list = []
        for app in applications:
            app_data = to_dict(app)
            
            if app.student and app.student.student_profile:
                profile = app.student.student_profile
                app_data['student'] = {
                    'user_id': app.student.id,
                    'username': app.student.username,
                    'name': profile.name,
                    'university': profile.university,
                    'major': profile.major,
                    'degree': profile.degree,
                    'phone': profile.phone,
                    'email': app.student.email
                }
            
            application_list.append(app_data)
        
        return {
            'success': True,
            'data': {
                'applications': application_list,
                'job': to_dict(job),
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def update_application_status(self, company_user_id: int, application_id: int, status: str, **kwargs) -> dict:
        if status not in Config.APPLICATION_STATUS:
            return {'success': False, 'message': '无效的状态值'}
        
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        application = self.session.query(Application).filter_by(id=application_id).first()
        if not application:
            return {'success': False, 'message': '申请不存在'}
        
        job = self.session.query(Job).filter_by(id=application.job_id, company_id=company.id).first()
        if not job:
            return {'success': False, 'message': '无权操作此申请'}
        
        try:
            application.status = status
            application.reviewed_at = datetime.now()
            
            if status == 'interview' and kwargs.get('interview_time'):
                application.interview_time = kwargs.get('interview_time')
                application.interview_location = kwargs.get('interview_location')
                application.interview_notes = kwargs.get('interview_notes')
            
            if status == 'rejected' and kwargs.get('reject_reason'):
                application.reject_reason = kwargs.get('reject_reason')
            
            self.session.commit()
            return {'success': True, 'message': f'申请状态已更新为: {Config.APPLICATION_STATUS[status]}'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'状态更新失败: {str(e)}'}
    
    def send_interview_notification(self, company_user_id: int, application_id: int, 
                                      interview_time: datetime, interview_location: str,
                                      interview_notes: str = '') -> dict:
        return self.update_application_status(
            company_user_id, application_id, 'interview',
            interview_time=interview_time,
            interview_location=interview_location,
            interview_notes=interview_notes
        )
    
    def get_all_applications(self, company_user_id: int, page: int = 1, page_size: int = 10, status: str = None) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        job_ids = [j.id for j in company.jobs]
        
        query = self.session.query(Application).filter(Application.job_id.in_(job_ids))
        
        if status:
            query = query.filter_by(status=status)
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        applications = query.order_by(Application.applied_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        application_list = []
        for app in applications:
            app_data = to_dict(app)
            
            if app.job:
                app_data['job_title'] = app.job.title
            
            if app.student and app.student.student_profile:
                profile = app.student.student_profile
                app_data['student_name'] = profile.name
                app_data['student_major'] = profile.major
                app_data['student_university'] = profile.university
            
            application_list.append(app_data)
        
        return {
            'success': True,
            'data': {
                'applications': application_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def get_statistics(self, company_user_id: int) -> dict:
        company = self.session.query(CompanyProfile).filter_by(user_id=company_user_id).first()
        if not company:
            return {'success': False, 'message': '企业资料不存在'}
        
        job_ids = [j.id for j in company.jobs]
        
        total_jobs = len(job_ids)
        approved_jobs = self.session.query(Job).filter(
            Job.id.in_(job_ids), Job.status == 'approved'
        ).count()
        
        total_applications = self.session.query(Application).filter(
            Application.job_id.in_(job_ids)
        ).count()
        
        pending_applications = self.session.query(Application).filter(
            Application.job_id.in_(job_ids), Application.status == 'pending'
        ).count()
        
        interview_applications = self.session.query(Application).filter(
            Application.job_id.in_(job_ids), Application.status == 'interview'
        ).count()
        
        offer_applications = self.session.query(Application).filter(
            Application.job_id.in_(job_ids), Application.status == 'offer'
        ).count()
        
        rejected_applications = self.session.query(Application).filter(
            Application.job_id.in_(job_ids), Application.status == 'rejected'
        ).count()
        
        return {
            'success': True,
            'data': {
                'jobs': {
                    'total': total_jobs,
                    'approved': approved_jobs,
                    'pending': total_jobs - approved_jobs
                },
                'applications': {
                    'total': total_applications,
                    'pending': pending_applications,
                    'interview': interview_applications,
                    'offer': offer_applications,
                    'rejected': rejected_applications
                }
            }
        }
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
