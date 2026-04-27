import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.models import init_db, get_session, Base, engine
from modules.auth import AuthService
from modules.student_service import StudentService
from modules.company_service import CompanyService
from modules.admin_service import AdminService
from modules.matching import MatchingService
from modules.application_service import ApplicationService
from datetime import datetime, timedelta


def clean_database():
    Base.metadata.drop_all(engine)
    init_db()


def test_auth_service():
    print("\n" + "="*50)
    print("测试用户认证模块")
    print("="*50)
    
    auth = AuthService()
    
    print("\n1. 测试用户注册...")
    result = auth.register('test_student', '123456', 'student@test.com', 'student')
    assert result['success'], f"学生注册失败: {result.get('message')}"
    print(f"   学生注册成功: user_id={result['user_id']}")
    
    result = auth.register('test_company', '123456', 'company@test.com', 'company', company_name='测试公司')
    assert result['success'], f"企业注册失败: {result.get('message')}"
    print(f"   企业注册成功: user_id={result['user_id']}")
    
    result = auth.register('test_admin', '123456', 'admin@test.com', 'admin')
    assert result['success'], f"管理员注册失败: {result.get('message')}"
    print(f"   管理员注册成功: user_id={result['user_id']}")
    
    print("\n2. 测试用户名重复检查...")
    exists = auth.check_username_exists('test_student')
    assert exists, "用户名存在检查失败"
    print("   用户名重复检查通过")
    
    print("\n3. 测试用户登录...")
    result = auth.login('test_student', '123456')
    assert result['success'], f"学生登录失败: {result.get('message')}"
    assert result['user']['role'] == 'student', "角色验证失败"
    print(f"   学生登录成功: {result['user']['username']}")
    
    result = auth.login('student@test.com', '123456')
    assert result['success'], "邮箱登录失败"
    print("   邮箱登录测试通过")
    
    result = auth.login('test_student', 'wrong_password')
    assert not result['success'], "错误密码登录应该失败"
    print("   错误密码登录测试通过")
    
    print("\n4. 测试密码修改...")
    result = auth.change_password(1, '123456', 'newpassword123')
    print(f"   密码修改测试: {result.get('message')}")
    
    result = auth.change_password(1, 'newpassword123', '123456')
    print(f"   密码改回测试: {result.get('message')}")
    
    print("\n✅ 用户认证模块测试通过!")
    return auth


def test_student_service():
    print("\n" + "="*50)
    print("测试学生服务模块")
    print("="*50)
    
    auth = AuthService()
    auth.login('test_student', '123456')
    user_id = auth.current_user.id
    
    student_service = StudentService()
    
    print("\n1. 测试获取学生简历...")
    result = student_service.get_student_profile(user_id)
    assert result['success'], f"获取简历失败: {result.get('message')}"
    print("   获取简历成功")
    
    print("\n2. 测试更新学生简历...")
    result = student_service.update_student_profile(
        user_id,
        name='张三',
        gender='男',
        phone='13800138000',
        university='清华大学',
        major='计算机科学与技术',
        degree='本科',
        graduation_year=2024,
        skills='Python, Java, SQL, 机器学习',
        city='北京',
        expected_salary_min=15,
        expected_salary_max=25,
        internship_experience='2023年在某互联网公司实习6个月，参与后端开发',
        project_experience='校园招聘系统、电商平台等多个项目经验',
        self_introduction='热爱编程，学习能力强，具有团队协作精神'
    )
    assert result['success'], f"更新简历失败: {result.get('message')}"
    print("   更新简历成功")
    
    print("\n3. 测试简历完整性检查...")
    result = student_service.is_profile_complete(user_id)
    assert result['success'], f"完整性检查失败: {result.get('message')}"
    assert result['data']['complete'], "简历应该是完整的"
    print("   简历完整性检查通过")
    
    print("\n4. 测试岗位列表获取...")
    result = student_service.get_job_list(page=1, page_size=10)
    assert result['success'], f"获取岗位列表失败: {result.get('message')}"
    print(f"   获取岗位列表成功，共{result['data']['pagination']['total']}个岗位")
    
    print("\n✅ 学生服务模块测试通过!")
    return student_service, user_id


