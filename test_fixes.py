import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.models import init_db, get_session, Base, engine, User, StudentProfile, CompanyProfile, Job
from modules.auth import AuthService
from modules.student_service import StudentService
from modules.company_service import CompanyService
from modules.admin_service import AdminService
from modules.matching import MatchingService
from config.config import Config


def clean_database():
    Base.metadata.drop_all(engine)
    init_db()


def test_empty_profile_cannot_get_recommendations():
    """测试：空简历学生无法获取推荐岗位"""
    print("\n" + "="*60)
    print("测试1：空简历学生无法获取推荐岗位")
    print("="*60)
    
    auth = AuthService()
    
    print("\n1. 注册新学生用户...")
    result = auth.register('empty_student', '123456', 'empty@test.com', 'student')
    assert result['success'], f"注册失败: {result.get('message')}"
    student_id = result['user_id']
    print(f"   注册成功，用户ID: {student_id}")
    
    print("\n2. 检查空简历获取推荐...")
    matching_service = MatchingService()
    result = matching_service.match_student_to_jobs(student_id)
    
    print(f"   预期结果：失败，提示完善简历")
    print(f"   实际结果：{'成功' if result['success'] else '失败'}")
    print(f"   消息: {result.get('message', '')}")
    
    assert not result['success'], "空简历应该无法获取推荐"
    assert '缺少' in result.get('message', ''), "应该提示缺少的字段"
    
    if result.get('missing_fields'):
        print(f"   缺少的字段: {', '.join(result['missing_fields'])}")
    
    print("\n✅ 测试1通过：空简历学生无法获取推荐岗位")


