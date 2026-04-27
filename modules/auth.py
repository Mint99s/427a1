import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import User, StudentProfile, CompanyProfile, get_session
from utils.utils import hash_password, verify_password, validate_email
from datetime import datetime


class AuthService:
    def __init__(self):
        self.session = get_session()
        self.current_user = None
    
    def register(self, username: str, password: str, email: str, role: str, **kwargs) -> dict:
        if not username or not password or not email:
            return {'success': False, 'message': '用户名、密码和邮箱不能为空'}
        
        if len(username) < 2 or len(username) > 50:
            return {'success': False, 'message': '用户名长度应在2-50个字符之间'}
        
        if len(password) < 6:
            return {'success': False, 'message': '密码长度不能少于6个字符'}
        
        if not validate_email(email):
            return {'success': False, 'message': '邮箱格式不正确'}
        
        if role not in ['student', 'company', 'admin']:
            return {'success': False, 'message': '角色类型错误'}
        
        existing_user = self.session.query(User).filter_by(username=username).first()
        if existing_user:
            return {'success': False, 'message': '用户名已存在'}
        
        existing_email = self.session.query(User).filter_by(email=email).first()
        if existing_email:
            return {'success': False, 'message': '邮箱已被注册'}
        
        try:
            user = User(
                username=username,
                password=hash_password(password),
                email=email,
                role=role
            )
            self.session.add(user)
            self.session.flush()
            
            if role == 'student':
                profile = StudentProfile(user_id=user.id)
                self.session.add(profile)
            elif role == 'company':
                company_name = kwargs.get('company_name', '')
                profile = CompanyProfile(
                    user_id=user.id,
                    company_name=company_name
                )
                self.session.add(profile)
            
            self.session.commit()
            return {'success': True, 'message': '注册成功', 'user_id': user.id}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'注册失败: {str(e)}'}
    
    def login(self, username: str, password: str) -> dict:
        if not username or not password:
            return {'success': False, 'message': '用户名和密码不能为空'}
        
        user = self.session.query(User).filter_by(username=username).first()
        
        if not user:
            user = self.session.query(User).filter_by(email=username).first()
        
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        if not verify_password(password, user.password):
            return {'success': False, 'message': '密码错误'}
        
        if not user.is_active:
            return {'success': False, 'message': '账号已被禁用'}
        
        self.current_user = user
        return {
            'success': True,
            'message': '登录成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'created_at': user.created_at
            }
        }
    
    def logout(self):
        self.current_user = None
        return {'success': True, 'message': '已退出登录'}
    
    def get_current_user(self):
        return self.current_user
    
    def get_user_by_id(self, user_id: int) -> dict:
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'created_at': user.created_at,
            'is_active': user.is_active
        }
        
        if user.role == 'student' and user.student_profile:
            user_data['profile'] = {
                'name': user.student_profile.name,
                'university': user.student_profile.university,
                'major': user.student_profile.major,
                'degree': user.student_profile.degree,
                'city': user.student_profile.city
            }
        elif user.role == 'company' and user.company_profile:
            user_data['profile'] = {
                'company_name': user.company_profile.company_name,
                'industry': user.company_profile.industry,
                'status': user.company_profile.status
            }
        
        return {'success': True, 'data': user_data}
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> dict:
        if len(new_password) < 6:
            return {'success': False, 'message': '新密码长度不能少于6个字符'}
        
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        if not verify_password(old_password, user.password):
            return {'success': False, 'message': '原密码错误'}
        
        try:
            user.password = hash_password(new_password)
            self.session.commit()
            return {'success': True, 'message': '密码修改成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'密码修改失败: {str(e)}'}
    
    def update_email(self, user_id: int, new_email: str, password: str) -> dict:
        if not validate_email(new_email):
            return {'success': False, 'message': '邮箱格式不正确'}
        
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            return {'success': False, 'message': '用户不存在'}
        
        if not verify_password(password, user.password):
            return {'success': False, 'message': '密码错误'}
        
        existing_email = self.session.query(User).filter_by(email=new_email).first()
        if existing_email and existing_email.id != user_id:
            return {'success': False, 'message': '该邮箱已被使用'}
        
        try:
            user.email = new_email
            self.session.commit()
            return {'success': True, 'message': '邮箱修改成功'}
        except Exception as e:
            self.session.rollback()
            return {'success': False, 'message': f'邮箱修改失败: {str(e)}'}
    
    def check_username_exists(self, username: str) -> bool:
        user = self.session.query(User).filter_by(username=username).first()
        return user is not None
    
    def check_email_exists(self, email: str) -> bool:
        user = self.session.query(User).filter_by(email=email).first()
        return user is not None
    
    def __del__(self):
        if hasattr(self, 'session') and self.session:
            self.session.close()
