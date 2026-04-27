import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.models import (
    get_session, User, StudentProfile, CompanyProfile, Job, 
    Announcement, init_db
)
from modules.auth import AuthService
from modules.admin_service import AdminService
from modules.company_service import CompanyService
from modules.student_service import StudentService
from datetime import datetime


def create_test_students():
    """创建测试学生用户"""
    print("\n正在创建测试学生用户...")
    
    auth = AuthService()
    student_service = StudentService()
    
    students = [
        {
            'username': 'zhangsan',
            'password': '123456',
            'email': 'zhangsan@test.com',
            'profile': {
                'name': '张三',
                'gender': '男',
                'phone': '13800000001',
                'university': '北京大学',
                'major': '计算机科学与技术',
                'degree': '本科',
                'graduation_year': 2024,
                'skills': 'Python, Java, SQL, 机器学习, Django, 算法',
                'city': '北京',
                'expected_salary_min': 15,
                'expected_salary_max': 25,
                'internship_experience': '2023年在百度实习6个月，参与搜索后端开发；2022年在字节跳动实习3个月，参与推荐系统开发',
                'project_experience': '校园招聘系统、在线学习平台、电商推荐系统、社交网络后端',
                'self_introduction': '热爱编程，学习能力强，具有良好的团队协作精神。多次获得奖学金，有丰富的实习和项目经验。'
            }
        },
        {
            'username': 'lisi',
            'password': '123456',
            'email': 'lisi@test.com',
            'profile': {
                'name': '李四',
                'gender': '女',
                'phone': '13800000002',
                'university': '清华大学',
                'major': '软件工程',
                'degree': '硕士',
                'graduation_year': 2025,
                'skills': 'Java, Spring Boot, MySQL, Redis, 微服务, Docker',
                'city': '上海',
                'expected_salary_min': 20,
                'expected_salary_max': 35,
                'internship_experience': '2023年在阿里巴巴实习6个月，参与电商平台后端开发',
                'project_experience': '分布式缓存系统、微服务架构项目、在线支付系统',
                'self_introduction': '硕士在读，研究方向为分布式系统。有丰富的Java开发经验，熟悉微服务架构。'
            }
        },
        {
            'username': 'wangwu',
            'password': '123456',
            'email': 'wangwu@test.com',
            'profile': {
                'name': '王五',
                'gender': '男',
                'phone': '13800000003',
                'university': '复旦大学',
                'major': '金融学',
                'degree': '本科',
                'graduation_year': 2024,
                'skills': 'Python, Excel, 数据分析, 金融建模, SQL, Tableau',
                'city': '深圳',
                'expected_salary_min': 12,
                'expected_salary_max': 20,
                'internship_experience': '2023年在招商银行实习3个月，参与零售银行业务分析',
                'project_experience': '股票预测模型、信用评分系统、客户流失预测',
                'self_introduction': '金融学专业，对数据分析和量化投资有浓厚兴趣。熟练使用Python进行数据分析。'
            }
        },
        {
            'username': 'zhaoliu',
            'password': '123456',
            'email': 'zhaoliu@test.com',
            'profile': {
                'name': '赵六',
                'gender': '男',
                'phone': '13800000004',
                'university': '浙江大学',
                'major': '机械工程',
                'degree': '本科',
                'graduation_year': 2024,
                'skills': 'AutoCAD, SolidWorks, Python, 机械设计, 有限元分析',
                'city': '杭州',
                'expected_salary_min': 10,
                'expected_salary_max': 18,
                'internship_experience': '2023年在吉利汽车实习3个月，参与汽车零部件设计',
                'project_experience': '机械臂控制系统、3D打印原型设计、工业机器人应用',
                'self_introduction': '机械工程专业，熟练使用CAD软件。对智能制造和工业4.0有浓厚兴趣。'
            }
        },
        {
            'username': 'xiaohong',
            'password': '123456',
            'email': 'xiaohong@test.com',
            'profile': {
                'name': '小红',
                'gender': '女',
                'phone': '13800000005',
                'university': '中国传媒大学',
                'major': '广告学',
                'degree': '本科',
                'graduation_year': 2024,
                'skills': 'Photoshop, 文案写作, 市场营销, 新媒体运营, 视频剪辑',
                'city': '广州',
                'expected_salary_min': 8,
                'expected_salary_max': 15,
                'internship_experience': '2023年在奥美广告实习3个月，参与品牌策划',
                'project_experience': '品牌推广方案、社交媒体运营、广告文案撰写',
                'self_introduction': '广告学专业，热爱创意和策划。有丰富的实习经验，熟悉新媒体运营。'
            }
        }
    ]
    
    created_count = 0
    for stu in students:
        result = auth.register(stu['username'], stu['password'], stu['email'], 'student')
        if result['success']:
            user_id = result['user_id']
            student_service.update_student_profile(user_id, **stu['profile'])
            print(f"   ✓ 创建学生: {stu['username']} ({stu['profile']['name']})")
            created_count += 1
        else:
            if '已存在' in result.get('message', ''):
                print(f"   - 学生已存在: {stu['username']}")
            else:
                print(f"   ✗ 创建失败: {stu['username']} - {result.get('message')}")
    
    print(f"\n学生用户创建完成: {created_count} 个新用户")
    return created_count


