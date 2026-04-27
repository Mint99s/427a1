import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.models import init_db, get_session
from modules.auth import AuthService
from modules.student_service import StudentService
from modules.company_service import CompanyService
from modules.admin_service import AdminService
from modules.matching import MatchingService
from modules.application_service import ApplicationService
from datetime import datetime


def print_welcome_menu():
    print("\n" + "="*60)
    print("   欢迎使用高校校园招聘信息管理系统")
    print("="*60)
    print("\n请选择操作：")
    print("1. 正常登录系统")
    print("2. 初始化测试数据（首次使用推荐）")
    print("0. 退出系统")
    print("\n" + "-"*60)


def print_menu():
    print("\n" + "="*50)
    print("       高校校园招聘信息管理系统")
    print("="*50)
    print("\n请选择您的角色：")
    print("1. 学生端")
    print("2. 企业端")
    print("3. 管理员端")
    print("0. 退出系统")
    print("\n" + "="*50)


def print_student_menu():
    print("\n" + "-"*40)
    print("       学生端功能菜单")
    print("-"*40)
    print("1. 查看/完善个人简历")
    print("2. 浏览岗位列表")
    print("3. 搜索/筛选岗位")
    print("4. 查看推荐岗位（智能匹配）")
    print("5. 查看岗位详情")
    print("6. 收藏岗位")
    print("7. 取消收藏")
    print("8. 查看我的收藏")
    print("9. 投递岗位")
    print("10. 查看我的投递")
    print("11. 查看投递详情")
    print("12. 查看投递统计")
    print("13. 检查简历完整性")
    print("0. 返回上一级")
    print("-"*40)


def print_company_menu():
    print("\n" + "-"*40)
    print("       企业端功能菜单")
    print("-"*40)
    print("1. 查看/完善企业资料")
    print("2. 发布岗位")
    print("3. 查看我的岗位")
    print("4. 更新岗位信息")
    print("5. 删除岗位")
    print("6. 查看岗位申请")
    print("7. 查看所有申请")
    print("8. 更新申请状态")
    print("9. 发送面试通知")
    print("10. 查看企业统计")
    print("0. 返回上一级")
    print("-"*40)


def print_admin_menu():
    print("\n" + "-"*40)
    print("       管理员端功能菜单")
    print("-"*40)
    print("1. 待审核企业列表")
    print("2. 审核企业")
    print("3. 待审核岗位列表")
    print("4. 审核岗位")
    print("5. 用户管理（用户列表）")
    print("6. 禁用/启用用户")
    print("7. 发布公告")
    print("8. 查看公告列表")
    print("9. 查看系统统计数据")
    print("10. 查看企业详情")
    print("11. 查看岗位详情")
    print("0. 返回上一级")
    print("-"*40)


def get_input(prompt, required=True):
    while True:
        value = input(prompt).strip()
        if not required or value:
            return value
        print("此项不能为空，请重新输入！")


def student_login_or_register(auth_service):
    print("\n" + "="*40)
    print("       学生登录/注册")
    print("="*40)
    print("1. 登录")
    print("2. 注册")
    print("0. 返回")
    
    choice = get_input("请选择：")
    
    if choice == '1':
        username = get_input("用户名/邮箱：")
        password = get_input("密码：")
        result = auth_service.login(username, password)
        if result['success'] and result['user']['role'] == 'student':
            print(f"\n登录成功！欢迎，{result['user']['username']}")
            return result['user']
        else:
            print(f"\n登录失败：{result.get('message', '未知错误')}")
            return None
    
    elif choice == '2':
        username = get_input("用户名：")
        password = get_input("密码：")
        email = get_input("邮箱：")
        
        result = auth_service.register(username, password, email, 'student')
        if result['success']:
            print(f"\n注册成功！请登录")
            return student_login_or_register(auth_service)
        else:
            print(f"\n注册失败：{result['message']}")
            return None
    
    return None


