import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, StudentProfile, Job, CompanyProfile, get_session
from utils.utils import to_dict
from datetime import datetime
from sqlalchemy import or_, and_


class StudentService:
    def __init__(self):
        self.session = get_session()
    
    def get_student_profile(self, user_id: int) -> dict:
        profile = self.session.query(StudentProfile).filter_by(user_id=user_id).first()
        if not profile:
            return {'success': False, 'message': '学生简历不存在'}
        
        return {'success': True, 'data': to_dict(profile)}
    
    def update_student_profile(self, user_id: int, **kwargs) -> dict:
        profile = self.session.query(StudentProfile).filter_by(user_id=user_id).first()
        if not profile:
            return {'success': False, 'message': '学生简历不存在'}
        
        allowed_fields = [
            'name', 'gender', 'phone', 'university', 'major', 'degree',
            'graduation_year', 'skills', 'city', 'expected_salary_min',
            'expected_salary_max', 'internship_experience', 'project_experience',
            'self_introduction'
        ]
        
        try:
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(profile, key, value)
            profile.updated_at = datetime.now()
            self.session.commit()
            return {'success': True, 'message': '简历更新成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'简历更新失败: {str(e)}'}
    
    def get_job_list(self, page: int = 1, page_size: int = 10, **filters) -> dict:
        query = self.session.query(Job).filter_by(status='approved')
        
        if filters.get('keyword'):
            keyword = filters['keyword']
            query = query.filter(
                or_(
                    Job.title.like(f'%{keyword}%'),
                    Job.description.like(f'%{keyword}%'),
                    Job.requirements.like(f'%{keyword}%')
                )
            )
        
        if filters.get('city'):
            query = query.filter(Job.city == filters['city'])
        
        if filters.get('major'):
            query = query.filter(Job.major_required.like(f'%{filters["major"]}%'))
        
        if filters.get('degree'):
            query = query.filter(Job.degree_required == filters['degree'])
        
        if filters.get('salary_min'):
            query = query.filter(Job.salary_min >= filters['salary_min'])
        
        if filters.get('salary_max'):
            query = query.filter(Job.salary_max <= filters['salary_max'])
        
        if filters.get('job_type'):
            query = query.filter(Job.job_type == filters['job_type'])
        
        if filters.get('industry'):
            query = query.join(CompanyProfile).filter(
                CompanyProfile.industry == filters['industry']
            )
        
        total = query.count()
        total_pages = (total + page_size - 1) // page_size
        
        jobs = query.order_by(Job.created_at.desc()).offset(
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
    
    def get_job_detail(self, job_id: int) -> dict:
        job = self.session.query(Job).filter_by(id=job_id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在'}
        
        try:
            job.view_count += 1
            self.session.commit()
        except:
            pass
        
        job_data = to_dict(job)
        if job.company:
            job_data['company'] = to_dict(job.company)
        
        return {'success': True, 'data': job_data}
    
    def search_jobs(self, keyword: str, page: int = 1, page_size: int = 10) -> dict:
        return self.get_job_list(page, page_size, keyword=keyword)
    
    def filter_jobs(self, filters: dict, page: int = 1, page_size: int = 10) -> dict:
        return self.get_job_list(page, page_size, **filters)
    
    def get_recommended_jobs(self, user_id: int, page: int = 1, page_size: int = 10) -> dict:
        from modules.matching import MatchingService
        
        matching_service = MatchingService()
        result = matching_service.get_recommended_jobs(user_id, page, page_size)
        
        return result
    
    def is_profile_complete(self, user_id: int) -> dict:
        profile = self.session.query(StudentProfile).filter_by(user_id=user_id).first()
        if not profile:
            return {'success': True, 'data': {'complete': False, 'missing_fields': ['基本信息']}}
        
        required_fields = {
            'name': '姓名',
            'phone': '手机号',
            'university': '学校',
            'major': '专业',
            'degree': '学历',
            'skills': '技能',
            'city': '意向城市'
        }
        
        missing_fields = []
        for field, name in required_fields.items():
            value = getattr(profile, field)
            if value is None or value == '':
                missing_fields.append(name)
        
        return {
            'success': True,
            'data': {
                'complete': len(missing_fields) == 0,
                'missing_fields': missing_fields
            }
        }
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
