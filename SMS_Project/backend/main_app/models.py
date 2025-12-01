from django.db import models

# -------------------------------------------------------

# =======================================================
# 课程信息表 Course (修正 Teacher 外键引用)
# =======================================================
class Course(models.Model):
    course_id = models.IntegerField(primary_key=True, db_column='COURSE_ID')
    course_name = models.CharField(max_length=100, db_column='COURSE_NAME')
    course_credit = models.DecimalField(max_digits=2, decimal_places=1, db_column='COURSE_CREDIT')
    teacher_name = models.CharField(max_length=50, db_column='TEACHER_NAME')
    place = models.CharField(max_length=50, blank=True, null=True, db_column='PLACE')
    time = models.CharField(max_length=100, blank=True, null=True, db_column='TIME')
    # 【已修正】添加 to_field='teacher_id' 解决 ORA-02267
    teacher = models.ForeignKey(
        'Teachers', 
        models.DO_NOTHING, 
        blank=True, 
        null=True, 
        db_column='TEACHER_ID',
        to_field='teacher_id' 
    ) 

    class Meta:
        managed = False
        db_table = 'COURSE'

# -------------------------------------------------------

# =======================================================
# 学生选课及成绩表 SCourse (修正 Student 外键引用)
# =======================================================
class SCourse(models.Model):
    # 【已修正】添加 to_field='student_id' 解决 ORA-02267
    student = models.ForeignKey(
        'Students', 
        models.DO_NOTHING, 
        db_column='STUDENT_ID',
        primary_key=True, 
        related_name='s_courses_student',
        to_field='student_id'
    )
    course = models.ForeignKey(
        'Course', 
        models.DO_NOTHING, 
        db_column='COURSE_ID',
        related_name='course_enrollments' 
    )
    
    course_name = models.CharField(max_length=100, blank=True, null=True, db_column='COURSE_NAME')
    score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, db_column='SCORE')
    course_credict = models.DecimalField(max_digits=2, decimal_places=1, blank=True, null=True, db_column='COURSE_CREDICT')
    student_name = models.CharField(max_length=50, db_column='STUDENT_NAME')
    
    class Meta:
        db_table = 'S_COURSE' 
        managed = False 
        unique_together = (('student', 'course'),)

# -------------------------------------------------------

# =======================================================
# 学生表 Students
# =======================================================
class Students(models.Model):
    student_id = models.CharField(primary_key=True, max_length=20, db_column='STUDENT_ID')
    password = models.CharField(max_length=64, db_column='PASSWORD')
    student_name = models.CharField(max_length=50, db_column='STUDENT_NAME')
    gender = models.CharField(max_length=10, blank=True, null=True, db_column='GENDER')
    status = models.BooleanField(db_column='STATUS')
    college = models.CharField(max_length=50, blank=True, null=True, db_column='COLLEGE')
    major = models.CharField(max_length=50, blank=True, null=True, db_column='MAJOR')
    enrollmentyear = models.IntegerField(blank=True, null=True, db_column='ENROLLMENTYEAR')
    email = models.CharField(max_length=100, blank=True, null=True, db_column='EMAIL')
    phone = models.CharField(max_length=20, blank=True, null=True, db_column='PHONE')

    class Meta:
        managed = False
        db_table = 'STUDENTS'

# -------------------------------------------------------

# =======================================================
# 超级教师表 SuperTeachers
# =======================================================
class SuperTeachers(models.Model):
    super_teacher_id = models.CharField(primary_key=True, max_length=20, db_column='SUPER_TEACHER_ID')
    password = models.CharField(max_length=64, db_column='PASSWORD')
    super_teacher_name = models.CharField(max_length=50, db_column='SUPER_TEACHER_NAME')
    status = models.BooleanField(db_column='STATUS')
    title = models.CharField(max_length=50, blank=True, null=True, db_column='TITLE')
    department = models.CharField(max_length=100, blank=True, null=True, db_column='DEPARTMENT')
    research_area = models.CharField(max_length=200, blank=True, null=True, db_column='RESEARCH_AREA')
    email = models.CharField(max_length=100, blank=True, null=True, db_column='EMAIL')
    phone = models.CharField(max_length=20, blank=True, null=True, db_column='PHONE')
    # 🚨 新增：Session 认证所必需的辅助属性
    
    class Meta:
        managed = False
        db_table = 'SUPER_TEACHERS'
    # =======================================================
    # 🚨 关键修正：添加所有必需的 Django User 属性 
    # =======================================================

    @property
    def is_authenticated(self):
        # 必须返回 True，表示已登录
        return True

    @property
    def is_active(self):
        # 必须返回 True，表示用户未被禁用
        return self.status # 假设您的 status 字段就是激活状态

    @property
    def is_anonymous(self):
        # 必须返回 False，表示不是匿名用户
        return False

    @property
    def is_staff(self):
        # 授予超级教师 staff 权限，使其可能通过 IsAdminUser 检查
        return True 
    
    # 这是一个兼容属性，用于某些组件获取用户名
    def get_username(self):
        return self.super_teacher_id