def test_company_service():
    print("\n" + "="*50)
    print("测试企业服务模块")
    print("="*50)
    
    auth = AuthService()
    auth.login('test_company', '123456')
    user_id = auth.current_user.id
    
    company_service = CompanyService()
    
    print("\n1. 测试获取企业资料...")
    result = company_service.get_company_profile(user_id)
    assert result['success'], f"获取企业资料失败: {result.get('message')}"
    print("   获取企业资料成功")
    
    print("\n2. 测试更新企业资料...")
    result = company_service.update_company_profile(
        user_id,
        company_name='测试科技有限公司',
        industry='互联网',
        scale='100-500人',
        address='北京市海淀区中关村',
        contact_person='李经理',
        contact_phone='13900139000',
        description='测试科技有限公司是一家专注于人工智能和大数据技术的创新企业',
        website='www.testcompany.com'
    )
    assert result['success'], f"更新企业资料失败: {result.get('message')}"
    print("   更新企业资料成功")
    
    print("\n3. 测试发布岗位...")
    result = company_service.publish_job(
        user_id,
        title='Python后端开发工程师',
        description='负责公司产品的后端开发和维护，参与系统架构设计',
        requirements='1. 熟悉Python语言，掌握Django/Flask等框架\n2. 熟悉数据库设计和优化\n3. 具有良好的团队协作能力',
        major_required='计算机科学与技术,软件工程,电子信息',
        degree_required='本科',
        skills_required='Python, Django, MySQL, Redis',
        city='北京',
        salary_min=20,
        salary_max=35,
        job_type='全职',
        work_experience_required='不限',
        positions=3
    )
    assert result['success'], f"发布岗位失败: {result.get('message')}"
    job_id1 = result['job_id']
    print(f"   发布岗位成功: job_id={job_id1}")
    
    result = company_service.publish_job(
        user_id,
        title='数据分析师',
        description='负责数据收集、清洗和分析，为业务决策提供数据支持',
        requirements='1. 熟悉SQL和数据分析工具\n2. 具有良好的数据分析能力和逻辑思维',
        major_required='统计学,数学,计算机科学与技术',
        degree_required='本科',
        skills_required='Python, SQL, 数据分析, Excel',
        city='上海',
        salary_min=18,
        salary_max=28,
        job_type='全职',
        positions=2
    )
    assert result['success'], f"发布岗位失败: {result.get('message')}"
    job_id2 = result['job_id']
    print(f"   发布岗位成功: job_id={job_id2}")
    
    print("\n4. 测试获取企业岗位列表...")
    result = company_service.get_company_jobs(user_id)
    assert result['success'], f"获取岗位列表失败: {result.get('message')}"
    assert len(result['data']['jobs']) == 2, "应该有2个岗位"
    print(f"   获取岗位列表成功，共{result['data']['pagination']['total']}个岗位")
    
    print("\n5. 测试更新岗位...")
    result = company_service.update_job(
        user_id,
        job_id1,
        salary_min=25,
        salary_max=40
    )
    assert result['success'], f"更新岗位失败: {result.get('message')}"
    print("   更新岗位成功")
    
    print("\n✅ 企业服务模块测试通过!")
    return company_service, user_id, job_id1, job_id2


