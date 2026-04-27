class Config:
    SECRET_KEY = 'campus_recruitment_secret_key_2024'
    
    MATCH_WEIGHTS = {
        'major': 0.25,
        'degree': 0.20,
        'skill': 0.25,
        'city': 0.10,
        'salary': 0.10,
        'experience': 0.10
    }
    
    MINIMUM_MATCH_SCORE = 30.0
    
    REQUIRED_PROFILE_FIELDS = {
        'major': '专业',
        'degree': '学历',
        'skills': '技能',
        'city': '意向城市'
    }
    
    APPLICATION_STATUS = {
        'pending': '待处理',
        'reviewing': '审核中',
        'interview': '面试中',
        'offer': '已录用',
        'rejected': '已拒绝'
    }
    
    VERIFICATION_STATUS = {
        'pending': '待审核',
        'approved': '已通过',
        'rejected': '已拒绝'
    }
    
    DEGREE_LEVELS = {
        '专科': 1,
        '本科': 2,
        '硕士': 3,
        '博士': 4
    }
    
    JOB_TYPES = [
        '全职', '兼职', '实习', '校招'
    ]
    
    INDUSTRIES = [
        '互联网', '金融', '教育', '医疗', '制造业',
        '房地产', '贸易', '物流', '咨询', '传媒',
        '能源', '化工', '建筑', '农业', '服务业'
    ]
    
    CITIES = [
        '北京', '上海', '广州', '深圳', '杭州', '南京',
        '成都', '武汉', '西安', '重庆', '苏州', '天津',
        '长沙', '郑州', '青岛', '大连', '沈阳', '济南',
        '宁波', '无锡', '合肥', '福州', '厦门', '昆明',
        '贵阳', '南宁', '海口', '全国'
    ]
