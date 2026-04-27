import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, StudentProfile, Job, CompanyProfile, MatchHistory, get_session
from config.config import Config
from utils.utils import parse_skills, calculate_salary_avg, to_dict
from datetime import datetime
from sqlalchemy import or_


class MatchingService:
    def __init__(self):
        self.session = get_session()
        self.weights = Config.MATCH_WEIGHTS
        self.degree_levels = Config.DEGREE_LEVELS
    
    def calculate_major_match(self, student_major: str, job_major_required: str) -> float:
        if not student_major or not job_major_required:
            return 0.0
        
        student_major = student_major.lower()
        job_majors = [m.strip().lower() for m in job_major_required.split(',')]
        
        if student_major in job_majors:
            return 1.0
        
        for major in job_majors:
            if student_major in major or major in student_major:
                return 0.7
            
            related_keywords = {
                '计算机': ['软件', '软件工程', '电子信息', '自动化', '通信'],
                '软件': ['计算机', '软件工程', '电子信息', '自动化'],
                '金融': ['经济', '会计', '财务', '投资', '保险'],
                '会计': ['金融', '财务', '审计'],
                '机械': ['自动化', '电子', '电气', '测控'],
                '土木': ['建筑', '工程管理', '造价'],
                '设计': ['艺术', '视觉传达', '平面', '工业设计'],
                '管理': ['工商', '行政', '人力资源', '企业管理'],
                '营销': ['销售', '市场', '商务'],
                '法律': ['法学', '司法'],
                '教育': ['师范', '教学'],
                '医学': ['临床', '护理', '药学', '公共卫生'],
                '生物': ['生命科学', '生物技术', '生物工程'],
                '化学': ['化工', '材料', '应用化学'],
                '数学': ['统计', '应用数学', '信息与计算科学'],
                '物理': ['应用物理', '核物理', '理论物理'],
                '环境': ['环境工程', '环境科学', '给排水'],
                '新闻': ['传播', '媒体', '广告', '中文']
            }
            
            for key, related in related_keywords.items():
                if key in student_major and any(r in major for r in related):
                    return 0.5
                if key in major and any(r in student_major for r in related):
                    return 0.5
        
        return 0.0
    
    def calculate_degree_match(self, student_degree: str, job_degree_required: str) -> float:
        if not student_degree or not job_degree_required:
            return 0.0
        
        student_level = self.degree_levels.get(student_degree, 0)
        job_level = self.degree_levels.get(job_degree_required, 0)
        
        if student_level >= job_level:
            return 1.0
        elif student_level == job_level - 1:
            return 0.5
        else:
            return 0.0
    
    def calculate_skill_match(self, student_skills: str, job_skills_required: str) -> float:
        if not student_skills or not job_skills_required:
            return 0.0
        
        student_skill_list = parse_skills(student_skills)
        job_skill_list = parse_skills(job_skills_required)
        
        if not student_skill_list or not job_skill_list:
            return 0.0
        
        matched_count = 0
        partial_match_count = 0
        
        for job_skill in job_skill_list:
            if job_skill in student_skill_list:
                matched_count += 1
            else:
                for student_skill in student_skill_list:
                    if job_skill in student_skill or student_skill in job_skill:
                        partial_match_count += 0.5
                        break
        
        total_score = matched_count + partial_match_count
        max_possible = len(job_skill_list)
        
        if max_possible == 0:
            return 0.0
        
        match_ratio = total_score / max_possible
        return min(match_ratio, 1.0)
    
    def calculate_city_match(self, student_city: str, job_city: str) -> float:
        if not student_city or not job_city:
            return 0.0
        
        student_city = student_city.lower()
        job_city = job_city.lower()
        
        if student_city == job_city:
            return 1.0
        elif student_city == '全国' or job_city == '全国':
            return 0.7
        else:
            related_cities = {
                '北京': ['天津', '石家庄', '唐山', '秦皇岛'],
                '上海': ['苏州', '杭州', '无锡', '南京', '宁波'],
                '广州': ['深圳', '东莞', '佛山', '惠州', '珠海'],
                '深圳': ['广州', '东莞', '惠州', '佛山'],
                '杭州': ['上海', '苏州', '宁波', '南京'],
                '南京': ['上海', '苏州', '杭州', '无锡'],
                '成都': ['重庆', '西安', '武汉'],
                '武汉': ['长沙', '郑州', '合肥'],
                '西安': ['成都', '重庆', '郑州']
            }
            
            if student_city in related_cities and job_city in related_cities[student_city]:
                return 0.6
            elif job_city in related_cities and student_city in related_cities[job_city]:
                return 0.6
            
            return 0.3
    
    def calculate_salary_match(self, student_salary_min: int, student_salary_max: int,
                                 job_salary_min: int, job_salary_max: int) -> float:
        student_avg = calculate_salary_avg(student_salary_min, student_salary_max)
        job_avg = calculate_salary_avg(job_salary_min, job_salary_max)
        
        if student_avg == 0 or job_avg == 0:
            return 0.0
        
        if job_avg >= student_avg:
            return 1.0
        elif job_avg >= student_avg * 0.8:
            ratio = job_avg / student_avg
            return 0.5 + 0.5 * (ratio - 0.8) / 0.2
        elif job_avg >= student_avg * 0.5:
            ratio = job_avg / student_avg
            return 0.2 + 0.3 * (ratio - 0.5) / 0.3
        else:
            return 0.1
    
    def calculate_experience_match(self, student_experience: str, job_experience_required: str) -> float:
        if not student_experience:
            return 0.0
        
        if not job_experience_required:
            return 0.0
        
        experience_keywords = {
            '1-3年': ['1年', '2年', '3年', '一到三年'],
            '3-5年': ['3年', '4年', '5年', '三到五年'],
            '5年以上': ['5年', '五年', '资深'],
            '应届生': ['应届', '毕业', '实习'],
            '不限': ['不限', '无要求']
        }
        
        experience_level = 0
        student_exp_lower = student_experience.lower()
        
        if '实习' in student_exp_lower or '实习经历' in student_exp_lower:
            experience_level = 1
        if '项目' in student_exp_lower:
            experience_level = max(experience_level, 1)
        if '全职' in student_exp_lower or '工作' in student_exp_lower:
            experience_level = 2
        
        job_exp_lower = job_experience_required.lower()
        
        if '不限' in job_exp_lower or '无要求' in job_exp_lower:
            return 1.0
        elif '应届生' in job_exp_lower or '应届' in job_exp_lower or '实习' in job_exp_lower:
            return 1.0
        elif '1-3年' in job_exp_lower or '一到三年' in job_exp_lower:
            if experience_level >= 1:
                return 1.0
            else:
                return 0.5
        elif '3-5年' in job_exp_lower or '三到五年' in job_exp_lower:
            if experience_level >= 2:
                return 1.0
            elif experience_level >= 1:
                return 0.7
            else:
                return 0.3
        elif '5年以上' in job_exp_lower or '五年以上' in job_exp_lower:
            if experience_level >= 2:
                return 0.8
            else:
                return 0.4
        
        return 0.0
    
    def calculate_match_score(self, student_profile: StudentProfile, job: Job) -> dict:
        scores = {}
        
        scores['major'] = self.calculate_major_match(
            student_profile.major, job.major_required
        )
        
        scores['degree'] = self.calculate_degree_match(
            student_profile.degree, job.degree_required
        )
        
        scores['skill'] = self.calculate_skill_match(
            student_profile.skills, job.skills_required
        )
        
        scores['city'] = self.calculate_city_match(
            student_profile.city, job.city
        )
        
        scores['salary'] = self.calculate_salary_match(
            student_profile.expected_salary_min,
            student_profile.expected_salary_max,
            job.salary_min,
            job.salary_max
        )
        
        scores['experience'] = self.calculate_experience_match(
            student_profile.internship_experience,
            job.work_experience_required
        )
        
        total_score = (
            scores['major'] * self.weights['major'] +
            scores['degree'] * self.weights['degree'] +
            scores['skill'] * self.weights['skill'] +
            scores['city'] * self.weights['city'] +
            scores['salary'] * self.weights['salary'] +
            scores['experience'] * self.weights['experience']
        )
        
        return {
            'total_score': round(total_score * 100, 2),
            'breakdown': {
                'major': round(scores['major'] * 100, 2),
                'degree': round(scores['degree'] * 100, 2),
                'skill': round(scores['skill'] * 100, 2),
                'city': round(scores['city'] * 100, 2),
                'salary': round(scores['salary'] * 100, 2),
                'experience': round(scores['experience'] * 100, 2)
            },
            'weights': self.weights
        }
    
    def is_profile_complete_for_matching(self, profile: StudentProfile) -> tuple:
        required_fields = Config.REQUIRED_PROFILE_FIELDS
        
        missing_fields = []
        for field, name in required_fields.items():
            value = getattr(profile, field)
            if value is None or value == '':
                missing_fields.append(name)
        
        return len(missing_fields) == 0, missing_fields
    
    def match_student_to_jobs(self, user_id: int, limit: int = 50) -> dict:
        student = self.session.query(User).filter_by(id=user_id).first()
        if not student or not student.student_profile:
            return {'success': False, 'message': '学生信息不存在'}
        
        profile = student.student_profile
        
        is_complete, missing_fields = self.is_profile_complete_for_matching(profile)
        if not is_complete:
            missing_fields_str = '、'.join(missing_fields)
            return {
                'success': False,
                'message': f'请先完善简历信息才能获取推荐岗位。缺少：{missing_fields_str}',
                'missing_fields': missing_fields
            }
        
        jobs = self.session.query(Job).filter_by(status='approved').all()
        
        match_results = []
        for job in jobs:
            match_result = self.calculate_match_score(profile, job)
            
            if match_result['total_score'] >= Config.MINIMUM_MATCH_SCORE:
                match_results.append({
                    'job': job,
                    'match_score': match_result['total_score'],
                    'breakdown': match_result['breakdown']
                })
            
            match_history = MatchHistory(
                student_id=user_id,
                job_id=job.id,
                match_score=match_result['total_score'],
                major_score=match_result['breakdown']['major'],
                degree_score=match_result['breakdown']['degree'],
                skill_score=match_result['breakdown']['skill'],
                city_score=match_result['breakdown']['city'],
                salary_score=match_result['breakdown']['salary'],
                experience_score=match_result['breakdown']['experience']
            )
            self.session.add(match_history)
        
        try:
            self.session.commit()
        except:
            self.session.rollback()
        
        match_results.sort(key=lambda x: x['match_score'], reverse=True)
        matched_jobs = match_results[:limit]
        
        result_list = []
        for item in matched_jobs:
            job_data = to_dict(item['job'])
            if item['job'].company:
                job_data['company_name'] = item['job'].company.company_name
            result_list.append({
                'job': job_data,
                'match_score': item['match_score'],
                'match_breakdown': item['breakdown']
            })
        
        return {
            'success': True,
            'data': {
                'matched_jobs': result_list,
                'total_matched': len(matched_jobs),
                'minimum_match_score': Config.MINIMUM_MATCH_SCORE
            }
        }
    
    def get_recommended_jobs(self, user_id: int, page: int = 1, page_size: int = 10) -> dict:
        match_result = self.match_student_to_jobs(user_id, limit=100)
        
        if not match_result['success']:
            return match_result
        
        matched_jobs = match_result['data']['matched_jobs']
        
        total = len(matched_jobs)
        total_pages = (total + page_size - 1) // page_size
        
        start = (page - 1) * page_size
        end = start + page_size
        paginated_jobs = matched_jobs[start:end]
        
        return {
            'success': True,
            'data': {
                'jobs': paginated_jobs,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total': total,
                    'total_pages': total_pages
                }
            }
        }
    
    def get_job_match_detail(self, user_id: int, job_id: int) -> dict:
        student = self.session.query(User).filter_by(id=user_id).first()
        if not student or not student.student_profile:
            return {'success': False, 'message': '学生信息不存在'}
        
        job = self.session.query(Job).filter_by(id=job_id).first()
        if not job:
            return {'success': False, 'message': '岗位不存在'}
        
        match_result = self.calculate_match_score(student.student_profile, job)
        
        return {
            'success': True,
            'data': {
                'match_score': match_result['total_score'],
                'match_breakdown': match_result['breakdown'],
                'weights': match_result['weights'],
                'student_info': {
                    'major': student.student_profile.major,
                    'degree': student.student_profile.degree,
                    'skills': student.student_profile.skills,
                    'city': student.student_profile.city,
                    'expected_salary_min': student.student_profile.expected_salary_min,
                    'expected_salary_max': student.student_profile.expected_salary_max,
                    'internship_experience': student.student_profile.internship_experience
                },
                'job_info': {
                    'major_required': job.major_required,
                    'degree_required': job.degree_required,
                    'skills_required': job.skills_required,
                    'city': job.city,
                    'salary_min': job.salary_min,
                    'salary_max': job.salary_max,
                    'work_experience_required': job.work_experience_required
                }
            }
        }
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