def create_test_companies():
    """创建测试企业用户"""
    print("\n正在创建测试企业用户...")
    
    auth = AuthService()
    
    companies = [
        {
            'username': 'alibaba',
            'password': '123456',
            'email': 'hr@alibaba.com',
            'company_name': '阿里巴巴集团',
            'profile': {
                'company_name': '阿里巴巴集团',
                'industry': '互联网',
                'scale': '10000人以上',
                'address': '浙江省杭州市余杭区文一西路969号',
                'contact_person': '张经理',
                'contact_phone': '400-800-1688',
                'description': '阿里巴巴集团控股有限公司是以曾担任英语教师的马云为首的18人于1999年在浙江省杭州市创立的公司。阿里巴巴集团经营多项业务，另外也从关联公司的业务和服务中取得经营商业生态系统上的支援。',
                'website': 'www.alibaba.com'
            }
        },
        {
            'username': 'tencent',
            'password': '123456',
            'email': 'hr@tencent.com',
            'company_name': '腾讯科技有限公司',
            'profile': {
                'company_name': '腾讯科技有限公司',
                'industry': '互联网',
                'scale': '10000人以上',
                'address': '深圳市南山区科技园',
                'contact_person': '李经理',
                'contact_phone': '400-666-8888',
                'description': '深圳市腾讯计算机系统有限公司成立于1998年11月，由马化腾、张志东、许晨晔、陈一丹、曾李青五位创始人共同创立。是中国最大的互联网综合服务提供商之一，也是中国服务用户最多的互联网企业之一。',
                'website': 'www.tencent.com'
            }
        },
        {
            'username': 'baidu',
            'password': '123456',
            'email': 'hr@baidu.com',
            'company_name': '百度在线网络技术有限公司',
            'profile': {
                'company_name': '百度在线网络技术有限公司',
                'industry': '互联网',
                'scale': '10000人以上',
                'address': '北京市海淀区上地十街10号',
                'contact_person': '王经理',
                'contact_phone': '400-800-9888',
                'description': '百度是拥有强大互联网基础的领先AI公司。百度愿景是：成为最懂用户，并能帮助人们成长的全球顶级高科技公司。"百度"二字，来自于八百年前南宋词人辛弃疾的一句词：众里寻他千百度。',
                'website': 'www.baidu.com'
            }
        },
        {
            'username': 'huawei',
            'password': '123456',
            'email': 'hr@huawei.com',
            'company_name': '华为技术有限公司',
            'profile': {
                'company_name': '华为技术有限公司',
                'industry': '通信/电子',
                'scale': '10000人以上',
                'address': '深圳市龙岗区坂田华为基地',
                'contact_person': '赵经理',
                'contact_phone': '400-830-8300',
                'description': '华为技术有限公司，成立于1987年，总部位于广东省深圳市龙岗区。华为是全球领先的信息与通信技术（ICT）解决方案供应商，专注于ICT领域，坚持稳健经营、持续创新、开放合作。',
                'website': 'www.huawei.com'
            }
        },
        {
            'username': 'bytedance',
            'password': '123456',
            'email': 'hr@bytedance.com',
            'company_name': '北京字节跳动科技有限公司',
            'profile': {
                'company_name': '北京字节跳动科技有限公司',
                'industry': '互联网',
                'scale': '10000人以上',
                'address': '北京市海淀区知春路甲48号',
                'contact_person': '刘经理',
                'contact_phone': '400-601-0911',
                'description': '北京字节跳动科技有限公司，成立于2012年3月，是最早将人工智能应用于移动互联网场景的科技企业之一，是中国北京的一家信息科技公司。',
                'website': 'www.bytedance.com'
            }
        },
        {
            'username': 'jd',
            'password': '123456',
            'email': 'hr@jd.com',
            'company_name': '京东集团',
            'profile': {
                'company_name': '京东集团',
                'industry': '电子商务',
                'scale': '10000人以上',
                'address': '北京市亦庄经济技术开发区',
                'contact_person': '陈经理',
                'contact_phone': '400-606-5500',
                'description': '京东，中国自营式电商企业，创始人刘强东担任京东集团董事局主席兼首席执行官。旗下设有京东商城、京东金融、拍拍网、京东智能、O2O及海外事业部等。',
                'website': 'www.jd.com'
            }
        },
        {
            'username': 'icbc',
            'password': '123456',
            'email': 'hr@icbc.com',
            'company_name': '中国工商银行',
            'profile': {
                'company_name': '中国工商银行',
                'industry': '金融',
                'scale': '10000人以上',
                'address': '北京市西城区复兴门内大街55号',
                'contact_person': '周经理',
                'contact_phone': '95588',
                'description': '中国工商银行成立于1984年1月1日。总行位于北京复兴门内大街55号，是中央管理的大型国有银行，国家副部级单位。',
                'website': 'www.icbc.com.cn'
            }
        },
        {
            'username': 'sfa',
            'password': '123456',
            'email': 'hr@sfa.com',
            'company_name': '上海汽车集团股份有限公司',
            'profile': {
                'company_name': '上海汽车集团股份有限公司',
                'industry': '汽车/制造业',
                'scale': '10000人以上',
                'address': '上海市威海路489号',
                'contact_person': '吴经理',
                'contact_phone': '021-22011888',
                'description': '上海汽车集团股份有限公司简称"上汽集团"，是国内A股市场最大的汽车上市公司，总股本达到116.83亿股。上汽集团努力把握产业发展趋势，加快创新转型，正在从传统的制造型企业，向为消费者提供移动出行服务与产品的综合供应商发展。',
                'website': 'www.saicmotor.com'
            }
        }
    ]
    
    created_count = 0
    for comp in companies:
        result = auth.register(comp['username'], comp['password'], comp['email'], 'company', company_name=comp['company_name'])
        if result['success']:
            print(f"   ✓ 创建企业: {comp['username']} ({comp['profile']['company_name']})")
            created_count += 1
        else:
            if '已存在' in result.get('message', ''):
                print(f"   - 企业已存在: {comp['username']}")
            else:
                print(f"   ✗ 创建失败: {comp['username']} - {result.get('message')}")
    
    print(f"\n企业用户创建完成: {created_count} 个新用户")
    return created_count


