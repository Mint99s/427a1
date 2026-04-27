import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, CompanyProfile, Job, Application, Announcement, StudentProfile, get_session
from config.config import Config
from utils.utils import to_dict
from datetime import datetime
from sqlalchemy import func, or_


class AdminService:
    def __init__(self):
        self.session = get_session()
    
    def get_pending_companies(self, page: int = 1, page_size: int = 10) -> dict:
        query = self.session.query(CompanyProfile).filter_by(status='pending')
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        companies = query.order_by(CompanyProfile.created_at.asc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        company_list = []
        for comp in companies:
            comp_data = to_dict(comp)
            if comp.user:
                comp_data['username'] = comp.user.username
                comp_data['email'] = comp.user.email
            company_list.append(comp_data)
        
        return {
            'success': True,
            'data': {
                'companies': company_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def verify_company(self, admin_id: int, company_id: int, status: str, notes: str = '') -> dict:
        if status not in ['approved', 'rejected']:
            return {'success': False, 'message': '无效的审核状态'}
        
        company = self.session.query(CompanyProfile).filter_by(id=company_id).first()
        if not company:
            return {'success': False, 'message': '企业不存在'}
        
        try:
            company.status = status
            company.verified_at = datetime.now()
            company.verified_by = admin_id
            self.session.commit()
            
            status_text = '已通过' if status == 'approved' else '已拒绝'
            return {'success': True, 'message': f'企业审核{status_text}'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'审核失败: {str(e)}'}
    
    def get_pending_jobs(self, page: int = 1, page_size: int = 10) -> dict:
        query = self.session.query(Job).filter_by(status='pending')
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        jobs = query.order_by(Job.created_at.asc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        job_list = []
        for job in jobs:
            job_data = to_dict(job)
            if job.company:
                job_data['company_name'] = job.company.company_name
                job_data['industry'] = job.company.industry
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
    
    def verify_job(self, admin_id: int, job_id: int, status: str, notes: str = '') -> dict:
        if status not in ['approved', 'rejected']:
            return {'success': False, 'message': '无效的审核状态'}
        
        job = self.session.query(Job).filter_by(id=job_id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在'}
        
        try:
            job.status = status
            self.session.commit()
            
            status_text = '已通过' if status == 'approved' else '已拒绝'
            return {'success': True, 'message': f'岗位审核{status_text}'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'审核失败: {str(e)}'}
    
    def get_user_list(self, page: int = 1, page_size: int = 10, role: str = None, keyword: str = None) -> dict:
        query = self.session.query(User)
        
        if role:
            query = query.filter_by(role=role)
        
        if keyword:
            query = query.filter(
                or_(
                    User.username.like(f'%{keyword}%'),
                    User.email.like(f'%{keyword}%')
                )
            )
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        users = query.order_by(User.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        user_list = []
        for user in users:
            user_data = to_dict(user, exclude=['password'])
            
            if user.role == 'student' and user.student_profile:
                user_data['profile'] = {
                    'name': user.student_profile.name,
                    'university': user.student_profile.university,
                    'major': user.student_profile.major
                }
            elif user.role == 'company' and user.company_profile:
                user_data['profile'] = {
                    'company_name': user.company_profile.company_name,
                    'industry': user.company_profile.industry,
                    'status': user.company_profile.status
                }
            
            user_list.append(user_data)
        
        return {
            'success': True,
            'data': {
                'users': user_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def toggle_user_status(self, user_id: int) -> dict:
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        if user.role == 'admin':
            return {'success': False, 'message': '不能禁用管理员账号'}
        
        try:
            user.is_active = not user.is_active
            self.session.commit()
            
            status_text = '已启用' if user.is_active else '已禁用'
            return {'success': True, 'message': f'用户状态{status_text}'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'操作失败: {str(e)}'}
    
    def create_announcement(self, admin_id: int, title: str, content: str, is_top: bool = False) -> dict:
        if not title or not content:
            return {'success': False, 'message': '标题和内容不能为空'}
        
        try:
            announcement = Announcement(
                title=title,
                content=content,
                author_id=admin_id,
                is_top=is_top
            )
            self.session.add(announcement)
            self.session.commit()
            return {'success': True, 'message': '公告发布成功', 'announcement_id': announcement.id}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'公告发布失败: {str(e)}'}
    
    def update_announcement(self, announcement_id: int, **kwargs) -> dict:
        announcement = self.session.query(Announcement).filter_by(id=announcement_id).first()
        if not announcement:
            return {'success': False, 'message': '公告不存在'}
        
        allowed_fields = ['title', 'content', 'is_top']
        
        try:
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(announcement, key, value)
            self.session.commit()
            return {'success': True, 'message': '公告更新成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'公告更新失败: {str(e)}'}
    
    def delete_announcement(self, announcement_id: int) -> dict:
        announcement = self.session.query(Announcement).filter_by(id=announcement_id).first()
        if not announcement:
            return {'success': False, 'message': '公告不存在'}
        
        try:
            self.session.delete(announcement)
            self.session.commit()
            return {'success': True, 'message': '公告删除成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'公告删除失败: {str(e)}'}
    
    def get_announcements(self, page: int = 1, page_size: int = 10, include_all: bool = False) -> dict:
        query = self.session.query(Announcement)
        
        query = query.order_by(Announcement.is_top.desc(), Announcement.created_at.desc())
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        announcements = query.offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        announcement_list = []
        for ann in announcements:
            ann_data = to_dict(ann)
            if ann.author_id:
                author = self.session.query(User).filter_by(id=ann.author_id).first()
                if author:
                    ann_data['author_name'] = author.username
            announcement_list.append(ann_data)
        
        return {
            'success': True,
            'data': {
                'announcements': announcement_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def get_statistics(self) -> dict:
        total_users = self.session.query(User).count()
        student_count = self.session.query(User).filter_by(role='student').count()
        company_count = self.session.query(User).filter_by(role='company').count()
        admin_count = self.session.query(User).filter_by(role='admin').count()
        
        pending_companies = self.session.query(CompanyProfile).filter_by(status='pending').count()
        approved_companies = self.session.query(CompanyProfile).filter_by(status='approved').count()
        
        total_jobs = self.session.query(Job).count()
        pending_jobs = self.session.query(Job).filter_by(status='pending').count()
        approved_jobs = self.session.query(Job).filter_by(status='approved').count()
        
        total_applications = self.session.query(Application).count()
        pending_applications = self.session.query(Application).filter_by(status='pending').count()
        interview_applications = self.session.query(Application).filter_by(status='interview').count()
        offer_applications = self.session.query(Application).filter_by(status='offer').count()
        rejected_applications = self.session.query(Application).filter_by(status='rejected').count()
        
        industry_stats = self.session.query(
            CompanyProfile.industry,
            func.count(CompanyProfile.id).label('count')
        ).filter(
            CompanyProfile.industry.isnot(None)
        ).group_by(CompanyProfile.industry).all()
        
        city_stats = self.session.query(
            Job.city,
            func.count(Job.id).label('count')
        ).filter(
            Job.status == 'approved',
            Job.city.isnot(None)
        ).group_by(Job.city).all()
        
        return {
            'success': True,
            'data': {
                'users': {
                    'total': total_users,
                    'student': student_count,
                    'company': company_count,
                    'admin': admin_count
                },
                'companies': {
                    'total': company_count,
                    'pending': pending_companies,
                    'approved': approved_companies
                },
                'jobs': {
                    'total': total_jobs,
                    'pending': pending_jobs,
                    'approved': approved_jobs
                },
                'applications': {
                    'total': total_applications,
                    'pending': pending_applications,
                    'interview': interview_applications,
                    'offer': offer_applications,
                    'rejected': rejected_applications
                },
                'industry_distribution': [{'industry': i, 'count': c} for i, c in industry_stats],
                'city_distribution': [{'city': c, 'count': cnt} for c, cnt in city_stats]
            }
        }
    
    def get_company_detail(self, company_id: int) -> dict:
        company = self.session.query(CompanyProfile).filter_by(id=company_id).first()
        if not company:
            return {'success': False, 'message': '企业不存在'}
        
        comp_data = to_dict(company)
        if company.user:
            comp_data['username'] = company.user.username
            comp_data['email'] = company.user.email
        
        job_count = self.session.query(Job).filter_by(company_id=company_id).count()
        approved_job_count = self.session.query(Job).filter_by(
            company_id=company_id, status='approved'
        ).count()
        
        job_ids = [j.id for j in company.jobs]
        application_count = self.session.query(Application).filter(
            Application.job_id.in_(job_ids)
        ).count() if job_ids else 0
        
        comp_data['statistics'] = {
            'total_jobs': job_count,
            'approved_jobs': approved_job_count,
            'total_applications': application_count
        }
        
        return {'success': True, 'data': comp_data}
    
    def get_job_detail(self, job_id: int) -> dict:
        job = self.session.query(Job).filter_by(id=job_id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在'}
        
        job_data = to_dict(job)
        if job.company:
            job_data['company'] = to_dict(job.company)
        
        application_count = self.session.query(Application).filter_by(job_id=job_id).count()
        job_data['application_count'] = application_count
        
        return {'success': True, 'data': job_data}
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
