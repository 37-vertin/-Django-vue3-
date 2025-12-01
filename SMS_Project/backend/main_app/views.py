from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
# 确保导入了所有模型
from .models import Students, Teachers, SuperTeachers 
from django.contrib.auth import SESSION_KEY, BACKEND_SESSION_KEY # 👈 新增
from django.conf import settings # 👈 新增
from django.contrib.auth import SESSION_KEY, BACKEND_SESSION_KEY, authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 🚨 确保这三项已导入，它们是手动设置 Session 必需的常量
from django.contrib.auth import authenticate, SESSION_KEY, BACKEND_SESSION_KEY 
from django.conf import settings 
# 确保导入 Session 认证和权限类
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
# views.py 
# ... 
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .permissions import IsSuperTeacherNoAuth # 导入新的权限类
# ...
# 🚨 关键：确保导入 method_decorator
from django.utils.decorators import method_decorator 
# 🚨 确保导入 csrf_exempt
from django.views.decorators.csrf import csrf_exempt
# 🚨 关键：导入 Session 认证所需的模块
from django.contrib.auth import SESSION_KEY, BACKEND_SESSION_KEY
from django.conf import settings 
@method_decorator(csrf_exempt, name='dispatch')
class MultiLoginAPIView(APIView):
    authentication_classes = [] 
    permission_classes = []

    def post(self, request):
        identifier = request.data.get('identifier')
        password = request.data.get('password')
        print(f"DEBUG AUTH: Received Identifier: {identifier}, Password: {password}")

        user = authenticate(request, username=identifier, password=password)

        if user is not None:
            
            # ⬇️ 【关键修正】：手动设置会话键，绕过 login() 的副作用
            # 这会建立一个有效的会话，并在响应中发送 sessionid Cookie
            request.session[SESSION_KEY] = user.pk 
            
            # 确保会话中间件能找到正确的认证后端
            # 假设您在 settings.py 中配置了 AUTHENTICATION_BACKENDS，这里取第一个
            # 🚨 确保 settings.AUTHENTICATION_BACKENDS 至少有一个元素
            try:
                backend_path = settings.AUTHENTICATION_BACKENDS[0]
                request.session[BACKEND_SESSION_KEY] = backend_path
                request.session.modified = True # 确保标记已修改
                request.session.save()
            except IndexError:
                print("🚨 WARNING: AUTHENTICATION_BACKENDS is empty in settings.py!")
                return Response({"message": "Server configuration error."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            request.session.modified = True # 标记会话已修改，确保保存
            
            # ------------------------------------------------------------
            
            # 确定角色代码和名称
            if isinstance(user, Students):
                role_code = 0 
                name_attr = 'student_name'
            elif isinstance(user, SuperTeachers):
                role_code = 2 
                name_attr = 'super_teacher_name'
            elif isinstance(user, Teachers):
                role_code = 1 
                name_attr = 'teacher_name'
            else:
                role_code = 99 # 未知角色
                name_attr = None

            # 获取正确的用户姓名
            name = getattr(user, name_attr, identifier) if name_attr else identifier

            # 返回成功响应
            return Response({
                'message': '登录成功',
                'id': identifier,
                'roleCode': role_code, 
                'name': name,
            }, status=status.HTTP_200_OK)
            
        else:
            # 认证失败
            return Response(
                {'detail': '账号或密码不正确。', 'roleCode': 1}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
# main_app/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Students, SCourse, Course # 确保导入了所有相关模型
from django.db.models import Q # 用于复杂的查询

# ------------------------------------------------
# 确保 MultiLoginAPIView 位于此文件的上方或下方，不影响
# ------------------------------------------------

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了 Students, SCourse, Course 模型
from .models import Students, SCourse, Course 

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了所有必要的模型，例如 Students, SCourse, Course

class StudentCourseListView(APIView):
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        student_id = request.query_params.get('studentId')
        print(f"DEBUG VIEWS: Received studentId parameter: {student_id}")

        if not student_id:
            return Response(
                {'message': '缺少学生 ID (studentId) 查询参数。'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # 1. 验证学生 ID 是否存在
            student = Students.objects.get(student_id=student_id)
            print(f"DEBUG VIEWS: Found Student object for ID: {student_id}")
            
            # 2. 构造并执行原始 SQL 查询 (raw query)
            
            sql_query = f"""
                SELECT
                    sc."STUDENT_ID",
                    sc."COURSE_ID",
                    sc."COURSE_NAME",
                    sc."COURSE_CREDICT",
                    sc."SCORE",
                    c."TEACHER_NAME" AS tname,  -- 从 c 表获取，使用小写别名
                    c."PLACE" AS place,         -- 从 c 表获取，使用小写别名
                    c."TIME" AS time            -- 从 c 表获取，使用小写别名
                FROM
                    S_COURSE sc
                INNER JOIN
                    COURSE c ON sc."COURSE_ID" = c."COURSE_ID"
                WHERE
                    sc."STUDENT_ID" = %s
            """
            
            scourses_data = SCourse.objects.raw(sql_query, [student_id])
            
            # 3. 格式化数据并返回
            course_list = []
            
            for sc in scourses_data:
                # 所有 JOIN 进来的字段都以小写别名访问
                course_list.append({
                    'course_code': sc.course_id, 
                    'course_name': sc.course_name, 
                    'teacher_name': sc.tname, 
                    'credit': sc.course_credict, 
                    'score': sc.score, 
                    'location': sc.place, 
                    'time': sc.time, 
                })
            
            scount = len(course_list) 
            print(f"DEBUG VIEWS: SCourse records found for {student_id}: {scount}")

            return Response({
                'message': '查询成功',
                'student_id': student_id,
                'courses': course_list
            }, status=status.HTTP_200_OK)

        except Students.DoesNotExist:
            print(f"DEBUG VIEWS: ERROR - Student ID {student_id} not found in database.")
            return Response(
                {'message': f'学生 ID {student_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:
            print(f"DEBUG VIEWS: FATAL DATABASE ERROR: {e}")
            return Response(
                {'message': '查询课程数据失败，请联系管理员。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Students, SCourse, Course # 确保导入了所有必要的模型


# ------------------------------------------------
# 成绩查询视图
# ------------------------------------------------
# ------------------------------------------------
# 成绩查询视图
# ------------------------------------------------
def calculate_grade_point(score):
    """根据分数计算绩点 (GPA)"""
    # ... (此处省略 calculate_grade_point 函数的完整代码，
    # 请使用你之前提供的计算逻辑，例如 90分=4.0, 85分=3.7 等)
    try:
        score = float(score)
    except (ValueError, TypeError):
        return 0.0

    if score >= 90:
        return 4.0
    elif score >= 85:
        return 3.7
    elif score >= 82:
        return 3.3
    elif score >= 78:
        return 3.0
    elif score >= 75:
        return 2.7
    elif score >= 72:
        return 2.3
    elif score >= 68:
        return 2.0
    elif score >= 66:
        return 1.7
    elif score >= 64:
        return 1.5
    elif score >= 60:
        return 1.0
    else:
        return 0.0
    
class StudentScoreAPIView(APIView):
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        student_id = request.query_params.get('studentId')
        
        if not student_id:
            return Response(
                {'message': '缺少学生 ID (studentId) 查询参数。'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # 1. 验证学生 ID
            # 注意：如果 Students.objects.get(student_id=student_id) 失败，会进入 DoesNotExist 异常块
            student = Students.objects.get(student_id=student_id)
            
            # 2. ORM 查询
            scourses = SCourse.objects.filter(student=student) 
            
            total_credits = 0.0
            total_gpa_points = 0.0
            score_list = []
            
            for sc in scourses:
                # 确保学分可以转换为浮点数
                try:
                    credit = float(sc.course_credict) if sc.course_credict is not None else 0.0
                except (ValueError, TypeError):
                    credit = 0.0
                
                # --- 修正逻辑开始 ---
                
                # 1. 累加总学分 (Total Credits - 分母)
                # 只要学分有效，无论是否有分数，都应计入总学分。
                if credit > 0:
                    total_credits += credit 
                
                # 计算单科绩点。注意：calculate_grade_point(None) 应返回 0.0
                grade_point = calculate_grade_point(sc.score) 
                
                # 2. 累加总绩点乘积 (Total GPA Points - 分子)
                # 仅在有有效分数 (sc.score is not None) 且学分 > 0 时，才累加绩点乘积。
                if sc.score is not None and credit > 0:
                    # 不再重复累加 total_credits!
                    total_gpa_points += grade_point * credit
                                    
                # --- 修正逻辑结束 ---
                                
                score_list.append({
                    'course_code': sc.course_id, 
                    'course_name': sc.course_name, 
                    'credit': credit, 
                    # 确保 None 值传给前端是 null，而不是 0.0
                    'score': float(sc.score) if sc.score is not None else None,
                    'gpa': grade_point 
                })

            # 计算总平均绩点 (Total GPA)
            total_gpa = total_gpa_points / total_credits if total_credits > 0 else 0.0
            
            return Response({
                'message': '查询成功',
                'student_id': student_id,
                'total_gpa': round(total_gpa, 3), # 后端负责精确计算
                'scores': score_list
            }, status=status.HTTP_200_OK)

        except Students.DoesNotExist:
            return Response(
                {'message': f'学生 ID {student_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:
            # 捕获所有其他异常，例如数据库错误
            print(f"DEBUG VIEWS: FATAL ERROR: {e}")
            return Response(
                {'message': '查询成绩数据失败，请联系管理员。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
# main_app/views.py (或您的 API 视图文件)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保 Students 模型已正确导入
# from .models import Students 


class StudentInfoAPIView(APIView):
    # 允许无需认证访问
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        """
        根据学生 ID 查询学生个人信息。
        """
        student_id = request.query_params.get('studentId')
        
        if not student_id:
            return Response(
                {'message': '缺少学生 ID (studentId) 查询参数。'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # 1. ORM 查询：根据 student_id 获取学生对象
            student = Students.objects.get(student_id=student_id)
            
            # 2. 组织返回数据
            data = {
                # 对应前端界面字段
                'name': student.student_name,
                'student_id': student.student_id,
                'college': student.college,
                'major': student.major,
                'gender': student.gender,         # 对应 '性别' 字段
                'admission_year': student.enrollmentyear, # 对应 '入学年份' 字段
                'email': student.email,
                'phone': student.phone,
                # 备注: 您的模型中没有 '班级' 字段，所以该字段没有在返回值中体现。
            }
            
            # 3. 数据清洗：将 None/空值/整型转换为友好的 'N/A' 字符串
            for key, value in data.items():
                # 特别处理 EnrollmentYear 字段，确保它以字符串形式返回
                if key == 'admission_year' and value is not None:
                    data[key] = str(value)
                elif value is None or value == '':
                    data[key] = 'N/A'

            return Response(data, status=status.HTTP_200_OK)

        except Students.DoesNotExist:
            return Response(
                {'message': f'学生 ID {student_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:
            # 捕获所有其他异常，例如数据库连接错误等
            print(f"DEBUG VIEWS: 查询学生信息失败: {e}")
            return Response(
                {'message': '查询学生信息失败，服务器内部错误。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
# views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import F # 用于 F 表达式，确保查询效率

# 导入您的模型
from .models import Teachers, Course 
import traceback


class TeacherCourseListAPIView(APIView):
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        """
        根据教师 ID (teacherId) 获取其所有授课课程列表。
        """
        # 🌟 teacher_id 必须在 try 块外部获取和定义
        teacher_id = request.query_params.get('teacherId')
        print("--- 🌟 TeacherCourseListAPIView HAS BEEN HIT! ---") 
        
        # 检查参数是否存在，这是第一个 return 路径
        if not teacher_id:
            return Response(
                {'message': '缺少教师 ID (teacherId) 查询参数。'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            teacher = Teachers.objects.get(teacher_id=teacher_id)
            print("DEBUG: Found Teacher.") 
            
            # 🌟 关键修正：使用 teacher_id 属性查询
            courses = Course.objects.filter(teacher_id=teacher.teacher_id) 
            print(f"DEBUG: Found {courses.count()} Courses.") 
            
            course_list = []
            
            # 3. 组织返回数据
            for c in courses:
                # 检查这里是否崩溃：特别是 DecimalField 到 float 的转换
                credit_value = float(c.course_credit) if c.course_credit is not None else 0.0

                course_list.append({
                    'id': c.course_id,       
                    'code': str(c.course_id), 
                    'name': c.course_name,   
                    'term': '2024秋季',       
                    'className': c.place if c.place else 'N/A',
                    'credit': credit_value,
                    'teacher': c.teacher_name, 
                    'teacherId': teacher_id
                })

            return Response({
                'message': '课程列表加载成功',
                'teacherId': teacher_id,
                'courses': course_list
            }, status=status.HTTP_200_OK)

        except Teachers.DoesNotExist:
            return Response(
                {'message': f'教师 ID {teacher_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:
            traceback.print_exc() # 打印详细错误
            print(f"DEBUG VIEWS: 加载教师课程失败，内部错误: {e}")
            return Response(
                {'message': f'加载课程列表失败，服务器内部错误。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
# views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

# 导入您的模型
from .models import SCourse 


from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了您创建的 CourseGradeLock 模型
from .models import SCourse, CourseGradeLock # 假设您的模型都在 .models 中

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal # 导入 Decimal 类型
# 确保导入了正确的模型 SCourse, Students, Course

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from main_app.models import SCourse # 确保这里的导入路径正确

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny # 确保导入
from decimal import Decimal
from django.db import transaction
from .permissions import IsTeacherNoAuth
# 假设您的模型 SCourse 和 CourseGradeLock 已正确导入
# from your_app_name.models import SCourse, CourseGradeLock 
# ----------------------------------------------------------------------------------
# 注意：SCourse 和 CourseGradeLock 需要在 views.py 文件顶部导入
# ----------------------------------------------------------------------------------

class TeacherScoreUpdateAPIView(APIView):
    # 🚨 关键修改：临时允许匿名访问，解决您之前遇到的 401 Unauthorized 错误
    authentication_classes = []
    permission_classes = [IsTeacherNoAuth]
    
    def post(self, request, *args, **kwargs):
        # ⚠️ 数据结构调整：前端现在应该发送 courseId 和 scores 列表
        course_id = request.data.get('courseId')
        # 期望接收到一个学生分数列表，例如: [{'studentId': 'S001', 'score': 90.5}, ...]
        scores_data = request.data.get('scores', []) 
        
        # 调试点 1: 确认接收到的数据
        print("--- 批量更新调试开始 ---")
        print(f"1. 接收到的课程ID: {course_id}")
        print(f"   接收到的学生分数记录数: {len(scores_data)}")
        
        
        if not course_id or not scores_data:
            print("1. 错误：缺少 courseId 或 scores_data。")
            return Response({"message": "请求参数不完整。"}, status=status.HTTP_400_BAD_REQUEST)

        updated_count = 0
        
        try:
            # 2. 核心事务：确保所有更新和锁定操作原子化
            with transaction.atomic():
                
                # 2.1 遍历并更新每条分数记录
                for item in scores_data:
                    student_id = item.get('studentId')
                    raw_score = item.get('score')
                    
                    try:
                        # 校验分数并转换为 Decimal
                        new_score = Decimal(str(raw_score))
                        if not (Decimal('0') <= new_score <= Decimal('100')):
                            # 如果分数非法，抛出异常，触发事务回滚
                            raise ValueError(f"分数 {raw_score} 超出有效范围。")

                    except Exception as e:
                        # 捕获分数转换或校验错误，返回 400
                        print(f"2. 错误：学生 {student_id} 的分数格式错误或无效。")
                        return Response({"message": f"学生 {student_id} 的分数格式或值无效: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
                    
                    # 使用 filter().update() 进行批量更新 (虽然在循环内，但比 load-modify-save 快)
                    count = SCourse.objects.filter(
                        student__student_id=student_id,  # 关联 Students 表的主键
                        course__course_id=course_id      # 关联 Course 表的主键
                    ).update(score=new_score)
                    
                    if count == 0:
                        print(f"2. 警告：未找到学生 {student_id} 在课程 {course_id} 中的选课记录。该记录跳过更新。")
                    
                    updated_count += count
                
                # 2.2 锁定成绩
                # CourseGradeLock 确保该课程的锁定状态被设为 True
                lock, created = CourseGradeLock.objects.update_or_create(
                    course_id=course_id, 
                    defaults={'is_locked': True}
                )
                
                # 调试点 3: 确认锁定操作
                lock_action = "创建并锁定" if created else "更新为锁定"
                print(f"3. ✅ 成绩锁定状态操作: {lock_action}。")

            # 4. 操作成功，事务提交
            print(f"4. 最终更新记录总数: {updated_count}")
            print("--- 批量更新调试结束 ---")
            
            # 返回锁定状态，供前端更新 UI
            return Response({"message": f"成功提交并锁定了 {updated_count} 条成绩记录。", "isLocked": True}, status=status.HTTP_200_OK)

        except Exception as e:
            # 捕获所有数据库/事务错误，事务将自动回滚
            print(f"3. ❌ 数据库事务失败或发生未知错误: {e}")
            return Response({"message": f"成绩提交和锁定失败，数据已回滚: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 假设您的模型：
# TCourse: 教师-课程表
# Students: 学生信息表
# SCourse: 学生-课程-成绩表
from .models import Course, Students, SCourse, Teachers


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了所有必要的模型，特别是新的 CourseGradeLock
from .models import SCourse, Course, CourseGradeLock # 假设 Students, Teachers, CourseGradeLock, SCourse 都已导入

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了所有必需的模型
from main_app.models import SCourse, CourseGradeLock, Students, Course # 假设它们都在 main_app.models 中
import decimal # 用于处理 DecimalField 转换
from .permissions import IsTeacherNoAuth

class TeacherCourseStudentsAPIView(APIView):
    # 鉴权和权限根据您的项目实际配置，这里暂设为开放
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        """
        根据课程 ID 获取该课程下所有学生的成绩信息，并附带成绩锁定状态。
        需要接收查询参数: courseId
        """
        # 1. 获取查询参数
        course_id = request.query_params.get('courseId')
        
        if not course_id:
            return Response(
                {'message': '缺少课程 ID (courseId) 查询参数。'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 🌟 2. 检查成绩锁定状态 (逻辑保持不变)
        is_locked = False
        try:
            lock_record = CourseGradeLock.objects.get(course_id=course_id)
            is_locked = lock_record.is_locked
        except CourseGradeLock.DoesNotExist:
            pass
        except Exception as e:
            print(f"DEBUG VIEWS: 查询锁定状态失败: {e}")
            
        try:
            # 3. 查询数据: 获取所有选修了该课程的学生及他们的成绩记录
            # 使用 select_related('student') 预加载 Students 对象
            student_scores_records = SCourse.objects.filter(course_id=course_id).select_related('student')
            
            student_list = []
            
            # 4. 遍历并组织返回数据
            for record in student_scores_records:
                # 如果关联对象不存在，跳过
                if not record.student:
                    print(f"DEBUG VIEWS: 警告：SCourse 记录 {record.pk} 缺少关联的 Student 对象。")
                    continue
                    
                student_id = record.student_id
                
                # ✅ 修正 1: student_name 字段名正确，但 class_name 不存在。
                # 假设返回 'major' (专业) 作为班级信息
                student_name = getattr(record.student, 'student_name', 'N/A')
                class_name = getattr(record.student, 'major', 'N/A') # 💡 关键修正: 使用 Students 模型中的 'major' 字段替代 'class_name'
                
                # ✅ 修正 2: 学分 (course_credict) 直接位于 SCourse 模型上，简化获取逻辑
                credit_value = record.course_credict
                try:
                    # 将 DecimalField 转换为 float 或保持 None
                    credit = float(credit_value) if credit_value is not None else None
                except (decimal.InvalidOperation, TypeError):
                    print(f"DEBUG VIEWS: 警告：学分字段 {credit_value} 格式错误。")
                    credit = None
                
                # 成绩 (score) 字段直接位于 SCourse 模型上
                score_value = record.score
                try:
                    score = float(score_value) if score_value is not None else None
                except (decimal.InvalidOperation, TypeError):
                    score = None # 成绩格式错误
                    
                student_list.append({
                    'studentId': student_id,
                    'studentName': student_name,
                    'className': class_name, 
                    'credit': credit,
                    'score': score, 
                })

            # 5. 返回成功的响应
            return Response({
                'message': '学生名单加载成功',
                'courseId': course_id,
                'isLocked': is_locked, 
                'students': student_list 
            }, status=status.HTTP_200_OK)

        except Exception as e:
            # 捕获所有其他异常
            import traceback
            print(f"DEBUG VIEWS: 加载课程 {course_id} 的学生名单失败: {e}")
            print(traceback.format_exc()) # 打印堆栈信息帮助调试
            return Response(
                {'message': '加载学生名单失败，服务器内部错误。', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
# views.py

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Teachers # 仅导入 Teachers 模型

# ---------------------------------------------------------------------

## 辅助函数：查询和格式化教师数据 (仅 Teachers 表)
def get_teacher_data_from_teachers_table(teacher_id):
    """
    根据 ID 仅从 Teachers 表中查询数据并格式化，
    以匹配前端 teacherInfo 对象的结构。
    """
    try:
        # 查找 Teachers 表中该 ID 且状态为激活的记录
        teacher = Teachers.objects.get(teacher_id=teacher_id, status=True)
        
        # 字段映射
        return {
            "name": teacher.teacher_name,
            "title": teacher.title,
            "department": teacher.department,
            "employeeId": teacher.teacher_id,
            "researchArea": teacher.research_area, 
            "email": teacher.email,
            "phone": teacher.phone,
        }
        
    except Teachers.DoesNotExist:
        return None 
    except Exception as e:
        print(f"Error fetching teacher info from Teachers table: {e}")
        return None


# --- 后端视图函数：获取教师信息 ---
@require_http_methods(["GET"])
def get_teacher_info_view(request, employee_id=None):
    """
    根据 employee_id 或当前登录用户获取教师详情信息的 API 视图，
    仅查询 Teachers (普通教师) 表。
    """
    
    # 1. 确定要查询的 ID
    target_id = None
    if employee_id:
        target_id = employee_id
    elif request.user.is_authenticated:
        # 假设当前登录用户的 username 就是其 teacher_id
        target_id = request.user.username 
    
    if not target_id:
        return JsonResponse({"error": "请提供教师工号或登录账户。"}, status=400)
        
    # 2. 查询数据 (仅调用 Teachers 表的查询函数)
    teacher_info = get_teacher_data_from_teachers_table(target_id)
    
    # 3. 返回响应
    if teacher_info:
        return JsonResponse(teacher_info)
    else:
        return JsonResponse({"error": "未找到工号为 %s 的教师信息，或账户状态异常" % target_id}, status=404)
    
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

# 假设您的模型已正确导入
from .models import Course, Teachers 

class SuperTeacherCourseListAPIView(APIView):
    """
    教务处/管理员角色的教师授课课程查询接口。
    GET: 获取所有教师授课课程列表，支持通过学期 (term) 和搜索关键词 (search) 进行筛选。
    """
    # 鉴权和权限配置（请根据您的项目实际配置）
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        # 1. 获取查询参数
        # 注意：前端 Vue 组件依赖这些参数进行筛选
        term_filter = request.query_params.get('term', None)
        search_term = request.query_params.get('search', None)

        # 2. 基础查询集
        # 使用 select_related 预先加载关联的 Teachers 表数据，以减少查询次数
        queryset = Course.objects.select_related('teacher').all()

        # 3. 应用搜索筛选 (搜索教师ID/姓名或课程名称)
        if search_term:
            search_term_lower = search_term.lower()
            # 构造 Q 对象进行 OR 查询 (Q(A) | Q(B) | Q(C))
            q_objects = Q(teacher__teacher_name__icontains=search_term_lower) | \
                        Q(teacher__teacher_id__icontains=search_term_lower) | \
                        Q(course_name__icontains=search_term_lower)
            
            queryset = queryset.filter(q_objects)
        
        # 4. 排序
        # 默认按课程ID升序排列，以便前端进行二次排序
        queryset = queryset.order_by('course_id')
        
        # 5. 手动组织返回数据
        course_list = []
        for course in queryset:
            teacher_obj = course.teacher
            
            # --- 字段映射和格式化 ---
            
            # 获取教师信息
            teacher_id = teacher_obj.teacher_id if teacher_obj else None
            teacher_name = teacher_obj.teacher_name if teacher_obj else course.teacher_name # 优先从Teachers表取
            
            # 整合上课时间/地点
            time_location = f"{course.time or '时间待定'}, {course.place or '地点待定'}"
            
            # ⚠️ 注意：Course 表中没有 term 字段，前端依赖这个字段进行筛选和排序。
            # 这里我们使用一个默认值或一个从课程 ID 导出的模拟值来满足前端结构。
            # 如果需要真实的学期筛选，您必须修改 Course 模型或添加关联表。
            simulated_term = '2024-2025 秋季'
            
            # 如果前端进行了学期筛选，这里应模拟匹配（由于数据库未实现 term，此步骤无效）
            if term_filter and simulated_term != term_filter:
                continue

            course_list.append({
                # 确保字段名为 camelCase，与前端 Vue 组件匹配
                'id': course.course_id, # 前端用于 key
                'term': simulated_term,
                'teacherId': teacher_id,
                'teacherName': teacher_name,
                'courseCode': course.course_id, # 使用 course_id 作为课程代码
                'courseName': course.course_name,
                'credit': float(course.course_credit) if course.course_credit else None,
                # 注意：前端的 mock 数据有 className 字段，但 Course 表中没有，我们将其移除或设为 None
                # 如果需要班级信息，需要从 SCourse 关联回 Students 才能获得。
                # 由于此视图是课程查询，我们忽略 className。
                'timeLocation': time_location,
            })
            
        # 6. 返回成功的响应
        return Response({
            "message": "Successfully retrieved teacher course list.",
            "courses": course_list # 返回课程列表
        }, status=status.HTTP_200_OK)
        
class SuperTeacherAllCoursesAPIView(APIView):
    """
    【修改后】获取系统中所有课程的列表（不依赖 URL 中的 teacherId 参数）。
    GET /api/super/all-courses/
    """
    authentication_classes = [] 
    permission_classes = []
    
    def get(self, request):
        # 🌟 移除获取 teacher_id 的代码，因为它不再需要或不从 URL 获取。
        # teacher_id = request.query_params.get('teacherId')
        
        # 仅打印一个调试信息，确认请求到达
        print("DEBUG: 尝试访问 /api/super/all-courses/ 接口。")
        
        try:
            # 1. 查询系统中所有的课程
            all_courses = Course.objects.all()
            
            course_list = []
            
            for course in all_courses:
                # 查找对应的普通教师信息（以获取准确的教师姓名）
                teacher_obj = None
                if course.teacher_id:
                     try:
                         # 使用 course.teacher_id 从 Teachers 表中查找教师对象
                         teacher_obj = Teachers.objects.get(teacher_id=course.teacher_id)
                     except Teachers.DoesNotExist:
                         pass
                 
                # 优先使用 Teachers 表中的姓名，否则使用 Course 表中预留的姓名
                teacher_name = teacher_obj.teacher_name if teacher_obj else course.teacher_name 
                simulated_term = '2024-2025 秋季'

                course_list.append({
                    'id': course.course_id,      
                    'code': str(course.course_id),
                    'name': course.course_name,  
                    'term': simulated_term,      
                    'className': course.place if course.place else 'N/A', 
                    # 确保学分转换为 float，处理可能存在的 None 或 Decimal
                    'credit': float(course.course_credit) if course.course_credit else 0.0,
                    'teacher': teacher_name, 
                    'teacherId': course.teacher_id # 课程本身的任课教师ID
                })

            return Response({
                'message': '所有课程列表加载成功',
                # 🌟 移除返回 JSON 中的 teacherId 字段
                'courses': course_list 
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            # 记录服务器错误
            print(f"FATAL ERROR SuperTeacherAllCoursesAPIView: {e}")
            return Response(
                {'message': '查询所有课程失败，服务器内部错误。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
# main_app/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了 SuperTeachers 模型
from .models import SuperTeachers 

# ... (保持现有其他视图不变)

# =======================================================
# 超级教师信息查询视图 SuperTeacherInfoAPIView
# GET /api/super/info/?teacherId=ST001
# =======================================================
class SuperTeacherInfoAPIView(APIView):
    """
    根据超级教师工号查询教师的详细信息。
    """
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        # ⚠️ 注意：这里使用 teacherId 作为查询参数，但它对应 SuperTeachers 表中的 super_teacher_id
        super_teacher_id = request.query_params.get('teacherId')

        if not super_teacher_id or not super_teacher_id.upper().startswith('ST'):
            return Response(
                {'message': '需要提供有效的超级教师工号 (STxxxx) 进行查询。'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # 1. 查询 SuperTeachers 表
            teacher = SuperTeachers.objects.get(super_teacher_id=super_teacher_id)
            
            # 2. 构造响应数据
            # 由于 models.py 中 SuperTeachers 没有 gender 字段，我们进行模拟
            # 如果您的数据库中有该字段，请直接使用 teacher.gender
            gender_simulated = '女' if teacher.super_teacher_name.endswith('华') else '男'

            response_data = {
                # 字段名与 Vue 组件中的 teacherInfo 属性完全匹配
                'name': teacher.super_teacher_name,
                'title': teacher.title or '管理员', # 提供默认值
                'department': teacher.department or '管理中心', 
                'employeeId': teacher.super_teacher_id,
                'gender': gender_simulated, # 使用模拟的性别字段
                'email': teacher.email or 'N/A', 
                'phone': teacher.phone or 'N/A', 
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except SuperTeachers.DoesNotExist:
            return Response(
                {'message': f'未找到工号为 {super_teacher_id} 的超级教师信息。'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f"Error fetching super teacher info: {e}")
            return Response(
                {'message': '查询超级教师信息失败，服务器内部错误。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
# main_app/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 确保导入了 SuperTeachers 模型
from .models import SuperTeachers 
# ... (其他导入保持不变)


# =======================================================
# 超级教师信息查询视图 SuperTeacherInfoAPIView
# GET /api/super/info/?teacherId=ST001
# =======================================================
class SuperTeacherInfoAPIView(APIView):
    """
    根据超级教师工号查询其详细信息。
    """
    authentication_classes = [] 
    permission_classes = []

    def get(self, request):
        # ⚠️ 注意：这里使用 teacherId 作为查询参数
        super_teacher_id = request.query_params.get('teacherId')

        if not super_teacher_id:
            return Response(
                {'message': '需要提供教师工号 (teacherId) 进行查询。'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 可选：进行格式校验，确保是 ST 开头
        if not super_teacher_id.upper().startswith('ST'):
            return Response(
                {'message': 'ID 格式错误，该接口仅用于超级教师 (STxxxx) 查询。'},
                status=status.HTTP_403_FORBIDDEN
            )


        try:
            # 1. 查询 SuperTeachers 表
            teacher = SuperTeachers.objects.get(super_teacher_id=super_teacher_id)
            
            # 2. 构造响应数据，字段名与 Vue 组件中的 teacherInfo 属性完全匹配
            response_data = {
                'name': teacher.super_teacher_name,
                'title': teacher.title or 'N/A', 
                'department': teacher.department or 'N/A', 
                'employeeId': teacher.super_teacher_id,
                # 对应 Vue 组件中的 researchArea
                'researchArea': teacher.research_area or '暂无', 
                'email': teacher.email or 'N/A', 
                'phone': teacher.phone or 'N/A', 
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except SuperTeachers.DoesNotExist:
            return Response(
                {'message': f'未找到工号为 {super_teacher_id} 的超级教师信息。'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            # 记录详细错误信息
            import logging
            logging.error(f"Error fetching super teacher info for {super_teacher_id}: {e}")
            return Response(
                {'message': '查询超级教师信息失败，服务器内部错误。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
from django.db import transaction
# 确保导入了 CourseGradeLock 模型
from .models import Teachers, Course, SCourse, CourseGradeLock 

class GradeLockAPIView(APIView):
    """
    教师用于锁定/提交某一门课程所有学生成绩的 API。
    功能：在 CourseGradeLock 表中设置 is_locked=True (只基于 courseId)。
    POST /api/teacher/lock-grades/
    """
    authentication_classes = [] 
    permission_classes = []
    
    def post(self, request):
        teacher_id = request.data.get('teacherId')
        course_id = request.data.get('courseId')
        # 🌟 移除对 term 的获取

        # 1. 验证输入
        if not all([teacher_id, course_id]):
            return Response(
                {'message': '缺少必要的参数 (teacherId, courseId)。'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. 验证教师身份
        try:
            teacher = Teachers.objects.get(teacher_id=teacher_id)
        except Teachers.DoesNotExist:
            return Response(
                {'message': '教师身份验证失败。'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # 3. 验证教师是否有权操作该课程
            course = Course.objects.get(course_id=course_id)
            if course.teacher_id != teacher_id: # 假设 Course.teacher_id 是关联字段
                 return Response(
                    {'message': '您无权提交该课程的成绩。'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # 4. 🌟 核心修正：锁定成绩，使用 update_or_create 简化逻辑
            lock_status, created = CourseGradeLock.objects.update_or_create(
                # 只使用 course 作为唯一标识
                course=course,
                defaults={'is_locked': True}
            )

            return Response(
                {'message': f'课程ID {course_id} 的成绩已成功提交并锁定。'},
                status=status.HTTP_200_OK
            )
        
        # ... (错误处理逻辑不变)
        except Course.DoesNotExist:
             return Response(
                {'message': f'课程ID {course_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f"FATAL ERROR GradeLockAPIView: {e}")
            return Response(
                {'message': '服务器内部错误，提交失败。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
            
            
        
# main_app/views.py

from django.db import transaction
# 确保导入了 CourseGradeLock 模型
from .models import Teachers, Course, SCourse, CourseGradeLock 

class GradeLockAPIView(APIView):
    """
    教师用于锁定/提交某一门课程所有学生成绩的 API。
    功能：在 CourseGradeLock 表中设置 is_locked=True (只基于 courseId)。
    POST /api/teacher/lock-grades/
    """
    authentication_classes = [] 
    permission_classes = []
    
    def post(self, request):
        teacher_id = request.data.get('teacherId')
        course_id = request.data.get('courseId')
        # 🌟 移除对 term 的获取

        # 1. 验证输入
        if not all([teacher_id, course_id]):
            return Response(
                {'message': '缺少必要的参数 (teacherId, courseId)。'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. 验证教师身份
        try:
            teacher = Teachers.objects.get(teacher_id=teacher_id)
        except Teachers.DoesNotExist:
            return Response(
                {'message': '教师身份验证失败。'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # 3. 验证教师是否有权操作该课程
            course = Course.objects.get(course_id=course_id)
            if course.teacher_id != teacher_id: # 假设 Course.teacher_id 是关联字段
                 return Response(
                    {'message': '您无权提交该课程的成绩。'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # 4. 🌟 核心修正：锁定成绩，使用 update_or_create 简化逻辑
            lock_status, created = CourseGradeLock.objects.update_or_create(
                # 只使用 course 作为唯一标识
                course=course,
                defaults={'is_locked': True}
            )

            return Response(
                {'message': f'课程ID {course_id} 的成绩已成功提交并锁定。'},
                status=status.HTTP_200_OK
            )
        
        # ... (错误处理逻辑不变)
        except Course.DoesNotExist:
             return Response(
                {'message': f'课程ID {course_id} 不存在。'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f"FATAL ERROR GradeLockAPIView: {e}")
            return Response(
                {'message': '服务器内部错误，提交失败。'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
            
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# 导入 Serializers
from rest_framework import serializers 
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q

# 假设导入您定义的所有模型
from .models import (
    Teachers, Course, SCourse, CourseGradeLock, 
    GradeOverridePermission, GradeOverrideLog
)


# =======================================================
# 序列化器 (Serializers) - 嵌入定义
# =======================================================

class TeacherSerializer(serializers.ModelSerializer):
    """用于返回教师列表的基本信息"""
    class Meta:
        model = Teachers
        fields = ('teacher_id', 'teacher_name', 'department', 'title') 

class GrantPermissionSerializer(serializers.Serializer):
    """超级教师授权操作的请求体验证"""
    superTeacherId = serializers.CharField(max_length=50, help_text="超级教师 ID")
    courseId = serializers.IntegerField(help_text="课程 ID")
    targetTeacherId = serializers.CharField(max_length=50, help_text="被授权的普通教师 ID")

class RevokePermissionSerializer(serializers.Serializer):
    """超级教师取消授权操作的请求体验证"""
    superTeacherId = serializers.CharField(max_length=50, help_text="超级教师 ID")
    courseId = serializers.IntegerField(help_text="课程 ID")
    
class ScoreOverrideSerializer(serializers.Serializer):
    """特殊成绩修改操作的请求体验证 (对应 updateStudentScore)"""
    studentId = serializers.CharField(max_length=50, help_text="学生 ID")
    courseId = serializers.IntegerField(help_text="课程 ID")
    newScore = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=100, help_text="新成绩")
    teacherId = serializers.CharField(max_length=50, help_text="操作教师 ID (Audit Log)")
    reason = serializers.CharField(min_length=50, max_length=500, help_text="修改原因 (Audit Log)")


# =======================================================
# 视图 (Views)
# =======================================================
from django.views.decorators.csrf import csrf_exempt # 🚨 新增：导入 csrf_exempt
from django.utils.decorators import method_decorator # 🚨 新增：导入 method_decorator

from .models import SuperTeachers 
from .permissions import IsSuperTeacherNoAuth
# main_app/views.py (AllTeachersListAPIView 部分)

# main_app/views.py

from rest_framework.permissions import AllowAny # 确保导入 AllowAny
from rest_framework.authentication import SessionAuthentication
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Teachers # 确保导入了 Teachers 模型
# 🚨 移除这一行假设的导入：
# from .app_name.serializers import TeacherSerializer 

# ----------------------------------------------------
# ... 您的 TeacherSerializer 和其他序列化器定义在这里 (不需要修改) ...
# ----------------------------------------------------
@method_decorator(csrf_exempt, name='dispatch')
class AllTeachersAPIView(APIView):
    # 1. 关键修正：设置认证类为空，彻底阻止 Session/Cookie 认证的尝试
    authentication_classes = [] 
    
    # 2. 使用基于 URL 参数的权限检查
    permission_classes = [IsSuperTeacherNoAuth]
    
    def get(self, request):
        # 如果请求到达这里，IsSuperTeacherNoAuth 已经确保 teacherId 是 SuperTeacher
        teacher_id = request.query_params.get('teacherId')
        
        # 假设 SuperTeachers 对象可以在这里被安全地重新查找或使用
        # user = find_super_teacher_by_id(teacher_id) # 如果需要完整对象
        
        # 正常业务逻辑...
        return Response({"message": f"Welcome SuperTeacher {teacher_id}", "data": []}, status=200)
    
from django.views.decorators.csrf import csrf_exempt 
from django.utils.decorators import method_decorator 
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.core.exceptions import ObjectDoesNotExist
from django.conf import settings
from django.contrib.sessions.models import Session
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication # 仅用于导入 SessionAuthentication，但在实际视图中被移除
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import SuperTeachers, Teachers, Students, Course, SCourse, CourseGradeLock, GradeOverridePermission, GradeOverrideLog # 确保所有模型导入

from .permissions import IsSuperTeacherNoAuth # 确保导入自定义权限类


# ----------------------------------------------------
# 辅助函数：加载用户（保持不变，供其他系统使用，但当前 API 视图不依赖它）
# ----------------------------------------------------
def load_user_from_session(session_key):
    # ... (此函数保持不变) ...
    try:
        session = Session.objects.get(session_key=session_key)
        session_data = session.get_decoded()
        user_pk_in_session = session_data.get(settings.AUTH_USER_SESSION_KEY) 
        
        if user_pk_in_session:
            try:
                return SuperTeachers.objects.get(pk=user_pk_in_session)
            except SuperTeachers.DoesNotExist:
                pass
            try:
                return Teachers.objects.get(pk=user_pk_in_session)
            except Teachers.DoesNotExist:
                pass
            try:
                return Students.objects.get(pk=user_pk_in_session)
            except Students.DoesNotExist:
                pass
                
    except Session.DoesNotExist:
        return None
    
    return None


# =======================================================
# 1. 获取所有教师列表 (AllTeachersAPIView)
# =======================================================
@method_decorator(csrf_exempt, name='dispatch')
class AllTeachersAPIView(APIView):
    # ... (权限和认证配置不变) ...
    authentication_classes = [] 
    permission_classes = [IsSuperTeacherNoAuth]
    
    def get(self, request):
        teacher_id = request.query_params.get('teacherId')
        
        all_teachers = Teachers.objects.all()
        
        # 临时返回结构 (请替换为实际序列化逻辑)
        data = [{
            'teacher_id': t.teacher_id, 
            'teacher_name': t.teacher_name, # ✅ 修正：使用 model 字段名 teacher_name
            'department': t.department      # ✅ 修正：使用 model 字段名 department (不是 department_id)
        } for t in all_teachers]

        return Response({"message": f"Successfully retrieved all teachers for SuperTeacher {teacher_id}", "data": data}, status=status.HTTP_200_OK)
# =======================================================
# 2. 获取指定课程的当前授权信息 (CourseOverrideStatusAPIView)
# 对应 API: /api/super-teacher/course-override-status/
# =======================================================
class CourseOverrideStatusAPIView(APIView):
    # ✅ 修正：设置认证类为空，彻底阻止 Session/Cookie 认证的尝试 (解决 403 瓶颈)
    authentication_classes = []
    permission_classes = [IsSuperTeacherNoAuth]
    
    def get(self, request):
        # 🚨 如果请求到达这里，IsSuperTeacherNoAuth 已经保证了是 SuperTeacher 且携带了 teacherId
        
        course_id = request.query_params.get('courseId')
        if not course_id:
             return Response({"message": "缺少 courseId 参数。"}, status=status.HTTP_400_BAD_REQUEST)

        # 视图的正常逻辑
        is_locked = False
        override_teacher_id = None
        override_teacher_name = None
        
        try:
            # 查找课程锁定状态
            lock = CourseGradeLock.objects.get(course__course_id=course_id) 
            is_locked = lock.is_locked
        except CourseGradeLock.DoesNotExist:
            is_locked = False # 默认未锁定
            
        try:
            # 查找授权信息
            permission = GradeOverridePermission.objects.get(
                course__course_id=course_id, 
                is_granted=True
            )
            # 使用 target_teacher 的外键字段来获取 ID 和 Name
            override_teacher_id = permission.target_teacher.teacher_id
            override_teacher_name = permission.target_teacher.teacher_name
        except GradeOverridePermission.DoesNotExist:
            pass # 默认未授权

        return Response({
            "isLocked": is_locked,
            "overrideTeacherId": override_teacher_id,
            "overrideTeacherName": override_teacher_name
        })
        

# =======================================================
# 3. 独立检查普通教师是否拥有特定课程的特殊修改权限 (CheckOverridePermissionAPIView)
# 对应 API: /api/super-teacher/check-permission/
# =======================================================
# 此接口面向普通教师的检查，理论上不需要 IsSuperTeacherNoAuth 保护，但如果它被用于权限检查
# 则应确保其没有被 IsAuthenticated 意外阻止。
class CheckOverridePermissionAPIView(APIView):
    # 假设此接口不需要 Session 认证，也无需 IsSuperTeacher 权限，仅进行业务逻辑查询
    authentication_classes = []
    permission_classes = [] # 允许任何请求查询权限状态
    
    def get(self, request):
        teacher_id = request.query_params.get('teacherId')
        course_id = request.query_params.get('courseId')
        
        if not teacher_id or not course_id:
            return Response({"message": "缺少 teacherId 或 courseId 参数"}, status=status.HTTP_400_BAD_REQUEST)

        # 检查 GradeOverridePermission 表中是否有有效记录
        has_permission = GradeOverridePermission.objects.filter(
            target_teacher__teacher_id=teacher_id,
            course__course_id=course_id,
            is_granted=True
        ).exists()

        return Response({"has_permission": has_permission})


# =======================================================
# 4. 授权普通教师修改锁定成绩 (grant_override_permission_api_view)
# 对应 API: /api/super-teacher/grant-override/
# =======================================================

@api_view(['POST'])
# ❌ 修正：移除 SessionAuthentication，只保留自定义权限
@authentication_classes([]) 
@permission_classes([IsSuperTeacherNoAuth])
def grant_override_permission_api_view(request):
    """超级教师授权普通教师修改锁定成绩"""
    
    super_teacher_id = request.data.get('superTeacherId')
    course_id = request.data.get('courseId')
    target_teacher_id = request.data.get('targetTeacherId')
    
    # ... (参数验证逻辑不变) ...
    if not all([super_teacher_id, course_id, target_teacher_id]):
          return Response({"message": "缺少必要的参数 (superTeacherId, courseId, targetTeacherId)"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        course = Course.objects.get(course_id=course_id)
        target_teacher = Teachers.objects.get(teacher_id=target_teacher_id)
        # 超级教师应从 SuperTeachers 模型中获取
        super_teacher = SuperTeachers.objects.get(super_teacher_id=super_teacher_id)
    except ObjectDoesNotExist as e:
        return Response({"message": f"参数错误: 找不到对应的实体 ({e.__class__.__name__})"}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        # 确保其他授权被取消 (一次只能授权给一个教师)
        GradeOverridePermission.objects.filter(course=course).update(is_granted=False)
        
        # 创建或更新授权记录
        permission, created = GradeOverridePermission.objects.update_or_create(
            course=course,
            target_teacher=target_teacher,
            defaults={
                'is_granted': True,
                'granted_by': super_teacher, # 传入 SuperTeachers 实例
            }
        )
        
    return Response({"message": f"成功授权教师 {target_teacher.teacher_name} ({target_teacher.teacher_id}) 修改课程 {course.course_name} 的成绩。"})


# =======================================================
# 5. 超级教师取消授权 (revoke_override_permission_api_view)
# 对应 API: /api/super-teacher/revoke-override/
# =======================================================

@api_view(['POST'])
# ❌ 修正：移除 SessionAuthentication，只保留自定义权限
@authentication_classes([]) 
@permission_classes([IsSuperTeacherNoAuth])
def revoke_override_permission_api_view(request):
    """超级教师取消授权"""
    
    # ... (参数验证逻辑不变) ...
    course_id = request.data.get('courseId')
    
    if not course_id:
          return Response({"message": "缺少必要的参数 (courseId)"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        course = Course.objects.get(course_id=course_id)
    except Course.DoesNotExist:
        return Response({"message": "课程不存在。"}, status=status.HTTP_404_NOT_FOUND)

    # 找到当前有效的授权记录并取消
    updated_count = GradeOverridePermission.objects.filter(
        course=course,
        is_granted=True
    ).update(is_granted=False)
    
    if updated_count == 0:
        return Response({"message": "该课程目前没有活跃的特殊修改授权。"}, status=status.HTTP_200_OK)

    return Response({"message": "特殊修改权限已成功取消。"})


# =======================================================
# 6. 普通教师特殊修改成绩 (teacher_score_override_api_view)
# 对应 API: /api/teacher/score/override/update/
# =======================================================

from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import ObjectDoesNotExist
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status

# 假设模型已导入: SCourse, GradeOverridePermission, GradeOverrideLog, CourseGradeLock

from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import ObjectDoesNotExist
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status

# 假设模型已正确导入: SCourse, Course, Students, GradeOverridePermission, GradeOverrideLog, CourseGradeLock

from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import ObjectDoesNotExist
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
# 假设模型已正确导入

@api_view(['POST'])
@authentication_classes([]) 
@permission_classes([IsTeacherNoAuth])
def teacher_score_override_api_view(request):
    """普通教师特殊修改成绩"""
    
    # 1. 提取和手动验证数据 (保持不变)
    student_id = request.data.get('studentId')
    course_id = request.data.get('courseId')
    new_score_str = request.data.get('newScore')
    teacher_id = request.data.get('teacherId')
    reason = request.data.get('reason')
    
    if not all([student_id, course_id, new_score_str, teacher_id, reason]):
        return Response({"message": "缺少必要的参数。"}, status=status.HTTP_400_BAD_REQUEST)
        
    try:
        new_score = float(new_score_str)
        if not (0 <= new_score <= 100):
            return Response({"message": "成绩必须在 0 到 100 之间。"}, status=status.HTTP_400_BAD_REQUEST)
        if len(reason) < 50:
            return Response({"message": "修改原因必须至少包含 50 个字符。"}, status=status.HTTP_400_BAD_REQUEST)
    except ValueError:
        return Response({"message": "newScore 必须是数字。"}, status=status.HTTP_400_BAD_REQUEST)
        
    # 2. 检查权限 (保持不变)
    has_permission = GradeOverridePermission.objects.filter(
        target_teacher__teacher_id=teacher_id,
        course__course_id=course_id, 
        is_granted=True
    ).exists()
    
    if not has_permission:
        return Response({"message": "您没有权限进行此特殊成绩修改操作。"}, status=status.HTTP_403_FORBIDDEN)
        
    # 3. 核心操作：事务处理
    try:
        # 预先查找外键实例 (保持不变)
        course_instance = get_object_or_404(Course, course_id=course_id)
        student_instance = get_object_or_404(Students, student_id=student_id)
        
        with transaction.atomic():
            
            # 🚨 修正 A: 使用 get() 代替 first()
            # 1. 获取旧分数，并使用 select_for_update() 和 get() 来锁定记录
            score_record = SCourse.objects.select_for_update().get(
                course=course_instance, 
                student=student_instance 
            )
            
            old_score = score_record.score # 直接从实例获取旧分数
            
            # 2. 强制执行 UPDATE (使用 filter().update() 仍然是最安全的更新方式)
            updated_count = SCourse.objects.filter(
                course=course_instance, 
                student=student_instance
            ).update(score=new_score)
            
            if updated_count == 0:
                 # get() 已经保证了记录存在，这里只是为了代码严谨性
                 raise ObjectDoesNotExist("更新操作失败，记录可能已被删除。")

            # B. 记录日志 (保持不变)
            # 注意：old_score/new_score 现在是 Decimal/float，确保与模型兼容
            GradeOverrideLog.objects.create(
                course=course_instance,
                student=student_instance,
                old_score=old_score, 
                new_score=new_score,
                reason=reason,
                operator_id=teacher_id
            )
            
            # C. 自动取消权限 (保持不变)
            GradeOverridePermission.objects.filter(
                target_teacher__teacher_id=teacher_id,
                course=course_instance,
                is_granted=True
            ).update(is_granted=False)
            
            # D. 重新锁定成绩 (保持不变)
            CourseGradeLock.objects.update_or_create(
                 course=course_instance,
                 defaults={'is_locked': True}
            )
            
    except ObjectDoesNotExist:
        # 捕获 get_object_or_404 和 SCourse.objects.get() 抛出的异常
        return Response({"message": "未找到对应的学生选课记录、课程或学生信息。"}, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        # 捕获其他数据库错误
        print(f"数据库事务错误：{e}")
        return Response({"message": f"成绩修改失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({"message": "特殊修改成功，成绩已更新，权限已自动收回，课程成绩已重新锁定。"})