def approve_test_companies():
    """审核通过测试企业"""
    print("\n正在审核测试企业...")
    
    auth = AuthService()
    auth.login('admin', 'admin123')
    admin_id = auth.current_user.id
    
    admin_service = AdminService()
    
    result = admin_service.get_pending_companies(page=1, page_size=100)
    if result['success'] and result['data']['companies']:
        for comp in result['data']['companies']:
            admin_service.verify_company(admin_id, comp['id'], 'approved')
            print(f"   ✓ 审核通过企业: {comp['company_name']}")
        print(f"\n企业审核完成: {len(result['data']['companies'])} 家企业已通过审核")
    else:
        print("   没有待审核的企业")


def create_test_jobs():
    """创建测试岗位"""
    print("\n正在创建测试岗位...")
    
    auth = AuthService()
    company_service = CompanyService()
    
    jobs = [
        {
            'company_username': 'alibaba',
            'jobs': [
                {
                    'title': 'Java后端开发工程师',
                    'description': '负责阿里电商平台核心系统的后端开发与维护，参与系统架构设计与优化。',
                    'requirements': '1. 熟练掌握Java语言，熟悉JVM原理和调优\n2. 熟悉Spring全家桶，有微服务开发经验\n3. 熟悉MySQL、Redis等常用中间件\n4. 有高并发系统开发经验优先',
                    'major_required': '计算机科学与技术,软件工程,电子信息工程',
                    'degree_required': '本科',
                    'skills_required': 'Java, Spring Boot, MySQL, Redis, 微服务',
                    'city': '杭州',
                    'salary_min': 25,
                    'salary_max': 45,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 5
                },
                {
                    'title': '前端开发工程师',
                    'description': '负责淘宝、天猫等核心产品的前端开发，优化用户体验。',
                    'requirements': '1. 熟练掌握HTML、CSS、JavaScript\n2. 熟悉React或Vue框架\n3. 了解Node.js，有全栈开发经验优先\n4. 对用户体验有深刻理解',
                    'major_required': '计算机科学与技术,软件工程',
                    'degree_required': '本科',
                    'skills_required': 'JavaScript, React, Vue, CSS3, HTML5',
                    'city': '杭州',
                    'salary_min': 20,
                    'salary_max': 40,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                },
                {
                    'title': '算法工程师',
                    'description': '负责推荐系统、搜索排序、风控等核心算法的研发与优化。',
                    'requirements': '1. 扎实的机器学习和深度学习基础\n2. 熟悉常用算法框架（TensorFlow、PyTorch等）\n3. 有推荐系统、NLP、CV任一方向经验优先\n4. 熟练掌握Python',
                    'major_required': '计算机科学与技术,数学,统计学',
                    'degree_required': '硕士',
                    'skills_required': 'Python, 机器学习, 深度学习, TensorFlow, PyTorch',
                    'city': '杭州',
                    'salary_min': 30,
                    'salary_max': 50,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                },
                {
                    'title': '数据分析师',
                    'description': '负责业务数据分析，为业务决策提供数据支持。',
                    'requirements': '1. 熟练掌握SQL，有复杂查询优化经验\n2. 熟悉Python或R进行数据分析\n3. 了解数据可视化工具（Tableau、FineBI等）\n4. 良好的业务理解能力',
                    'major_required': '统计学,数学,计算机科学与技术,金融学',
                    'degree_required': '本科',
                    'skills_required': 'SQL, Python, 数据分析, Excel, Tableau',
                    'city': '杭州',
                    'salary_min': 18,
                    'salary_max': 30,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 2
                }
            ]
        },
        {
            'company_username': 'tencent',
            'jobs': [
                {
                    'title': 'C++开发工程师（游戏方向）',
                    'description': '参与王者荣耀、和平精英等游戏的服务器开发。',
                    'requirements': '1. 熟练掌握C++语言\n2. 熟悉网络编程、多线程编程\n3. 有游戏开发经验优先\n4. 热爱游戏行业',
                    'major_required': '计算机科学与技术,软件工程',
                    'degree_required': '本科',
                    'skills_required': 'C++, 网络编程, 多线程, 游戏开发',
                    'city': '深圳',
                    'salary_min': 25,
                    'salary_max': 45,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 6
                },
                {
                    'title': '产品经理',
                    'description': '负责微信、QQ等产品的需求分析和产品设计。',
                    'requirements': '1. 优秀的逻辑思维和沟通能力\n2. 有互联网产品实习经验优先\n3. 熟练使用Axure、XMind等工具\n4. 对用户体验敏感',
                    'major_required': '计算机科学与技术,软件工程,工商管理',
                    'degree_required': '本科',
                    'skills_required': '产品设计, Axure, XMind, 需求分析',
                    'city': '深圳',
                    'salary_min': 20,
                    'salary_max': 35,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                },
                {
                    'title': '安全工程师',
                    'description': '负责腾讯安全体系建设，漏洞挖掘与防护。',
                    'requirements': '1. 熟悉Web安全原理与防护\n2. 有CTF比赛经验或漏洞挖掘经验优先\n3. 熟悉渗透测试流程\n4. 良好的编程能力',
                    'major_required': '计算机科学与技术,信息安全',
                    'degree_required': '本科',
                    'skills_required': '渗透测试, Web安全, CTF, Python',
                    'city': '深圳',
                    'salary_min': 28,
                    'salary_max': 48,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 2
                }
            ]
        },
        {
            'company_username': 'baidu',
            'jobs': [
                {
                    'title': '搜索算法工程师',
                    'description': '负责百度搜索核心算法的研发与优化。',
                    'requirements': '1. 扎实的信息检索、NLP基础\n2. 熟悉深度学习在搜索中的应用\n3. 有大规模机器学习经验\n4. 优秀的C++/Python编程能力',
                    'major_required': '计算机科学与技术,数学',
                    'degree_required': '硕士',
                    'skills_required': '信息检索, NLP, 深度学习, Python, C++',
                    'city': '北京',
                    'salary_min': 30,
                    'salary_max': 50,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                },
                {
                    'title': '自动驾驶算法工程师',
                    'description': '参与阿波罗自动驾驶项目的算法研发。',
                    'requirements': '1. 扎实的计算机视觉或SLAM基础\n2. 熟悉自动驾驶相关算法\n3. 有ROS或自动驾驶框架经验优先\n4. 熟练掌握C++',
                    'major_required': '计算机科学与技术,自动化,机械工程',
                    'degree_required': '硕士',
                    'skills_required': '计算机视觉, SLAM, 自动驾驶, C++, ROS',
                    'city': '北京',
                    'salary_min': 35,
                    'salary_max': 55,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                },
                {
                    'title': 'Python开发工程师',
                    'description': '负责百度AI平台的后端开发。',
                    'requirements': '1. 熟练掌握Python语言\n2. 熟悉Django或Flask框架\n3. 了解机器学习相关知识\n4. 良好的系统设计能力',
                    'major_required': '计算机科学与技术,软件工程',
                    'degree_required': '本科',
                    'skills_required': 'Python, Django, 机器学习, MySQL',
                    'city': '北京',
                    'salary_min': 20,
                    'salary_max': 35,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 5
                }
            ]
        },
        {
            'company_username': 'huawei',
            'jobs': [
                {
                    'title': '嵌入式开发工程师',
                    'description': '负责通信设备的嵌入式软件开发。',
                    'requirements': '1. 熟练掌握C语言\n2. 熟悉嵌入式操作系统（RTOS、Linux）\n3. 了解硬件原理，有硬件调试经验优先\n4. 熟悉通信协议',
                    'major_required': '电子信息工程,通信工程,自动化',
                    'degree_required': '本科',
                    'skills_required': 'C语言, 嵌入式, Linux, 通信协议',
                    'city': '深圳',
                    'salary_min': 20,
                    'salary_max': 35,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 8
                },
                {
                    'title': '机械设计工程师',
                    'description': '负责通信设备的结构设计与机械优化。',
                    'requirements': '1. 熟练使用AutoCAD、SolidWorks等设计软件\n2. 熟悉机械设计原理\n3. 有有限元分析经验优先\n4. 了解材料特性和加工工艺',
                    'major_required': '机械工程,机械设计制造及其自动化',
                    'degree_required': '本科',
                    'skills_required': 'AutoCAD, SolidWorks, 机械设计, 有限元分析',
                    'city': '深圳',
                    'salary_min': 15,
                    'salary_max': 25,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                },
                {
                    'title': 'Java开发工程师',
                    'description': '负责企业级应用的后端开发。',
                    'requirements': '1. 熟练掌握Java语言\n2. 熟悉Spring框架\n3. 熟悉企业级中间件\n4. 有大型系统开发经验优先',
                    'major_required': '计算机科学与技术,软件工程',
                    'degree_required': '本科',
                    'skills_required': 'Java, Spring, 企业级开发, MySQL',
                    'city': '深圳',
                    'salary_min': 22,
                    'salary_max': 38,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 6
                }
            ]
        },
        {
            'company_username': 'bytedance',
            'jobs': [
                {
                    'title': 'Go开发工程师',
                    'description': '负责抖音、今日头条等产品的后端服务开发。',
                    'requirements': '1. 熟练掌握Go语言\n2. 熟悉微服务架构\n3. 有高并发系统开发经验\n4. 良好的系统设计能力',
                    'major_required': '计算机科学与技术,软件工程',
                    'degree_required': '本科',
                    'skills_required': 'Go, 微服务, 高并发, Redis, MySQL',
                    'city': '北京',
                    'salary_min': 25,
                    'salary_max': 45,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 5
                },
                {
                    'title': '推荐算法工程师',
                    'description': '负责抖音推荐系统的算法研发。',
                    'requirements': '1. 扎实的机器学习和推荐系统基础\n2. 熟悉深度学习推荐算法\n3. 有大规模推荐系统经验优先\n4. 熟练掌握Python',
                    'major_required': '计算机科学与技术,数学,统计学',
                    'degree_required': '硕士',
                    'skills_required': '推荐系统, 机器学习, 深度学习, Python',
                    'city': '北京',
                    'salary_min': 30,
                    'salary_max': 50,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                },
                {
                    'title': '内容运营专员',
                    'description': '负责平台内容生态建设和运营。',
                    'requirements': '1. 对内容敏感，有良好的审美\n2. 熟悉短视频平台规则\n3. 有新媒体运营经验优先\n4. 良好的数据分析能力',
                    'major_required': '广告学,新闻学,传播学,汉语言文学',
                    'degree_required': '本科',
                    'skills_required': '内容运营, 短视频, 数据分析, Excel',
                    'city': '北京',
                    'salary_min': 10,
                    'salary_max': 20,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                }
            ]
        },
        {
            'company_username': 'jd',
            'jobs': [
                {
                    'title': '物流系统开发工程师',
                    'description': '负责京东物流系统的开发与优化。',
                    'requirements': '1. 熟练掌握Java或Python\n2. 熟悉物流业务优先\n3. 有大数据处理经验\n4. 良好的系统设计能力',
                    'major_required': '计算机科学与技术,软件工程,物流管理',
                    'degree_required': '本科',
                    'skills_required': 'Java, Python, 大数据, MySQL',
                    'city': '北京',
                    'salary_min': 20,
                    'salary_max': 35,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                },
                {
                    'title': '供应链管理专员',
                    'description': '负责京东供应链的优化与管理。',
                    'requirements': '1. 了解供应链管理知识\n2. 有数据分析能力\n3. 良好的沟通协调能力\n4. 有相关实习经验优先',
                    'major_required': '物流管理,工商管理,市场营销',
                    'degree_required': '本科',
                    'skills_required': '供应链管理, 数据分析, Excel',
                    'city': '北京',
                    'salary_min': 10,
                    'salary_max': 18,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                }
            ]
        },
        {
            'company_username': 'icbc',
            'jobs': [
                {
                    'title': '金融科技岗',
                    'description': '负责银行核心系统的开发与维护。',
                    'requirements': '1. 熟悉Java或C++开发\n2. 了解金融业务优先\n3. 有数据库开发经验\n4. 良好的团队协作能力',
                    'major_required': '计算机科学与技术,软件工程,金融学',
                    'degree_required': '本科',
                    'skills_required': 'Java, C++, 数据库, 金融知识',
                    'city': '北京',
                    'salary_min': 15,
                    'salary_max': 25,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 10
                },
                {
                    'title': '数据分析岗',
                    'description': '负责银行业务数据分析和风险建模。',
                    'requirements': '1. 熟练掌握SQL和Python\n2. 熟悉数据分析和建模方法\n3. 有金融相关经验优先\n4. 良好的统计基础',
                    'major_required': '统计学,数学,金融学,计算机科学与技术',
                    'degree_required': '本科',
                    'skills_required': 'SQL, Python, 数据分析, 风险建模',
                    'city': '北京',
                    'salary_min': 12,
                    'salary_max': 20,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 6
                },
                {
                    'title': '客户经理岗',
                    'description': '负责客户关系维护和业务拓展。',
                    'requirements': '1. 良好的沟通能力和服务意识\n2. 了解金融产品知识\n3. 有销售或客户服务经验优先\n4. 积极主动，抗压能力强',
                    'major_required': '金融学,经济学,市场营销,工商管理',
                    'degree_required': '本科',
                    'skills_required': '客户关系, 金融知识, 沟通能力',
                    'city': '北京',
                    'salary_min': 8,
                    'salary_max': 15,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 8
                }
            ]
        },
        {
            'company_username': 'sfa',
            'jobs': [
                {
                    'title': '汽车研发工程师',
                    'description': '参与新能源汽车的研发工作。',
                    'requirements': '1. 熟悉汽车构造和原理\n2. 有汽车相关实习经验优先\n3. 熟练使用CAD等设计软件\n4. 了解新能源汽车技术',
                    'major_required': '车辆工程,机械工程,自动化',
                    'degree_required': '本科',
                    'skills_required': '汽车设计, CAD, 新能源技术',
                    'city': '上海',
                    'salary_min': 15,
                    'salary_max': 25,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 5
                },
                {
                    'title': '智能制造工程师',
                    'description': '负责智能制造生产线的优化与维护。',
                    'requirements': '1. 熟悉工业自动化和智能制造\n2. 了解PLC编程\n3. 有机器人应用经验优先\n4. 良好的问题解决能力',
                    'major_required': '机械工程,自动化,电气工程',
                    'degree_required': '本科',
                    'skills_required': '智能制造, PLC, 工业机器人',
                    'city': '上海',
                    'salary_min': 12,
                    'salary_max': 20,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 4
                },
                {
                    'title': '质量工程师',
                    'description': '负责汽车零部件的质量管控。',
                    'requirements': '1. 了解质量管理体系（ISO/TS16949等）\n2. 熟悉质量工具（SPC、FMEA等）\n3. 良好的分析和沟通能力\n4. 有相关实习经验优先',
                    'major_required': '机械工程,工业工程,质量管理',
                    'degree_required': '本科',
                    'skills_required': '质量管理, SPC, FMEA, 质量工具',
                    'city': '上海',
                    'salary_min': 10,
                    'salary_max': 18,
                    'job_type': '全职',
                    'work_experience_required': '不限',
                    'positions': 3
                }
            ]
        }
    ]
    
    total_jobs = 0
    for company_data in jobs:
        auth.login(company_data['company_username'], '123456')
        company_user_id = auth.current_user.id
        
        for job_data in company_data['jobs']:
            result = company_service.publish_job(company_user_id, **job_data)
            if result['success']:
                print(f"   ✓ 发布岗位: {job_data['title']} ({company_data['company_username']})")
                total_jobs += 1
            else:
                print(f"   ✗ 发布失败: {job_data['title']} - {result.get('message')}")
    
    print(f"\n岗位发布完成: {total_jobs} 个新岗位")
    return total_jobs