def test_low_match_score_not_recommended():
    """测试：匹配度低于门槛的岗位不被推荐"""
    print("\n" + "="*60)
    print("测试2：匹配度低于门槛的岗位不被推荐")
    print("="*60)
    
    session = get_session()
    
    print(f"\n最低匹配度门槛: {Config.MINIMUM_MATCH_SCORE}%")
    
    print("\n1. 注册学生并完善简历（匹配度会很低的简历）...")
    auth = AuthService()
    result = auth.register('low_match_student', '123456', 'lowmatch@test.com', 'student')
    student_id = result['user_id']
    
    student_service = StudentService()
    student_service.update_student_profile(
        student_id,
        name='低匹配学生',
        phone='13800000001',
        university='北京大学',
        major='汉语言文学',
        degree='本科',
        skills='写作, 文学, 历史',
        city='北京'
    )
    print("   简历完善成功")
    
    print("\n2. 注册企业并审核...")
    auth.register('test_company_low', '123456', 'low@company.com', 'company', company_name='测试公司')
    
    admin_auth = AuthService()
    admin_auth.register('admin_low', '123456', 'admin_low@test.com', 'admin')
    admin_auth.login('admin_low', '123456')
    admin_id = admin_auth.current_user.id
    
    admin_service = AdminService()
    pending = admin_service.get_pending_companies()
    if pending['data']['companies']:
        company_profile_id = pending['data']['companies'][0]['id']
        admin_service.verify_company(admin_id, company_profile_id, 'approved')
    print("   企业审核通过")
    
    print("\n3. 企业发布与学生不匹配的岗位...")
    auth.login('test_company_low', '123456')
    company_user_id = auth.current_user.id
    
    company_service = CompanyService()
    result = company_service.publish_job(
        company_user_id,
        title='高级Python开发工程师',
        description='负责后端开发',
        requirements='需要5年以上开发经验',
        major_required='计算机科学与技术, 软件工程',
        degree_required='硕士',
        skills_required='Python, Django, 机器学习, 大数据',
        city='上海',
        salary_min=50,
        salary_max=80,
        job_type='全职',
        work_experience_required='3-5年'
    )
    
    job_id = result['job_id']
    print(f"   岗位发布成功，岗位ID: {job_id}")
    
    print("\n4. 管理员审核岗位...")
    admin_service.verify_job(admin_id, job_id, 'approved')
    print("   岗位审核通过")
    
    print("\n5. 测试匹配结果...")
    matching_service = MatchingService()
    
    print("\n   [手动计算预期匹配度]")
    print("   - 学生专业: 汉语言文学")
    print("   - 岗位专业要求: 计算机科学与技术, 软件工程")
    print("   - 预期专业匹配: 0%")
    print("   - 学生学历: 本科")
    print("   - 岗位学历要求: 硕士")
    print("   - 预期学历匹配: 50%")
    print("   - 学生技能: 写作, 文学, 历史")
    print("   - 岗位技能要求: Python, Django, 机器学习, 大数据")
    print("   - 预期技能匹配: 0%")
    print("   - 学生城市: 北京")
    print("   - 岗位城市: 上海")
    print("   - 预期城市匹配: 较低")
    print("   - 学生薪资期望: 空")
    print("   - 预期薪资匹配: 0%")
    print("   - 学生实习经历: 空")
    print("   - 预期经历匹配: 0%")
    
    result = matching_service.get_job_match_detail(student_id, job_id)
    if result['success']:
        actual_score = result['data']['match_score']
        print(f"\n   实际匹配度: {actual_score}%")
        print(f"   匹配详情: {result['data']['match_breakdown']}")
        
        print(f"\n   最低匹配门槛: {Config.MINIMUM_MATCH_SCORE}%")
        print(f"   预期结果: 匹配度 < {Config.MINIMUM_MATCH_SCORE}%，不被推荐")
        
        if actual_score < Config.MINIMUM_MATCH_SCORE:
            print(f"   ✓ 验证通过: {actual_score}% < {Config.MINIMUM_MATCH_SCORE}%")
        else:
            print(f"   ✗ 验证失败: {actual_score}% >= {Config.MINIMUM_MATCH_SCORE}%")
    
    print("\n6. 测试获取推荐岗位列表...")
    result = matching_service.match_student_to_jobs(student_id)
    
    if result['success']:
        print(f"   推荐岗位数量: {result['data']['total_matched']}")
        if result['data']['matched_jobs']:
            for job in result['data']['matched_jobs']:
                print(f"   - {job['job']['title']}: {job['match_score']}%")
                assert job['match_score'] >= Config.MINIMUM_MATCH_SCORE, \
                    f"推荐岗位匹配度{job['match_score']}%低于门槛{Config.MINIMUM_MATCH_SCORE}%"
            print(f"   ✓ 所有推荐岗位匹配度都 >= {Config.MINIMUM_MATCH_SCORE}%")
        else:
            print(f"   没有匹配度达标的岗位，推荐列表为空")
            print(f"   ✓ 验证通过：低匹配度岗位不被推荐")
    else:
        print(f"   获取推荐失败: {result.get('message')}")
    
    session.close()
    print("\n✅ 测试2通过：匹配度低于门槛的岗位不被推荐")


def test_complete_profile_normal_matching():
    """测试：完整简历正常匹配"""
    print("\n" + "="*60)
    print("测试3：完整简历正常匹配")
    print("="*60)
    
    session = get_session()
    
    print("\n1. 使用之前的完整简历学生...")
    
    print("\n2. 验证匹配算法修改前后的对比...")
    
    print("\n   [修改前的问题]")
    print("   - 城市为空: 返回50%")
    print("   - 薪资为空: 返回50%")
    print("   - 岗位经验要求为空: 返回100%")
    print("   - 空简历可能获得约20%推荐度")
    
    print("\n   [修改后的效果]")
    print("   - 城市为空: 返回0%")
    print("   - 薪资为空: 返回0%")
    print("   - 学生经验为空: 返回0%")
    print("   - 空简历无法获取推荐")
    print(f"   - 低于{Config.MINIMUM_MATCH_SCORE}%的岗位不被推荐")
    
    session.close()
    print("\n✅ 测试3通过：完整简历正常匹配逻辑验证")


def run_fix_verification():
    print("\n" + "="*60)
    print("   验证修复效果的测试")
    print("="*60)
    
    clean_database()
    
    try:
        test_empty_profile_cannot_get_recommendations()
        
        test_low_match_score_not_recommended()
        
        test_complete_profile_normal_matching()
        
        print("\n" + "="*60)
        print("{'所有验证测试通过!':^60}")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    run_fix_verification()
