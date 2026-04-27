import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, Job, Application, Favorite, StudentProfile, CompanyProfile, get_session
from modules.matching import MatchingService
from config.config import Config
from utils.utils import to_dict
from datetime import datetime


class ApplicationService:
    def __init__(self):
        self.session = get_session()
        self.matching_service = MatchingService()
    
    def add_favorite(self, student_id: int, job_id: int) -> dict:
        job = self.session.query(Job).filter_by(id=job_id, status='approved').first()
        if not job:
            return {'success': False, 'message': '岗位不存在或未通过审核'}
        
        existing = self.session.query(Favorite).filter_by(
            student_id=student_id, job_id=job_id
        ).first()
        
        if existing:
            return {'success': False, 'message': '已经收藏过该岗位'}
        
        try:
            favorite = Favorite(
                student_id=student_id,
                job_id=job_id
            )
            self.session.add(favorite)
            self.session.commit()
            return {'success': True, 'message': '收藏成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'收藏失败: {str(e)}'}
    
    def remove_favorite(self, student_id: int, job_id: int) -> dict:
        favorite = self.session.query(Favorite).filter_by(
            student_id=student_id, job_id=job_id
        ).first()
        
        if not favorite:
            return {'success': False, 'message': '未收藏该岗位'}
        
        try:
            self.session.delete(favorite)
            self.session.commit()
            return {'success': True, 'message': '已取消收藏'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'取消收藏失败: {str(e)}'}
    
    def get_favorites(self, student_id: int, page: int = 1, page_size: int = 10) -> dict:
        query = self.session.query(Favorite).filter_by(student_id=student_id)
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        favorites = query.order_by(Favorite.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        favorite_list = []
        for fav in favorites:
            if fav.job:
                job_data = to_dict(fav.job)
                if fav.job.company:
                    job_data['company_name'] = fav.job.company.company_name
                favorite_list.append({
                    'favorite_id': fav.id,
                    'created_at': to_dict(fav)['created_at'],
                    'job': job_data
                })
        
        return {
            'success': True,
            'data': {
                'favorites': favorite_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def is_favorite(self, student_id: int, job_id: int) -> dict:
        favorite = self.session.query(Favorite).filter_by(
            student_id=student_id, job_id=job_id
        ).first()
        
        return {
            'success': True,
            'data': {
                'is_favorite': favorite is not None
            }
        }
    
    def apply_job(self, student_id: int, job_id: int) -> dict:
        student = self.session.query(User).filter_by(id=student_id).first()
        if not student or not student.student_profile:
            return {'success': False, 'message': '学生信息不完整，请先完善简历'}
        
        profile = student.student_profile
        required_fields = ['name', 'phone', 'university', 'major', 'degree']
        for field in required_fields:
            if not getattr(profile, field):
                return {'success': False, 'message': f'简历信息不完整，请先完善{field}'}
        
        job = self.session.query(Job).filter_by(id=job_id, status='approved').first()
        if not job:
            return {'success': False, 'message': '岗位不存在或未通过审核'}
        
        existing = self.session.query(Application).filter_by(
            student_id=student_id, job_id=job_id
        ).first()
        
        if existing:
            return {'success': False, 'message': '已经投递过该岗位'}
        
        match_result = self.matching_service.get_job_match_detail(student_id, job_id)
        match_score = match_result['data']['match_score'] if match_result['success'] else 0
        
        try:
            application = Application(
                student_id=student_id,
                job_id=job_id,
                status='pending',
                match_score=match_score
            )
            self.session.add(application)
            self.session.commit()
            return {
                'success': True,
                'message': '投递成功',
                'application_id': application.id,
                'match_score': match_score
            }
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'投递失败: {str(e)}'}
    
    def get_applications(self, student_id: int, page: int = 1, page_size: int = 10, status: str = None) -> dict:
        query = self.session.query(Application).filter_by(student_id=student_id)
        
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
                job_data = to_dict(app.job)
                if app.job.company:
                    job_data['company_name'] = app.job.company.company_name
                app_data['job'] = job_data
            
            if app.status in Config.APPLICATION_STATUS:
                app_data['status_text'] = Config.APPLICATION_STATUS[app.status]
            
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
    
    def get_application_detail(self, student_id: int, application_id: int) -> dict:
        application = self.session.query(Application).filter_by(
            id=application_id, student_id=student_id
        ).first()
        
        if not application:
            return {'success': False, 'message': '申请不存在'}
        
        app_data = to_dict(application)
        
        if application.job:
            job_data = to_dict(application.job)
            if application.job.company:
                job_data['company'] = to_dict(application.job.company)
            app_data['job'] = job_data
        
        if application.status in Config.APPLICATION_STATUS:
            app_data['status_text'] = Config.APPLICATION_STATUS[application.status]
        
        match_result = self.matching_service.get_job_match_detail(student_id, application.job_id)
        if match_result['success']:
            app_data['match_detail'] = match_result['data']
        
        return {
            'success': True,
            'data': app_data
        }
    
    def get_application_statistics(self, student_id: int) -> dict:
        total = self.session.query(Application).filter_by(student_id=student_id).count()
        pending = self.session.query(Application).filter_by(
            student_id=student_id, status='pending'
        ).count()
        reviewing = self.session.query(Application).filter_by(
            student_id=student_id, status='reviewing'
        ).count()
        interview = self.session.query(Application).filter_by(
            student_id=student_id, status='interview'
        ).count()
        offer = self.session.query(Application).filter_by(
            student_id=student_id, status='offer'
        ).count()
        rejected = self.session.query(Application).filter_by(
            student_id=student_id, status='rejected'
        ).count()
        
        favorites_count = self.session.query(Favorite).filter_by(student_id=student_id
        ).count()
        
        return {
            'success': True,
            'data': {
                'applications': {
                    'total': total,
                    'pending': pending,
                    'reviewing': reviewing,
                    'interview': interview,
                    'offer': offer,
                    'rejected': rejected
                },
                'favorites': favorites_count
            }
        }
    
    def cancel_application(self, student_id: int, application_id: int) -> dict:
        application = self.session.query(Application).filter_by(
            id=application_id, student_id=student_id
        ).first()
        
        if not application:
            return {'success': False, 'message': '申请不存在'}
        
        if application.status not in ['pending', 'reviewing']:
            return {'success': False, 'message': '只能取消待处理或审核中的申请'}
        
        try:
            self.session.delete(application)
            self.session.commit()
            return {'success': True, 'message': '已取消申请'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'取消申请失败: {str(e)}'}
    
    def check_application_status(self, student_id: int, job_id: int) -> dict:
        application = self.session.query(Application).filter_by(
            student_id=student_id, job_id=job_id
        ).first()
        
        if not application:
            return {
                'success': True,
                'data': {
                    'has_applied': False,
                    'status': None,
                    'status_text': None
                }
            }
        
        return {
            'success': True,
            'data': {
                'has_applied': True,
                'status': application.status,
                'status_text': Config.APPLICATION_STATUS.get(application.status, application.status),
                'applied_at': to_dict(application)['applied_at']
            }
        }
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
        if hasattr(self, 'matching_service'):
            del self.matching_service