def test_admin_service(job_id1, job_id2):
    print("\n" + "="*50)
    print("测试管理员服务模块")
    print("="*50)
    
    auth = AuthService()
    auth.login('test_admin', '123456')
    admin_id = auth.current_user.id
    
    admin_service = AdminService()
    
    print("\n1. 测试获取待审核企业...")
    result = admin_service.get_pending_companies()
    assert result['success'], f"获取待审核企业失败: {result.get('message')}"
    print(f"   获取待审核企业成功，共{result['data']['pagination']['total']}家")
    
    print("\n2. 测试审核企业...")
    if result['data']['companies']:
        company_id = result['data']['companies'][0]['id']
        result = admin_service.verify_company(admin_id, company_id, 'approved')
        assert result['success'], f"审核企业失败: {result.get('message')}"
        print("   审核企业成功")
    
    print("\n3. 测试获取待审核岗位...")
    result = admin_service.get_pending_jobs()
    assert result['success'], f"获取待审核岗位失败: {result.get('message')}"
    print(f"   获取待审核岗位成功，共{result['data']['pagination']['total']}个")
    
    print("\n4. 测试审核岗位...")
    result = admin_service.verify_job(admin_id, job_id1, 'approved')
    assert result['success'], f"审核岗位失败: {result.get('message')}"
    print("   审核岗位1成功（通过）")
    
    result = admin_service.verify_job(admin_id, job_id2, 'approved')
    assert result['success'], f"审核岗位失败: {result.get('message')}"
    print("   审核岗位2成功（通过）")
    
    print("\n5. 测试获取用户列表...")
    result = admin_service.get_user_list()
    assert result['success'], f"获取用户列表失败: {result.get('message')}"
    assert len(result['data']['users']) >= 3, "应该至少有3个用户"
    print(f"   获取用户列表成功，共{result['data']['pagination']['total']}个用户")
    
    print("\n6. 测试发布公告...")
    result = admin_service.create_announcement(
        admin_id,
        title='关于2024年校园招聘的通知',
        content='各位同学和企业，2024年校园招聘活动即将开始，请大家及时关注平台信息。',
        is_top=True
    )
    assert result['success'], f"发布公告失败: {result.get('message')}"
    print("   发布公告成功")
    
    print("\n7. 测试获取公告列表...")
    result = admin_service.get_announcements()
    assert result['success'], f"获取公告列表失败: {result.get('message')}"
    assert len(result['data']['announcements']) >= 1, "应该至少有1条公告"
    print("   获取公告列表成功")
    
    print("\n8. 测试系统统计...")
    result = admin_service.get_statistics()
    assert result['success'], f"获取统计数据失败: {result.get('message')}"
    print(f"   系统统计:")
    print(f"     - 总用户数: {result['data']['users']['total']}")
    print(f"     - 总岗位数: {result['data']['jobs']['total']}")
    print(f"     - 已通过岗位: {result['data']['jobs']['approved']}")
    
    print("\n✅ 管理员服务模块测试通过!")
    return admin_service


def test_matching_service(student_id):
    print("\n" + "="*50)
    print("测试岗位匹配模块")
    print("="*50)
    
    matching_service = MatchingService()
    
    print("\n1. 测试智能匹配岗位...")
    result = matching_service.match_student_to_jobs(student_id, limit=10)
    assert result['success'], f"匹配岗位失败: {result.get('message')}"
    print(f"   匹配成功，共{result['data']['total_matched']}个匹配岗位")
    
    if result['data']['matched_jobs']:
        for item in result['data']['matched_jobs']:
            job = item['job']
            print(f"\n   岗位: {job['title']}")
            print(f"   匹配度: {item['match_score']}%")
            print(f"   详情: 专业{item['match_breakdown']['major']}% | 学历{item['match_breakdown']['degree']}% | 技能{item['match_breakdown']['skill']}%")
    
    print("\n2. 测试获取推荐岗位（分页）...")
    result = matching_service.get_recommended_jobs(student_id, page=1, page_size=5)
    assert result['success'], f"获取推荐岗位失败: {result.get('message')}"
    print(f"   获取推荐岗位成功，共{result['data']['pagination']['total']}个")
    
    print("\n3. 测试获取岗位匹配详情...")
    from models.models import Job, get_session
    session = get_session()
    job = session.query(Job).filter_by(status='approved').first()
    session.close()
    
    if job:
        result = matching_service.get_job_match_detail(student_id, job.id)
        assert result['success'], f"获取匹配详情失败: {result.get('message')}"
        print(f"\n   与岗位'{job.title}'的匹配详情:")
        print(f"     总匹配度: {result['data']['match_score']}%")
        breakdown = result['data']['match_breakdown']
        print(f"     - 专业匹配: {breakdown['major']}%")
        print(f"     - 学历匹配: {breakdown['degree']}%")
        print(f"     - 技能匹配: {breakdown['skill']}%")
        print(f"     - 城市匹配: {breakdown['city']}%")
        print(f"     - 薪资匹配: {breakdown['salary']}%")
        print(f"     - 经历匹配: {breakdown['experience']}%")
    
    print("\n✅ 岗位匹配模块测试通过!")
    return matching_service


