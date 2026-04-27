from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'campus_recruitment.db')

engine = create_engine(f'sqlite:///{DB_PATH}')
Base = declarative_base()
Session = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(200), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    is_active = Column(Boolean, default=True)
    
    student_profile = relationship('StudentProfile', back_populates='user', uselist=False, foreign_keys='StudentProfile.user_id')
    company_profile = relationship('CompanyProfile', back_populates='user', uselist=False, foreign_keys='CompanyProfile.user_id')
    applications = relationship('Application', back_populates='student', foreign_keys='Application.student_id')
    favorites = relationship('Favorite', back_populates='student', foreign_keys='Favorite.student_id')


class StudentProfile(Base):
    __tablename__ = 'student_profiles'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True)
    name = Column(String(50))
    gender = Column(String(10))
    phone = Column(String(20))
    university = Column(String(100))
    major = Column(String(100))
    degree = Column(String(50))
    graduation_year = Column(Integer)
    skills = Column(Text)
    city = Column(String(50))
    expected_salary_min = Column(Integer)
    expected_salary_max = Column(Integer)
    internship_experience = Column(Text)
    project_experience = Column(Text)
    self_introduction = Column(Text)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    user = relationship('User', back_populates='student_profile')


class CompanyProfile(Base):
    __tablename__ = 'company_profiles'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True)
    company_name = Column(String(100))
    industry = Column(String(100))
    scale = Column(String(50))
    address = Column(String(200))
    contact_person = Column(String(50))
    contact_phone = Column(String(20))
    description = Column(Text)
    website = Column(String(200))
    logo = Column(String(200))
    status = Column(String(20), default='pending')
    verified_at = Column(DateTime)
    verified_by = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.now)
    
    user = relationship('User', back_populates='company_profile', foreign_keys=[user_id])
    jobs = relationship('Job', back_populates='company')


class Job(Base):
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('company_profiles.id'))
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    requirements = Column(Text, nullable=False)
    major_required = Column(String(200))
    degree_required = Column(String(50))
    skills_required = Column(Text)
    city = Column(String(50))
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    job_type = Column(String(50))
    work_experience_required = Column(String(50))
    positions = Column(Integer, default=1)
    status = Column(String(20), default='pending')
    view_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    expires_at = Column(DateTime)
    
    company = relationship('CompanyProfile', back_populates='jobs')
    applications = relationship('Application', back_populates='job')
    favorites = relationship('Favorite', back_populates='job')


class Application(Base):
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    job_id = Column(Integer, ForeignKey('jobs.id'))
    status = Column(String(20), default='pending')
    match_score = Column(Float)
    applied_at = Column(DateTime, default=datetime.now)
    reviewed_at = Column(DateTime)
    interview_time = Column(DateTime)
    interview_location = Column(String(200))
    interview_notes = Column(Text)
    reject_reason = Column(Text)
    
    student = relationship('User', back_populates='applications')
    job = relationship('Job', back_populates='applications')


class Favorite(Base):
    __tablename__ = 'favorites'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    job_id = Column(Integer, ForeignKey('jobs.id'))
    created_at = Column(DateTime, default=datetime.now)
    
    student = relationship('User', back_populates='favorites')
    job = relationship('Job', back_populates='favorites')


class Announcement(Base):
    __tablename__ = 'announcements'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'))
    is_top = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)


class MatchHistory(Base):
    __tablename__ = 'match_histories'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('users.id'))
    job_id = Column(Integer, ForeignKey('jobs.id'))
    match_score = Column(Float, nullable=False)
    major_score = Column(Float, default=0)
    degree_score = Column(Float, default=0)
    skill_score = Column(Float, default=0)
    city_score = Column(Float, default=0)
    salary_score = Column(Float, default=0)
    experience_score = Column(Float, default=0)
    matched_at = Column(DateTime, default=datetime.now)


def init_db():
    Base.metadata.create_all(engine)
    print("Database initialized successfully!")


def get_session():
    return Session()


if __name__ == '__main__':
    init_db()
