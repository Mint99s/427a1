import hashlib
from datetime import datetime, timedelta
import json
import re


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed_password: str) -> bool:
    return hash_password(password) == hashed_password


def parse_skills(skills_text: str) -> list:
    if not skills_text:
        return []
    skills = re.split(r'[，,；;\s]+', skills_text.strip())
    return [s.strip().lower() for s in skills if s.strip()]


def calculate_salary_avg(min_salary, max_salary) -> float:
    def safe_int(value):
        if value is None or value == '' or value == 'None':
            return 0
        try:
            return int(value)
        except (ValueError, TypeError):
            return 0
    
    min_val = safe_int(min_salary)
    max_val = safe_int(max_salary)
    
    if min_val > 0 and max_val > 0:
        return (min_val + max_val) / 2
    elif min_val > 0:
        return min_val
    elif max_val > 0:
        return max_val
    return 0


def format_datetime(dt: datetime) -> str:
    if not dt:
        return ''
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def format_date(dt: datetime) -> str:
    if not dt:
        return ''
    return dt.strftime('%Y-%m-%d')


def json_serial(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


def to_dict(obj, exclude: list = None) -> dict:
    if exclude is None:
        exclude = []
    
    data = {}
    for column in obj.__table__.columns:
        key = column.name
        if key not in exclude:
            value = getattr(obj, key)
            if isinstance(value, datetime):
                value = format_datetime(value)
            data[key] = value
    return data


def generate_id(prefix: str = '') -> str:
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S%f')
    return f"{prefix}{timestamp}" if prefix else timestamp


def validate_email(email: str) -> bool:
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


def validate_phone(phone: str) -> bool:
    pattern = r'^1[3-9]\d{9}$'
    return re.match(pattern, phone) is not None


def calculate_age(birth_date: datetime) -> int:
    today = datetime.now()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age