def test_application_service(student_id, job_id1):
    print("\n" + "="*50)
    print("测试申请服务模块")
    print("="*50)
    
    app_service = ApplicationService()
    
    print("\n1. 测试收藏岗位...")
    result = app_service.add_favorite(student_id, job_id1)
    assert result['success'], f"收藏岗位失败: {result.get('message')}"
    print("   收藏岗位成功")
    
    print("\n2. 测试检查是否已收藏...")
    result = app_service.is_favorite(student_id, job_id1)
    assert result['success'], f"检查收藏失败: {result.get('message')}"
    assert result['data']['is_favorite'], "应该已收藏"
    print("   检查收藏通过")
    
    print("\n3. 测试获取收藏列表...")
    result = app_service.get_favorites(student_id)
    assert result['success'], f"获取收藏列表失败: {result.get('message')}"
    assert len(result['data']['favorites']) >= 1, "应该至少有1个收藏"
    print(f"   获取收藏列表成功，共{result['data']['pagination']['total']}个收藏")
    
    print("\n4. 测试投递岗位...")
    result = app_service.apply_job(student_id, job_id1)
    assert result['success'], f"投递岗位失败: {result.get('message')}"
    print(f"   投递岗位成功，匹配度: {result.get('match_score', 0)}%")
    application_id = result['application_id']
    
    print("\n5. 测试检查投递状态...")
    result = app_service.check_application_status(student_id, job_id1)
    assert result['success'], f"检查投递状态失败: {result.get('message')}"
    assert result['data']['has_applied'], "应该已投递"
    print(f"   投递状态: {result['data']['status_text']}")
    
    print("\n6. 测试获取投递列表...")
    result = app_service.get_applications(student_id)
    assert result['success'], f"获取投递列表失败: {result.get('message')}"
    assert len(result['data']['applications']) >= 1, "应该至少有1条投递"
    print(f"   获取投递列表成功，共{result['data']['pagination']['total']}条投递")
    
    print("\n7. 测试获取投递详情...")
    result = app_service.get_application_detail(student_id, application_id)
    assert result['success'], f"获取投递详情失败: {result.get('message')}"
    print(f"   投递详情获取成功，状态: {result['data'].get('status_text', '未知')}")
    
    print("\n8. 测试投递统计...")
    result = app_service.get_application_statistics(student_id)
    assert result['success'], f"获取投递统计失败: {result.get('message')}"
    print(f"   投递统计:")
    print(f"     - 总投递数: {result['data']['applications']['total']}")
    print(f"     - 收藏数: {result['data']['favorites']}")
    
    print("\n9. 测试取消收藏...")
    result = app_service.remove_favorite(student_id, job_id1)
    assert result['success'], f"取消收藏失败: {result.get('message')}"
    print("   取消收藏成功")
    
    print("\n✅ 申请服务模块测试通过!")
    return app_service


def verify_company_for_test():
    auth = AuthService()
    auth.login('test_admin', '123456')
    admin_id = auth.current_user.id
    
    admin_service = AdminService()
    
    result = admin_service.get_pending_companies()
    if result['success'] and result['data']['companies']:
        company_id = result['data']['companies'][0]['id']
        admin_service.verify_company(admin_id, company_id, 'approved')
        print("   企业已通过管理员审核")


def run_all_tests():
    print("\n" + "="*60)
    print("{'开始系统测试':^60}")
    print("="*60)
    
    clean_database()
    
    try:
        auth = test_auth_service()
        
        student_service, student_id = test_student_service()
        
        print("\n[预处理] 管理员审核企业...")
        verify_company_for_test()
        
        company_service, company_id, job_id1, job_id2 = test_company_service()
        
        admin_service = test_admin_service(job_id1, job_id2)
        
        matching_service = test_matching_service(student_id)
        
        app_service = test_application_service(student_id, job_id1)
        
        print("\n" + "="*60)
        print("{'所有测试通过! 系统运行正常.':^60}")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    run_all_tests()