def approve_test_jobs():
    """审核通过测试岗位"""
    print("\n正在审核测试岗位...")
    
    auth = AuthService()
    auth.login('admin', 'admin123')
    admin_id = auth.current_user.id
    
    admin_service = AdminService()
    
    result = admin_service.get_pending_jobs(page=1, page_size=100)
    if result['success'] and result['data']['jobs']:
        for job in result['data']['jobs']:
            admin_service.verify_job(admin_id, job['id'], 'approved')
            print(f"   ✓ 审核通过岗位: {job['title']}")
        print(f"\n岗位审核完成: {len(result['data']['jobs'])} 个岗位已通过审核")
    else:
        print("   没有待审核的岗位")


def create_test_announcements():
    """创建测试公告"""
    print("\n正在创建测试公告...")
    
    auth = AuthService()
    auth.login('admin', 'admin123')
    admin_id = auth.current_user.id
    
    admin_service = AdminService()
    
    announcements = [
        {
            'title': '关于2024年春季校园招聘活动的通知',
            'content': '各位同学和企业：\n\n2024年春季校园招聘活动即将开始！本次招聘活动将于3月1日正式启动，持续至5月31日。\n\n活动安排：\n1. 3月1日-3月15日：企业报名和岗位发布\n2. 3月16日-4月30日：学生投递和企业筛选\n3. 5月1日-5月31日：面试和offer发放\n\n请各位同学及时完善简历，关注心仪企业的招聘信息。祝大家求职顺利！\n\n高校校园招聘管理系统\n2024年2月20日',
            'is_top': True
        },
        {
            'title': '系统使用指南 - 学生篇',
            'content': '亲爱的同学们：\n\n欢迎使用高校校园招聘信息管理系统！以下是使用指南：\n\n1. 完善简历：登录后请先完善个人简历信息，这将帮助您获得更精准的岗位推荐。\n\n2. 浏览岗位：您可以通过搜索和筛选功能找到合适的岗位。\n\n3. 智能推荐：系统会根据您的简历信息为您推荐匹配度较高的岗位。\n\n4. 收藏和投递：遇到心仪的岗位可以先收藏，准备好后再投递。\n\n5. 查看进度：投递后可以随时查看申请进度和面试安排。\n\n如有问题，请联系系统管理员。\n\n高校校园招聘管理系统',
            'is_top': False
        },
        {
            'title': '系统使用指南 - 企业篇',
            'content': '尊敬的企业HR：\n\n欢迎使用高校校园招聘信息管理系统！以下是使用指南：\n\n1. 完善企业资料：请先完善企业基本信息，管理员审核通过后方可发布岗位。\n\n2. 发布岗位：发布岗位时请填写详细的岗位要求和薪资待遇，这将帮助您吸引更多合适的候选人。\n\n3. 管理简历：您可以查看收到的简历，根据匹配度筛选候选人。\n\n4. 发送面试通知：通过系统可以直接发送面试通知，提高招聘效率。\n\n5. 数据统计：系统提供招聘数据统计，帮助您分析招聘效果。\n\n如有问题，请联系系统管理员。\n\n高校校园招聘管理系统',
            'is_top': False
        },
        {
            'title': '春季校园招聘会预告',
            'content': '好消息！\n\n2024年春季大型校园招聘会将于4月15日在学校体育馆举办！\n\n时间：2024年4月15日 9:00-17:00\n地点：学校主体育馆\n\n预计参展企业：100+家\n预计提供岗位：2000+个\n\n请同学们提前准备好简历，按时参加！\n\n温馨提示：\n- 请携带个人简历（纸质版）\n- 建议穿着正装\n- 提前了解参展企业信息\n\n更多详细信息请关注后续公告。\n\n高校校园招聘管理系统',
            'is_top': True
        }
    ]
    
    count = 0
    for ann in announcements:
        result = admin_service.create_announcement(
            admin_id, ann['title'], ann['content'], ann['is_top']
        )
        if result['success']:
            print(f"   ✓ 发布公告: {ann['title']}")
            count += 1
        else:
            print(f"   ✗ 发布失败: {ann['title']} - {result.get('message')}")
    
    print(f"\n公告发布完成: {count} 条新公告")
    return count


