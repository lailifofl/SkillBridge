# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Users(models.Model):
    user_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=150)
    email = models.CharField(unique=True, max_length=150)
    password_hash = models.TextField()
    role = models.CharField(max_length=20)
    phone_number = models.CharField(max_length=25, blank=True, null=True)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'users'


class JobSeekers(models.Model):
    job_seeker_id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(Users, models.DB_CASCADE)
    city = models.ForeignKey(
        'Cities',
        models.DB_SET_NULL,
        blank=True,
        null=True
    )
    date_of_birth = models.DateField(blank=True, null=True)
    education_level = models.CharField(max_length=50, blank=True, null=True)
    biography = models.TextField(blank=True, null=True)
    cv_url = models.TextField(blank=True, null=True)

    phone_number = models.CharField(max_length=20, blank=True, null=True)
    university = models.CharField(max_length=150, blank=True, null=True)
    major = models.CharField(max_length=120, blank=True, null=True)
    graduation_year = models.IntegerField(blank=True, null=True)

    portfolio_url = models.TextField(blank=True, null=True)
    linkedin_url = models.TextField(blank=True, null=True)
    github_url = models.TextField(blank=True, null=True)
    profile_photo_url = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'job_seekers'


class Companies(models.Model):
    company_id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(Users, models.DB_CASCADE)
    company_name = models.CharField(max_length=180)
    industry = models.CharField(max_length=100, blank=True, null=True)
    city = models.ForeignKey('Cities', models.DB_SET_NULL, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    website_url = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'companies'


class Skills(models.Model):
    skill_id = models.BigAutoField(primary_key=True)
    skill_name = models.CharField(unique=True, max_length=120)
    skill_category = models.CharField(max_length=80)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'skills'


class JobSeekerSkills(models.Model):
    pk = models.CompositePrimaryKey('job_seeker_id', 'skill_id')
    job_seeker = models.ForeignKey(JobSeekers, models.DB_CASCADE)
    skill = models.ForeignKey(Skills, models.DO_NOTHING)
    proficiency = models.CharField(max_length=20)
    years_experience = models.DecimalField(max_digits=4, decimal_places=1)

    class Meta:
        managed = False
        db_table = 'job_seeker_skills'


class JobVacancies(models.Model):
    vacancy_id = models.BigAutoField(primary_key=True)
    company = models.ForeignKey(Companies, models.DB_CASCADE)
    city = models.ForeignKey('Cities', models.DB_SET_NULL, blank=True, null=True)
    job_title = models.CharField(max_length=180)
    employment_type = models.CharField(max_length=30)
    work_arrangement = models.CharField(max_length=20)
    description = models.TextField()
    salary_min = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    salary_max = models.DecimalField(max_digits=14, decimal_places=2, blank=True, null=True)
    published_at = models.DateTimeField()
    deadline = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'job_vacancies'


class JobRequirements(models.Model):
    pk = models.CompositePrimaryKey('vacancy_id', 'skill_id')
    vacancy = models.ForeignKey(JobVacancies, models.DB_CASCADE)
    skill = models.ForeignKey(Skills, models.DO_NOTHING)
    required_level = models.CharField(max_length=20)
    is_mandatory = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'job_requirements'


class Applications(models.Model):
    application_id = models.BigAutoField(primary_key=True)
    job_seeker = models.ForeignKey(JobSeekers, models.DB_CASCADE)
    vacancy = models.ForeignKey(JobVacancies, models.DB_CASCADE)
    cover_letter = models.TextField(blank=True, null=True)
    application_date = models.DateTimeField()
    status = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'applications'
        unique_together = (('job_seeker', 'vacancy'),)


class TrainingProviders(models.Model):
    provider_id = models.BigAutoField(primary_key=True)
    provider_name = models.CharField(max_length=180)
    provider_type = models.CharField(max_length=40)
    city = models.ForeignKey('Cities', models.DB_SET_NULL, blank=True, null=True)
    website_url = models.TextField(blank=True, null=True)
    contact_email = models.CharField(max_length=150, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'training_providers'


class TrainingPrograms(models.Model):
    training_id = models.BigAutoField(primary_key=True)
    provider = models.ForeignKey(TrainingProviders, models.DO_NOTHING)
    training_title = models.CharField(max_length=180)
    description = models.TextField(blank=True, null=True)
    delivery_mode = models.CharField(max_length=20)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    quota = models.IntegerField(blank=True, null=True)
    fee = models.DecimalField(max_digits=12, decimal_places=2)
    registration_url = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'training_programs'


class TrainingSkills(models.Model):
    pk = models.CompositePrimaryKey('training_id', 'skill_id')
    training = models.ForeignKey(TrainingPrograms, models.DB_CASCADE)
    skill = models.ForeignKey(Skills, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'training_skills'


class Enrollments(models.Model):
    enrollment_id = models.BigAutoField(primary_key=True)
    job_seeker = models.ForeignKey(JobSeekers, models.DB_CASCADE)
    training = models.ForeignKey(TrainingPrograms, models.DB_CASCADE)
    enrollment_date = models.DateTimeField()
    status = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'enrollments'
        unique_together = (('job_seeker', 'training'),)


class Certificates(models.Model):
    certificate_id = models.BigAutoField(primary_key=True)
    enrollment = models.OneToOneField(Enrollments, models.DB_CASCADE)
    certificate_code = models.CharField(unique=True, max_length=100)
    issued_date = models.DateField()
    certificate_url = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'certificates'


class Provinces(models.Model):
    province_id = models.BigAutoField(primary_key=True)
    province_name = models.CharField(unique=True, max_length=100)

    class Meta:
        managed = False
        db_table = 'provinces'


class Cities(models.Model):
    city_id = models.BigAutoField(primary_key=True)
    province = models.ForeignKey(Provinces, models.DO_NOTHING)
    city_name = models.CharField(max_length=120)

    class Meta:
        managed = False
        db_table = 'cities'
        unique_together = (('province', 'city_name'),)


class UnemploymentStatistics(models.Model):
    statistic_id = models.BigAutoField(primary_key=True)
    province = models.ForeignKey(Provinces, models.DO_NOTHING)
    year = models.SmallIntegerField()
    period = models.CharField(max_length=20)
    labor_force = models.BigIntegerField(blank=True, null=True)
    unemployed = models.BigIntegerField()
    unemployment_rate = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    source_name = models.CharField(max_length=180, blank=True, null=True)
    source_url = models.TextField(blank=True, null=True)
    recorded_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'unemployment_statistics'
        unique_together = (('province', 'year', 'period'),)

class WorkExperiences(models.Model):
    experience_id = models.BigAutoField(primary_key=True)

    job_seeker = models.ForeignKey(
        JobSeekers,
        models.DO_NOTHING,
        db_column='job_seeker_id'
    )

    job_title = models.CharField(max_length=120)
    company_name = models.CharField(max_length=150)

    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)

    is_current = models.BooleanField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'work_experiences'

class Notifications(models.Model):
    notification_id = models.BigAutoField(primary_key=True)
    application = models.ForeignKey(
        Applications,
        models.DB_CASCADE,         db_column='application_id'
    )
    old_status = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    new_status = models.CharField(max_length=20)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'notifications'
        ordering = ['-created_at']