# -------------------------------------------------------

# =======================================================
# 普通教师表 Teachers
# =======================================================
class Teachers(models.Model):
    teacher_id = models.CharField(primary_key=True, max_length=20, db_column='TEACHER_ID')
    password = models.CharField(max_length=64, db_column='PASSWORD')
    teacher_name = models.CharField(max_length=50, db_column='TEACHER_NAME')
    status = models.BooleanField(db_column='STATUS')
    title = models.CharField(max_length=50, blank=True, null=True, db_column='TITLE')
    department = models.CharField(max_length=100, blank=True, null=True, db_column='DEPARTMENT')
    research_area = models.CharField(max_length=200, blank=True, null=True, db_column='RESEARCH_AREA')
    email = models.CharField(max_length=100, blank=True, null=True, db_column='EMAIL')
    phone = models.CharField(max_length=20, blank=True, null=True, db_column='PHONE')

    class Meta:
        managed = False
        db_table = 'TEACHERS'
    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return self.status # 假设您的 status 字段就是激活状态

    @property
    def is_anonymous(self):
        return False

    @property
    def is_staff(self):
        # 即使不是超级管理员，也设置为 False (或根据需求设置)
        return False 
    
    def get_username(self):
        return self.teacher_id

# -------------------------------------------------------

# =======================================================
# 课程成绩锁定表 CourseGradeLock (修正 db_table 大小写)
# =======================================================
class CourseGradeLock(models.Model):
    course = models.OneToOneField(
        'Course', 
        on_delete=models.CASCADE, 
        db_column='COURSE_ID',
        primary_key=True 
    ) 
    is_locked = models.BooleanField(default=False, db_column='IS_LOCKED')
    
    class Meta:
        managed = True
        # 【已修正】新表 db_table 统一使用大写，避免 Oracle 的 ORA-00942
        db_table = 'COURSE_GRADE_LOCK' 

    def __str__(self):
        try:
            course_name = self.course.course_name
        except:
            course_name = "未知课程"
            
        return f"{course_name} - Locked: {self.is_locked}"

# -------------------------------------------------------
    
# =======================================================
# 成绩特殊修改权限表 GradeOverridePermission (修正 db_table 大小写和外键)
# =======================================================
class GradeOverridePermission(models.Model):
    course = models.ForeignKey(
        'Course', 
        on_delete=models.CASCADE, 
        db_column='COURSE_ID',
        related_name='override_permissions',
    )
    
    # 【已修正】to_field='teacher_id'
    target_teacher = models.ForeignKey(
        'Teachers', 
        on_delete=models.CASCADE, 
        db_column='TARGET_TEACHER_ID', 
        related_name='granted_permissions',
        to_field='teacher_id' 
    )
    
    is_granted = models.BooleanField(default=False, db_column='IS_GRANTED', verbose_name='是否被授权')
    
    # 【已修正】to_field='super_teacher_id'
    granted_by = models.ForeignKey(
        'SuperTeachers', 
        on_delete=models.SET_NULL, 
        db_column='GRANTED_BY_ID', 
        null=True, blank=True,
        related_name='granted_logs',
        verbose_name='授权操作者',
        to_field='super_teacher_id' 
    )
    
    granted_at = models.DateTimeField(auto_now_add=True, db_column='GRANTED_AT', verbose_name='授权时间')

    class Meta:
        managed = True
        # 【已修正】新表 db_table 统一使用大写，避免 Oracle 的 ORA-00942
        db_table = 'GRADE_OVERRIDE_PERMISSION'
        unique_together = (('course', 'target_teacher'),)

# -------------------------------------------------------
        
# =======================================================
# 成绩特殊修改日志表 GradeOverrideLog (修正 db_table 大小写和外键)
# =======================================================
class GradeOverrideLog(models.Model):
    log_id = models.AutoField(primary_key=True, db_column='LOG_ID') 
    
    course = models.ForeignKey(
        'Course', 
        on_delete=models.PROTECT, 
        db_column='COURSE_ID', 
        related_name='override_logs_course'
    )
    
    # 【已修正】to_field='student_id'
    student = models.ForeignKey(
        'Students', 
        on_delete=models.PROTECT, 
        db_column='STUDENT_ID', 
        related_name='override_logs_student',
        to_field='student_id' 
    )

    # 成绩变化及审计信息
    old_score = models.DecimalField(max_digits=5, decimal_places=2, db_column='OLD_SCORE')
    new_score = models.DecimalField(max_digits=5, decimal_places=2, db_column='NEW_SCORE')
    reason = models.TextField(db_column='REASON', verbose_name='修改原因')
    operator_id = models.CharField(max_length=20, db_column='OPERATOR_ID', verbose_name='操作教师工号')
    operated_at = models.DateTimeField(auto_now_add=True, db_column='OPERATED_AT', verbose_name='操作时间')

    class Meta:
        managed = True
        # 【已修正】新表 db_table 统一使用大写，避免 Oracle 的 ORA-00942
        db_table = 'GRADE_OVERRIDE_LOG'
        ordering = ['-operated_at']