def init_all_test_data():
    """初始化所有测试数据"""
    print("\n" + "="*60)
    print("   正在初始化测试数据")
    print("="*60)
    
    init_db()
    
    auth = AuthService()
    result = auth.register('admin', 'admin123', 'admin@example.com', 'admin')
    if result['success']:
        print("\n默认管理员创建成功！")
        print("用户名: admin")
        print("密码: admin123")
    else:
        if '已存在' in result.get('message', ''):
            print("\n默认管理员已存在")
        else:
            print(f"\n创建默认管理员失败: {result['message']}")
    
    create_test_students()
    
    create_test_companies()
    
    approve_test_companies()
    
    create_test_jobs()
    
    approve_test_jobs()
    
    create_test_announcements()
    
    print("\n" + "="*60)
    print("{'测试数据初始化完成!':^60}")
    print("="*60)
    
    print("\n【可用测试账号】")
    print("\n管理员：")
    print("  用户名: admin  密码: admin123")
    
    print("\n学生用户：")
    print("  用户名: zhangsan  密码: 123456  (张三 - 计算机科学与技术)")
    print("  用户名: lisi      密码: 123456  (李四 - 软件工程硕士)")
    print("  用户名: wangwu    密码: 123456  (王五 - 金融学)")
    print("  用户名: zhaoliu   密码: 123456  (赵六 - 机械工程)")
    print("  用户名: xiaohong  密码: 123456  (小红 - 广告学)")
    
    print("\n企业用户：")
    print("  用户名: alibaba   密码: 123456  (阿里巴巴)")
    print("  用户名: tencent   密码: 123456  (腾讯)")
    print("  用户名: baidu     密码: 123456  (百度)")
    print("  用户名: huawei    密码: 123456  (华为)")
    print("  用户名: bytedance 密码: 123456  (字节跳动)")
    print("  用户名: jd        密码: 123456  (京东)")
    print("  用户名: icbc      密码: 123456  (工商银行)")
    print("  用户名: sfa       密码: 123456  (上汽集团)")
    
    print("\n" + "-"*60)


if __name__ == '__main__':
    init_all_test_data()