def company_login_or_register(auth_service):
    print("\n" + "="*40)
    print("       企业登录/注册")
    print("="*40)
    print("1. 登录")
    print("2. 注册")
    print("0. 返回")
    
    choice = get_input("请选择：")
    
    if choice == '1':
        username = get_input("用户名/邮箱：")
        password = get_input("密码：")
        result = auth_service.login(username, password)
        if result['success'] and result['user']['role'] == 'company':
            print(f"\n登录成功！欢迎，{result['user']['username']}")
            return result['user']
        else:
            print(f"\n登录失败：{result.get('message', '未知错误')}")
            return None
    
    elif choice == '2':
        username = get_input("用户名：")
        password = get_input("密码：")
        email = get_input("邮箱：")
        company_name = get_input("企业名称：")
        
        result = auth_service.register(username, password, email, 'company', company_name=company_name)
        if result['success']:
            print(f"\n注册成功！请登录")
            return company_login_or_register(auth_service)
        else:
            print(f"\n注册失败：{result['message']}")
            return None
    
    return None


def admin_login(auth_service):
    print("\n" + "="*40)
    print("       管理员登录")
    print("="*40)
    
    username = get_input("用户名：")
    password = get_input("密码：")
    result = auth_service.login(username, password)
    if result['success'] and result['user']['role'] == 'admin':
        print(f"\n登录成功！欢迎管理员，{result['user']['username']}")
        return result['user']
    else:
        print(f"\n登录失败：{result.get('message', '未知错误')}")
        return None


def student_module(user):
    student_service = StudentService()
    application_service = ApplicationService()
    matching_service = MatchingService()
    
    while True:
        print_student_menu()
        choice = get_input("请选择功能：")
        
        if choice == '0':
            break
        
        elif choice == '1':
            result = student_service.get_student_profile(user['id'])
            if result['success']:
                print("\n当前简历信息：")
                for key, value in result['data'].items():
                    if value:
                        print(f"  {key}: {value}")
                
                print("\n是否更新简历？(y/n)")
                update = get_input("请选择：", required=False)
                if update.lower() == 'y':
                    updates = {}
                    fields = [
                        ('name', '姓名'),
                        ('gender', '性别'),
                        ('phone', '手机号'),
                        ('university', '学校'),
                        ('major', '专业'),
                        ('degree', '学历（专科/本科/硕士/博士）'),
                        ('graduation_year', '毕业年份'),
                        ('skills', '技能（逗号分隔）'),
                        ('city', '意向城市'),
                        ('expected_salary_min', '期望薪资最低'),
                        ('expected_salary_max', '期望薪资最高'),
                        ('internship_experience', '实习经历'),
                        ('project_experience', '项目经历'),
                        ('self_introduction', '自我介绍')
                    ]
                    
                    for field, desc in fields:
                        value = get_input(f"{desc}（留空不修改）：", required=False)
                        if value:
                            updates[field] = value
                    
                    if updates:
                        result = student_service.update_student_profile(user['id'], **updates)
                        print(f"\n{result['message']}")
                    else:
                        print("\n未修改任何信息")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '2':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = student_service.get_job_list(page=page)
            if result['success']:
                print(f"\n共找到 {result['data']['pagination']['total']} 个岗位")
                for job in result['data']['jobs']:
                    print(f"\nID: {job['id']}")
                    print(f"  岗位: {job['title']}")
                    print(f"  企业: {job.get('company_name', '未知')}")
                    print(f"  城市: {job['city']}")
                    print(f"  薪资: {job['salary_min']}-{job['salary_max']}K")
                    print(f"  学历要求: {job['degree_required']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '3':
            filters = {}
            keyword = get_input("关键词（留空跳过）：", required=False)
            if keyword:
                filters['keyword'] = keyword
            city = get_input("城市（留空跳过）：", required=False)
            if city:
                filters['city'] = city
            major = get_input("专业（留空跳过）：", required=False)
            if major:
                filters['major'] = major
            degree = get_input("学历（留空跳过）：", required=False)
            if degree:
                filters['degree'] = degree
            
            result = student_service.filter_jobs(filters)
            if result['success']:
                print(f"\n共找到 {result['data']['pagination']['total']} 个岗位")
                for job in result['data']['jobs']:
                    print(f"\nID: {job['id']} - {job['title']}")
                    print(f"  企业: {job.get('company_name', '未知')} | 城市: {job['city']} | 薪资: {job['salary_min']}-{job['salary_max']}K")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '4':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = matching_service.get_recommended_jobs(user['id'], page=page)
            if result['success']:
                print(f"\n为您推荐 {result['data']['pagination']['total']} 个匹配岗位")
                for item in result['data']['jobs']:
                    job = item['job']
                    print(f"\nID: {job['id']} - {job['title']}")
                    print(f"  匹配度: {item['match_score']}%")
                    print(f"  企业: {job.get('company_name', '未知')} | 城市: {job['city']} | 薪资: {job['salary_min']}-{job['salary_max']}K")
                    print(f"  匹配详情: 专业{item['match_breakdown']['major']}% | 学历{item['match_breakdown']['degree']}% | 技能{item['match_breakdown']['skill']}%")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '5':
            job_id = int(get_input("请输入岗位ID："))
            result = student_service.get_job_detail(job_id)
            if result['success']:
                job = result['data']
                print(f"\n{'='*50}")
                print(f"岗位名称: {job['title']}")
                print(f"{'='*50}")
                if job.get('company'):
                    print(f"企业: {job['company']['company_name']}")
                print(f"城市: {job['city']}")
                print(f"薪资: {job['salary_min']}-{job['salary_max']}K")
                print(f"学历要求: {job['degree_required']}")
                print(f"工作类型: {job['job_type']}")
                print(f"浏览次数: {job['view_count']}")
                print(f"\n岗位描述: {job['description']}")
                print(f"\n岗位要求: {job['requirements']}")
                
                match_result = matching_service.get_job_match_detail(user['id'], job_id)
                if match_result['success']:
                    print(f"\n{'='*50}")
                    print(f"您与该岗位的匹配度: {match_result['data']['match_score']}%")
                    print(f"{'='*50}")
                    breakdown = match_result['data']['match_breakdown']
                    print(f"专业匹配: {breakdown['major']}%")
                    print(f"学历匹配: {breakdown['degree']}%")
                    print(f"技能匹配: {breakdown['skill']}%")
                    print(f"城市匹配: {breakdown['city']}%")
                    print(f"薪资匹配: {breakdown['salary']}%")
                    print(f"经历匹配: {breakdown['experience']}%")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '6':
            job_id = int(get_input("请输入要收藏的岗位ID："))
            result = application_service.add_favorite(user['id'], job_id)
            print(f"\n{result['message']}")
        
        elif choice == '7':
            job_id = int(get_input("请输入要取消收藏的岗位ID："))
            result = application_service.remove_favorite(user['id'], job_id)
            print(f"\n{result['message']}")
        
        elif choice == '8':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = application_service.get_favorites(user['id'], page=page)
            if result['success']:
                print(f"\n共收藏 {result['data']['pagination']['total']} 个岗位")
                for fav in result['data']['favorites']:
                    job = fav['job']
                    print(f"\n收藏ID: {fav['favorite_id']}")
                    print(f"  岗位: {job['title']} (ID: {job['id']})")
                    print(f"  企业: {job.get('company_name', '未知')} | 城市: {job['city']} | 薪资: {job['salary_min']}-{job['salary_max']}K")
                    print(f"  收藏时间: {fav['created_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '9':
            job_id = int(get_input("请输入要投递的岗位ID："))
            result = application_service.apply_job(user['id'], job_id)
            if result['success']:
                print(f"\n投递成功！匹配度: {result.get('match_score', 0)}%")
            else:
                print(f"\n投递失败: {result['message']}")
        
        elif choice == '10':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            status = get_input("状态筛选（pending/reviewing/interview/offer/rejected，留空显示全部）：", required=False)
            result = application_service.get_applications(user['id'], page=page, status=status if status else None)
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 条投递记录")
                for app in result['data']['applications']:
                    job = app.get('job', {})
                    print(f"\n投递ID: {app['id']}")
                    print(f"  岗位: {job.get('title', '未知')} (ID: {app['job_id']})")
                    print(f"  企业: {job.get('company_name', '未知')}")
                    print(f"  状态: {app.get('status_text', app['status'])}")
                    print(f"  匹配度: {app['match_score']}%")
                    print(f"  投递时间: {app['applied_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '11':
            application_id = int(get_input("请输入投递ID："))
            result = application_service.get_application_detail(user['id'], application_id)
            if result['success']:
                app = result['data']
                print(f"\n{'='*50}")
                print(f"投递详情")
                print(f"{'='*50}")
                print(f"投递ID: {app['id']}")
                if app.get('job'):
                    print(f"岗位: {app['job']['title']}")
                print(f"状态: {app.get('status_text', app['status'])}")
                print(f"匹配度: {app['match_score']}%")
                print(f"投递时间: {app['applied_at']}")
                
                if app['status'] == 'interview':
                    print(f"\n面试信息:")
                    print(f"  时间: {app.get('interview_time', '待定')}")
                    print(f"  地点: {app.get('interview_location', '待定')}")
                    print(f"  备注: {app.get('interview_notes', '无')}")
                
                if app['status'] == 'rejected':
                    print(f"\n拒绝原因: {app.get('reject_reason', '无')}")
                
                if app.get('match_detail'):
                    print(f"\n匹配详情:")
                    breakdown = app['match_detail']['match_breakdown']
                    print(f"  专业: {breakdown['major']}% | 学历: {breakdown['degree']}% | 技能: {breakdown['skill']}%")
                    print(f"  城市: {breakdown['city']}% | 薪资: {breakdown['salary']}% | 经历: {breakdown['experience']}%")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '12':
            result = application_service.get_application_statistics(user['id'])
            if result['success']:
                stats = result['data']
                print(f"\n{'='*50}")
                print(f"我的投递统计")
                print(f"{'='*50}")
                app_stats = stats['applications']
                print(f"总投递数: {app_stats['total']}")
                print(f"待处理: {app_stats['pending']}")
                print(f"审核中: {app_stats['reviewing']}")
                print(f"面试中: {app_stats['interview']}")
                print(f"已录用: {app_stats['offer']}")
                print(f"已拒绝: {app_stats['rejected']}")
                print(f"\n收藏数: {stats['favorites']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '13':
            result = student_service.is_profile_complete(user['id'])
            if result['success']:
                if result['data']['complete']:
                    print("\n简历信息完整，可以正常投递岗位！")
                else:
                    print(f"\n简历信息不完整，缺少以下字段：")
                    for field in result['data']['missing_fields']:
                        print(f"  - {field}")
            else:
                print(f"\n{result['message']}")
        
        else:
            print("\n无效的选择，请重新输入！")


def company_module(user):
    company_service = CompanyService()
    
    while True:
        print_company_menu()
        choice = get_input("请选择功能：")
        
        if choice == '0':
            break
        
        elif choice == '1':
            result = company_service.get_company_profile(user['id'])
            if result['success']:
                print("\n当前企业资料：")
                for key, value in result['data'].items():
                    if value:
                        print(f"  {key}: {value}")
                
                print("\n是否更新企业资料？(y/n)")
                update = get_input("请选择：", required=False)
                if update.lower() == 'y':
                    updates = {}
                    fields = [
                        ('company_name', '企业名称'),
                        ('industry', '行业'),
                        ('scale', '企业规模'),
                        ('address', '地址'),
                        ('contact_person', '联系人'),
                        ('contact_phone', '联系电话'),
                        ('description', '企业描述'),
                        ('website', '官网')
                    ]
                    
                    for field, desc in fields:
                        value = get_input(f"{desc}（留空不修改）：", required=False)
                        if value:
                            updates[field] = value
                    
                    if updates:
                        result = company_service.update_company_profile(user['id'], **updates)
                        print(f"\n{result['message']}")
                    else:
                        print("\n未修改任何信息")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '2':
            job_data = {
                'title': get_input("岗位名称："),
                'description': get_input("岗位描述："),
                'requirements': get_input("岗位要求："),
                'major_required': get_input("专业要求（多个用逗号分隔）："),
                'degree_required': get_input("学历要求："),
                'skills_required': get_input("技能要求（多个用逗号分隔）："),
                'city': get_input("工作城市："),
                'salary_min': int(get_input("薪资最低（K）：") or '0'),
                'salary_max': int(get_input("薪资最高（K）：") or '0'),
                'job_type': get_input("工作类型（全职/兼职/实习/校招）："),
                'work_experience_required': get_input("工作经验要求：", required=False) or '不限',
                'positions': int(get_input("招聘人数：") or '1')
            }
            
            result = company_service.publish_job(user['id'], **job_data)
            print(f"\n{result['message']}")
        
        elif choice == '3':
            status = get_input("状态筛选（pending/approved/rejected，留空显示全部）：", required=False)
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = company_service.get_company_jobs(
                user['id'], page=page, status=status if status else None
            )
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 个岗位")
                for job in result['data']['jobs']:
                    print(f"\nID: {job['id']} - {job['title']}")
                    print(f"  状态: {job['status']} | 城市: {job['city']} | 薪资: {job['salary_min']}-{job['salary_max']}K")
                    print(f"  申请数: {job['application_count']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '4':
            job_id = int(get_input("请输入要更新的岗位ID："))
            updates = {}
            fields = [
                ('title', '岗位名称'),
                ('description', '岗位描述'),
                ('requirements', '岗位要求'),
                ('major_required', '专业要求'),
                ('degree_required', '学历要求'),
                ('skills_required', '技能要求'),
                ('city', '工作城市'),
                ('salary_min', '薪资最低'),
                ('salary_max', '薪资最高'),
                ('job_type', '工作类型'),
                ('work_experience_required', '工作经验要求'),
                ('positions', '招聘人数')
            ]
            
            for field, desc in fields:
                value = get_input(f"{desc}（留空不修改）：", required=False)
                if value:
                    updates[field] = value
            
            if updates:
                result = company_service.update_job(user['id'], job_id, **updates)
                print(f"\n{result['message']}")
            else:
                print("\n未修改任何信息")
        
        elif choice == '5':
            job_id = int(get_input("请输入要删除的岗位ID："))
            print("确认删除该岗位？(y/n)")
            confirm = get_input("请选择：")
            if confirm.lower() == 'y':
                result = company_service.delete_job(user['id'], job_id)
                print(f"\n{result['message']}")
        
        elif choice == '6':
            job_id = int(get_input("请输入岗位ID："))
            status = get_input("状态筛选（留空显示全部）：", required=False)
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = company_service.get_job_applications(
                user['id'], job_id, page=page, status=status if status else None
            )
            if result['success']:
                print(f"\n岗位: {result['data']['job']['title']}")
                print(f"共 {result['data']['pagination']['total']} 条申请")
                for app in result['data']['applications']:
                    student = app.get('student', {})
                    print(f"\n申请ID: {app['id']}")
                    print(f"  学生: {student.get('name', '未知')} (ID: {student.get('user_id')})")
                    print(f"  学校: {student.get('university', '未知')} | 专业: {student.get('major', '未知')}")
                    print(f"  状态: {app['status']} | 匹配度: {app['match_score']}%")
                    print(f"  投递时间: {app['applied_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '7':
            status = get_input("状态筛选（留空显示全部）：", required=False)
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = company_service.get_all_applications(
                user['id'], page=page, status=status if status else None
            )
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 条申请")
                for app in result['data']['applications']:
                    print(f"\n申请ID: {app['id']}")
                    print(f"  岗位: {app.get('job_title', '未知')} (ID: {app['job_id']})")
                    print(f"  学生: {app.get('student_name', '未知')} | 学校: {app.get('student_university', '未知')}")
                    print(f"  状态: {app['status']} | 匹配度: {app['match_score']}%")
                    print(f"  投递时间: {app['applied_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '8':
            application_id = int(get_input("请输入申请ID："))
            print("\n请选择状态：")
            print("1. pending - 待处理")
            print("2. reviewing - 审核中")
            print("3. interview - 面试中")
            print("4. offer - 已录用")
            print("5. rejected - 已拒绝")
            
            status_choice = get_input("请选择状态编号：")
            status_map = {
                '1': 'pending',
                '2': 'reviewing',
                '3': 'interview',
                '4': 'offer',
                '5': 'rejected'
            }
            
            if status_choice not in status_map:
                print("\n无效的选择")
                continue
            
            status = status_map[status_choice]
            kwargs = {}
            
            if status == 'rejected':
                kwargs['reject_reason'] = get_input("请输入拒绝原因：")
            
            result = company_service.update_application_status(user['id'], application_id, status, **kwargs)
            print(f"\n{result['message']}")
        
        elif choice == '9':
            application_id = int(get_input("请输入申请ID："))
            interview_time_str = get_input("面试时间（格式：YYYY-MM-DD HH:MM）：")
            try:
                interview_time = datetime.strptime(interview_time_str, '%Y-%m-%d %H:%M')
            except ValueError:
                print("\n时间格式错误")
                continue
            
            interview_location = get_input("面试地点：")
            interview_notes = get_input("备注信息（可选）：", required=False)
            
            result = company_service.send_interview_notification(
                user['id'], application_id, interview_time, interview_location, interview_notes
            )
            print(f"\n{result['message']}")
        
        elif choice == '10':
            result = company_service.get_statistics(user['id'])
            if result['success']:
                stats = result['data']
                print(f"\n{'='*50}")
                print(f"企业统计数据")
                print(f"{'='*50}")
                print(f"岗位统计:")
                print(f"  总岗位数: {stats['jobs']['total']}")
                print(f"  已通过审核: {stats['jobs']['approved']}")
                print(f"  待审核: {stats['jobs']['pending']}")
                print(f"\n申请统计:")
                print(f"  总申请数: {stats['applications']['total']}")
                print(f"  待处理: {stats['applications']['pending']}")
                print(f"  面试中: {stats['applications']['interview']}")
                print(f"  已录用: {stats['applications']['offer']}")
                print(f"  已拒绝: {stats['applications']['rejected']}")
            else:
                print(f"\n{result['message']}")
        
        else:
            print("\n无效的选择，请重新输入！")


def admin_module(user):
    admin_service = AdminService()
    
    while True:
        print_admin_menu()
        choice = get_input("请选择功能：")
        
        if choice == '0':
            break
        
        elif choice == '1':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = admin_service.get_pending_companies(page=page)
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 家待审核企业")
                for comp in result['data']['companies']:
                    print(f"\nID: {comp['id']} - {comp['company_name']}")
                    print(f"  用户名: {comp.get('username', '未知')} | 邮箱: {comp.get('email', '未知')}")
                    print(f"  行业: {comp['industry']} | 规模: {comp['scale']}")
                    print(f"  注册时间: {comp['created_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '2':
            company_id = int(get_input("请输入企业ID："))
            print("\n请选择审核结果：")
            print("1. 通过 (approved)")
            print("2. 拒绝 (rejected)")
            
            status_choice = get_input("请选择：")
            status_map = {'1': 'approved', '2': 'rejected'}
            
            if status_choice not in status_map:
                print("\n无效的选择")
                continue
            
            notes = get_input("审核备注（可选）：", required=False)
            result = admin_service.verify_company(user['id'], company_id, status_map[status_choice], notes)
            print(f"\n{result['message']}")
        
        elif choice == '3':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = admin_service.get_pending_jobs(page=page)
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 个待审核岗位")
                for job in result['data']['jobs']:
                    print(f"\nID: {job['id']} - {job['title']}")
                    print(f"  企业: {job.get('company_name', '未知')} | 行业: {job.get('industry', '未知')}")
                    print(f"  城市: {job['city']} | 薪资: {job['salary_min']}-{job['salary_max']}K")
                    print(f"  发布时间: {job['created_at']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '4':
            job_id = int(get_input("请输入岗位ID："))
            print("\n请选择审核结果：")
            print("1. 通过 (approved)")
            print("2. 拒绝 (rejected)")
            
            status_choice = get_input("请选择：")
            status_map = {'1': 'approved', '2': 'rejected'}
            
            if status_choice not in status_map:
                print("\n无效的选择")
                continue
            
            notes = get_input("审核备注（可选）：", required=False)
            result = admin_service.verify_job(user['id'], job_id, status_map[status_choice], notes)
            print(f"\n{result['message']}")
        
        elif choice == '5':
            role = get_input("角色筛选（student/company/admin，留空显示全部）：", required=False)
            keyword = get_input("搜索关键词（用户名/邮箱，留空显示全部）：", required=False)
            page = int(get_input("页码（默认1）：", required=False) or '1')
            
            result = admin_service.get_user_list(
                page=page, role=role if role else None, keyword=keyword if keyword else None
            )
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 个用户")
                for u in result['data']['users']:
                    print(f"\nID: {u['id']} - {u['username']}")
                    print(f"  角色: {u['role']} | 邮箱: {u['email']} | 状态: {'启用' if u['is_active'] else '禁用'}")
                    if u.get('profile'):
                        if u['role'] == 'student':
                            print(f"  学生: {u['profile'].get('name', '未知')} | 学校: {u['profile'].get('university', '未知')}")
                        elif u['role'] == 'company':
                            print(f"  企业: {u['profile'].get('company_name', '未知')} | 状态: {u['profile'].get('status', '未知')}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '6':
            user_id = int(get_input("请输入用户ID："))
            result = admin_service.toggle_user_status(user_id)
            print(f"\n{result['message']}")
        
        elif choice == '7':
            title = get_input("公告标题：")
            content = get_input("公告内容：")
            is_top = get_input("是否置顶？(y/n)：").lower() == 'y'
            
            result = admin_service.create_announcement(user['id'], title, content, is_top)
            print(f"\n{result['message']}")
        
        elif choice == '8':
            page = int(get_input("页码（默认1）：", required=False) or '1')
            result = admin_service.get_announcements(page=page)
            if result['success']:
                print(f"\n共 {result['data']['pagination']['total']} 条公告")
                for ann in result['data']['announcements']:
                    print(f"\nID: {ann['id']} - {ann['title']}")
                    print(f"  作者: {ann.get('author_name', '未知')} | 置顶: {'是' if ann['is_top'] else '否'} | 浏览: {ann['view_count']}")
                    print(f"  发布时间: {ann['created_at']}")
                    print(f"  内容: {ann['content'][:100]}...")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '9':
            result = admin_service.get_statistics()
            if result['success']:
                stats = result['data']
                print(f"\n{'='*60}")
                print(f"{'系统统计数据':^60}")
                print(f"{'='*60}")
                
                print(f"\n【用户统计】")
                print(f"  总用户数: {stats['users']['total']}")
                print(f"    - 学生: {stats['users']['student']}")
                print(f"    - 企业: {stats['users']['company']}")
                print(f"    - 管理员: {stats['users']['admin']}")
                
                print(f"\n【企业统计】")
                print(f"  总企业数: {stats['companies']['total']}")
                print(f"    - 待审核: {stats['companies']['pending']}")
                print(f"    - 已通过: {stats['companies']['approved']}")
                
                print(f"\n【岗位统计】")
                print(f"  总岗位数: {stats['jobs']['total']}")
                print(f"    - 待审核: {stats['jobs']['pending']}")
                print(f"    - 已通过: {stats['jobs']['approved']}")
                
                print(f"\n【申请统计】")
                print(f"  总申请数: {stats['applications']['total']}")
                print(f"    - 待处理: {stats['applications']['pending']}")
                print(f"    - 面试中: {stats['applications']['interview']}")
                print(f"    - 已录用: {stats['applications']['offer']}")
                print(f"    - 已拒绝: {stats['applications']['rejected']}")
                
                if stats.get('industry_distribution'):
                    print(f"\n【行业分布】")
                    for item in stats['industry_distribution']:
                        print(f"  - {item['industry']}: {item['count']}家")
                
                if stats.get('city_distribution'):
                    print(f"\n【城市分布（已发布岗位）】")
                    for item in stats['city_distribution']:
                        print(f"  - {item['city']}: {item['count']}个岗位")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '10':
            company_id = int(get_input("请输入企业ID："))
            result = admin_service.get_company_detail(company_id)
            if result['success']:
                comp = result['data']
                print(f"\n{'='*50}")
                print(f"企业详情")
                print(f"{'='*50}")
                print(f"ID: {comp['id']}")
                print(f"企业名称: {comp['company_name']}")
                print(f"用户名: {comp.get('username', '未知')}")
                print(f"邮箱: {comp.get('email', '未知')}")
                print(f"行业: {comp['industry']}")
                print(f"规模: {comp['scale']}")
                print(f"地址: {comp['address']}")
                print(f"审核状态: {comp['status']}")
                print(f"注册时间: {comp['created_at']}")
                if comp.get('statistics'):
                    print(f"\n统计信息:")
                    print(f"  总岗位数: {comp['statistics']['total_jobs']}")
                    print(f"  已通过岗位: {comp['statistics']['approved_jobs']}")
                    print(f"  总申请数: {comp['statistics']['total_applications']}")
            else:
                print(f"\n{result['message']}")
        
        elif choice == '11':
            job_id = int(get_input("请输入岗位ID："))
            result = admin_service.get_job_detail(job_id)
            if result['success']:
                job = result['data']
                print(f"\n{'='*50}")
                print(f"岗位详情")
                print(f"{'='*50}")
                print(f"ID: {job['id']}")
                print(f"岗位名称: {job['title']}")
                print(f"状态: {job['status']}")
                print(f"城市: {job['city']}")
                print(f"薪资: {job['salary_min']}-{job['salary_max']}K")
                print(f"学历要求: {job['degree_required']}")
                print(f"工作类型: {job['job_type']}")
                print(f"招聘人数: {job['positions']}")
                print(f"浏览次数: {job['view_count']}")
                print(f"申请次数: {job['application_count']}")
                print(f"发布时间: {job['created_at']}")
                if job.get('company'):
                    print(f"\n所属企业: {job['company']['company_name']}")
            else:
                print(f"\n{result['message']}")
        
        else:
            print("\n无效的选择，请重新输入！")


def create_default_admin():
    auth_service = AuthService()
    
    result = auth_service.register('admin', 'admin123', 'admin@example.com', 'admin')
    if result['success']:
        print("\n默认管理员创建成功！")
        print("用户名: admin")
        print("密码: admin123")
    else:
        if '已存在' in result.get('message', ''):
            print("\n默认管理员已存在")
        else:
            print(f"\n创建默认管理员失败: {result['message']}")


def main():
    from models.models import Base, engine
    from modules.init_data import init_all_test_data
    
    print("\n" + "="*60)
    print("   欢迎使用高校校园招聘信息管理系统")
    print("="*60)
    
    while True:
        print_welcome_menu()
        choice = get_input("请选择操作：")
        
        if choice == '0':
            print("\n感谢使用，再见！")
            break
        
        elif choice == '1':
            init_db()
            create_default_admin()
            run_main_menu()
        
        elif choice == '2':
            print("\n⚠️  警告：初始化测试数据将清空现有数据库！")
            confirm = get_input("确定要继续吗？(y/n)：")
            if confirm.lower() == 'y':
                Base.metadata.drop_all(engine)
                init_all_test_data()
                print("\n测试数据初始化完成！现在可以登录系统测试了。")
            else:
                print("\n已取消初始化操作")
        
        else:
            print("\n无效的选择，请重新输入！")


def run_main_menu():
    while True:
        print_menu()
        choice = get_input("请选择角色：")
        
        if choice == '0':
            print("\n返回欢迎菜单...")
            break
        
        auth_service = AuthService()
        
        if choice == '1':
            user = student_login_or_register(auth_service)
            if user:
                student_module(user)
        
        elif choice == '2':
            user = company_login_or_register(auth_service)
            if user:
                company_module(user)
        
        elif choice == '3':
            user = admin_login(auth_service)
            if user:
                admin_module(user)
        
        else:
            print("\n无效的选择，请重新输入！")


if __name__ == '__main__':
    main()
