
from pathlib import Path

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.db import transaction, IntegrityError, connection
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.core.files.storage import FileSystemStorage, default_storage

from .models import (
    Users,
    JobSeekers,
    Companies,
    Skills,
    JobSeekerSkills,
    WorkExperiences,
    JobVacancies,
    JobRequirements,
    Applications,
    Notifications,
    TrainingPrograms
)


# =========================
# REGISTER
# =========================

def register_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        role = request.POST.get('role', '')

        if not full_name or not email or not password or not role:
            messages.error(request, 'Please complete all fields.')
            return redirect('register')

        if len(password) < 8:
            messages.error(request, 'Password must contain at least 8 characters.')
            return redirect('register')

        if role not in ['job_seeker', 'company']:
            messages.error(request, 'Invalid account role.')
            return redirect('register')

        try:
            with transaction.atomic():
                if Users.objects.filter(email=email).exists():
                    messages.error(request, 'Email is already registered.')
                    return redirect('register')

                user = Users.objects.create(
                    full_name=full_name,
                    email=email,
                    password_hash=make_password(password),
                    role=role,
                    is_active=True,
                    created_at=timezone.now(),
                    updated_at=timezone.now()
                )

                if role == 'job_seeker':
                    JobSeekers.objects.create(
                        user=user,
                        created_at=timezone.now()
                    )

                elif role == 'company':
                    Companies.objects.create(
                        user=user,
                        company_name=full_name,
                        is_verified=False,
                        created_at=timezone.now()
                    )

            messages.success(request, 'Registration successful. Please login.')
            return redirect('login')

        except IntegrityError:
            messages.error(request, 'Registration failed. Please try again.')
            return redirect('register')

    return render(request, 'core/register.html')


# =========================
# LOGIN
# =========================

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        try:
            user = Users.objects.get(
                email=email,
                                is_active=True
            )

            if check_password(password, user.password_hash):
                request.session['user_id'] = user.user_id
                request.session['user_name'] = user.full_name
                request.session['user_role'] = user.role

                return redirect('dashboard')

            messages.error(request, 'Incorrect email or password.')

        except Users.DoesNotExist:
            messages.error(request, 'Incorrect email or password.')

    return render(request, 'core/login.html')


# =========================
# DASHBOARD
# =========================

def dashboard_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_role = request.session.get('user_role')

    context = {
        'user_name': request.session.get('user_name'),
        'user_role': user_role,
    }

    if user_role == 'company':
        return render(request, 'core/company_dashboard.html', context)

    return render(request, 'core/dashboard.html', context)


# =========================
# LOGOUT
# =========================

def logout_view(request):
    request.session.flush()
    messages.success(request, 'You have logged out successfully.')
    return redirect('login')


# =========================
# MY PROFILE
# =========================

def profile_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    profile = get_object_or_404(
        JobSeekers,
        user=user
    )

    
    # =========================
    # UPLOAD PROFILE PHOTO
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'upload_photo':
        photo = request.FILES.get('profile_photo')

        if photo:
            if photo.size > 2 * 1024 * 1024:
                messages.error(request, 'Photo size must not exceed 2 MB.')
                return redirect('profile')

            if photo.content_type not in ['image/jpeg', 'image/png']:
                messages.error(request, 'Only JPG and PNG photos are allowed.')
                return redirect('profile')

            fs = FileSystemStorage(
                location='media/profile_photos',
                base_url='/media/profile_photos/'
            )

            if profile.profile_photo_url:
                old_path = profile.profile_photo_url.replace('/media/', '', 1)

                if default_storage.exists(old_path):
                    default_storage.delete(old_path)

            filename = fs.save(photo.name, photo)
            profile.profile_photo_url = fs.url(filename)
            profile.save()

            messages.success(request, 'Profile photo replaced successfully!')

        return redirect('profile')

    # =========================
    # UPLOAD CV
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'upload_cv':
        cv = request.FILES.get('cv_file')

        if cv:
            if cv.size > 5 * 1024 * 1024:
                messages.error(request, 'CV size must not exceed 5 MB.')
                return redirect('profile')

            if Path(cv.name).suffix.lower() != '.pdf' or cv.content_type != 'application/pdf':
                messages.error(request, 'Only PDF files are allowed.')
                return redirect('profile')

            fs = FileSystemStorage(
                location='media/cvs',
                base_url='/media/cvs/'
            )

            if profile.cv_url:
                old_path = profile.cv_url.replace('/media/', '', 1)

                if default_storage.exists(old_path):
                    default_storage.delete(old_path)

            filename = fs.save(cv.name, cv)
            profile.cv_url = fs.url(filename)
            profile.save()

            messages.success(request, 'CV replaced successfully!')

        return redirect('profile')


    # =========================
    # DELETE PROFILE PHOTO
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'delete_photo':
        if profile.profile_photo_url:
            old_path = profile.profile_photo_url.replace('/media/', '', 1)

            if default_storage.exists(old_path):
                default_storage.delete(old_path)

            profile.profile_photo_url = None
            profile.save()

            messages.success(request, 'Profile photo deleted successfully!')

        return redirect('profile')

    # =========================
    # DELETE CV
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'delete_cv':
        if profile.cv_url:
            old_path = profile.cv_url.replace('/media/', '', 1)

            if default_storage.exists(old_path):
                default_storage.delete(old_path)

            profile.cv_url = None
            profile.save()

            messages.success(request, 'CV deleted successfully!')

        return redirect('profile')

   
    # =========================
    # ADD SKILL
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'add_skill':
        skill_id = request.POST.get('skill_id')
        proficiency = request.POST.get('proficiency')
        years_experience = request.POST.get('years_experience')

        if proficiency not in ['beginner', 'intermediate', 'advanced', 'expert']:
            messages.error(request, 'Invalid proficiency level.')
            return redirect('profile')

        try:
            years = float(years_experience)

            if years < 0 or years > 999.9:
                raise ValueError

            skill = get_object_or_404(
                Skills,
                skill_id=skill_id
            )

            existing = JobSeekerSkills.objects.filter(
                job_seeker=profile,
                skill=skill
            ).first()

            if existing:
                existing.proficiency = proficiency
                existing.years_experience = years
                existing.save()

                messages.success(request, 'Skill updated successfully!')

            else:
                JobSeekerSkills.objects.create(
                    job_seeker=profile,
                    skill=skill,
                    proficiency=proficiency,
                    years_experience=years
                )

                messages.success(request, 'Skill added successfully!')

        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid experience value.')

        return redirect('profile')

    # =========================
    # DELETE SKILL
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'delete_skill':
        skill_id = request.POST.get('skill_id')

        JobSeekerSkills.objects.filter(
            job_seeker=profile,
            skill_id=skill_id
        ).delete()

        messages.success(request, 'Skill removed successfully!')
        return redirect('profile')


    # =========================
    # ADD WORK EXPERIENCE
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'add_experience':
        job_title = request.POST.get('job_title', '').strip()
        company_name = request.POST.get('company_name', '').strip()
        start_date = parse_date(request.POST.get('start_date', ''))
        end_date = parse_date(request.POST.get('end_date', ''))
        is_current = request.POST.get('is_current') == 'on'
        description = request.POST.get('description', '').strip()

        if not job_title or not company_name or not start_date:
            messages.error(request, 'Please complete the required fields.')
            return redirect('profile')

        if end_date and end_date < start_date:
            messages.error(request, 'End date cannot be earlier than start date.')
            return redirect('profile')

        if is_current:
            end_date = None

        WorkExperiences.objects.create(
            job_seeker=profile,
            job_title=job_title,
            company_name=company_name,
            start_date=start_date,
            end_date=end_date,
            is_current=is_current,
            description=description
        )

        messages.success(request, 'Work experience added successfully!')
        return redirect('profile')

    # =========================
    # DELETE WORK EXPERIENCE
    # =========================

    if request.method == 'POST' and request.POST.get('action') == 'delete_experience':
        experience_id = request.POST.get('experience_id')

        WorkExperiences.objects.filter(
            experience_id=experience_id,
            job_seeker=profile
        ).delete()

        messages.success(request, 'Work experience removed successfully!')
        return redirect('profile')

    # =========================
    # UPDATE PROFILE
    # =========================

    if request.method == 'POST':
        profile.phone_number = request.POST.get('phone_number', '').strip()
        profile.date_of_birth = request.POST.get('date_of_birth') or None
        profile.city_id = request.POST.get('city') or None

        profile.education_level = request.POST.get('education_level') or None
        profile.university = request.POST.get('university', '').strip()
        profile.major = request.POST.get('major', '').strip()
        profile.graduation_year = request.POST.get('graduation_year') or None

        profile.biography = request.POST.get('biography', '').strip()
        profile.portfolio_url = request.POST.get('portfolio_url', '').strip()
        profile.linkedin_url = request.POST.get('linkedin_url', '').strip()
        profile.github_url = request.POST.get('github_url', '').strip()

        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    # =========================
    # PROFILE DATA
    # =========================

    context = {
        'user': user,
        'profile': profile,

        'available_skills': Skills.objects.all().order_by('skill_name'),

        'user_skills': JobSeekerSkills.objects.filter(
            job_seeker=profile
        ).select_related('skill'),

        'experiences': WorkExperiences.objects.filter(
            job_seeker=profile
        ).order_by('-start_date'),
    }

    return render(request, 'core/profile.html', context)


# =========================
# FIND OPPORTUNITIES
# =========================

def opportunities_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    search_query = request.GET.get('search', '').strip()
    employment_filter = request.GET.get('employment_type', '')
    arrangement_filter = request.GET.get('work_arrangement', '')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    try:
        profile = JobSeekers.objects.get(user=user)
    except JobSeekers.DoesNotExist:
        messages.error(request, 'This page is only available for job seekers.')
        return redirect('dashboard')

    vacancies = []

    with connection.cursor() as cursor:
        filters = ["status = 'open'"]
        filter_params = []

        if search_query:
            filters.append("job_title ILIKE %s")
            filter_params.append(f"%{search_query}%")

        if employment_filter:
            filters.append("employment_type = %s")
            filter_params.append(employment_filter)

        if arrangement_filter:
            filters.append("work_arrangement = %s")
            filter_params.append(arrangement_filter)

        query = f"""
            SELECT
                vacancy_id,
                job_title,
                employment_type,
                work_arrangement,
                description,
                salary_min,
                salary_max,
                deadline,
                fn_skill_match_percentage(%s, vacancy_id) AS match_percentage
            FROM job_vacancies
            WHERE {' AND '.join(filters)}
            ORDER BY match_percentage DESC
        """

        cursor.execute(
            query,
            [profile.job_seeker_id] + filter_params
        )

        columns = [column[0] for column in cursor.description]

        for row in cursor.fetchall():
            vacancy = dict(zip(columns, row))

            vacancy['employment_type_display'] = (
                str(vacancy['employment_type'] or '')
                .replace('_', ' ')
                .title()
            )

            vacancy['work_arrangement_display'] = (
                str(vacancy['work_arrangement'] or '')
                .replace('_', ' ')
                .title()
            )

            vacancy['salary_min_display'] = (
                f"{int(vacancy['salary_min']):,}".replace(',', '.')
                if vacancy['salary_min'] is not None else None
            )

            vacancy['salary_max_display'] = (
                f"{int(vacancy['salary_max']):,}".replace(',', '.')
                if vacancy['salary_max'] is not None else None
            )

            vacancies.append(vacancy)

    context = {
        'user': user,
        'vacancies': vacancies,
        'search_query': search_query,
        'employment_filter': employment_filter,
        'arrangement_filter': arrangement_filter,
    }

    return render(request, 'core/opportunities.html', context)


# =========================
# JOB DETAIL
# =========================

def job_detail_view(request, vacancy_id):
    if not request.session.get('user_id'):
        return redirect('login')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    try:
        profile = JobSeekers.objects.get(user=user)
    except JobSeekers.DoesNotExist:
        messages.error(request, 'This page is only available for job seekers.')
        return redirect('dashboard')

    # Get vacancy and company information
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                j.vacancy_id,
                j.job_title,
                j.employment_type,
                j.work_arrangement,
                j.description,
                j.salary_min,
                j.salary_max,
                j.deadline,
                j.published_at,
                j.city_id,
                c.company_name,
                c.industry,
                c.description AS company_description,
                c.website_url,
                c.is_verified
            FROM job_vacancies j
            JOIN companies c
                ON j.company_id = c.company_id
            WHERE j.vacancy_id = %s
              AND j.status = 'open'
        """, [vacancy_id])

        columns = [column[0] for column in cursor.description]
        row = cursor.fetchone()

        if not row:
            messages.error(request, 'Job vacancy not found.')
            return redirect('opportunities')

        vacancy = dict(zip(columns, row))

        # Get required skills and compare with user's skills
        cursor.execute("""
            SELECT
                s.skill_id,
                s.skill_name,
                s.skill_category,
                jr.required_level,
                jr.is_mandatory,
                jss.proficiency AS user_proficiency
            FROM job_requirements jr
            JOIN skills s
                ON jr.skill_id = s.skill_id
            LEFT JOIN job_seeker_skills jss
                ON jss.skill_id = s.skill_id
                AND jss.job_seeker_id = %s
            WHERE jr.vacancy_id = %s
            ORDER BY jr.is_mandatory DESC, s.skill_name
        """, [profile.job_seeker_id, vacancy_id])

        skill_columns = [column[0] for column in cursor.description]

        required_skills = [
            dict(zip(skill_columns, row))
            for row in cursor.fetchall()
        ]

    # Compare proficiency levels
    level_order = {
        'beginner': 1,
        'intermediate': 2,
        'advanced': 3,
        'expert': 4,
    }

    for skill in required_skills:
        user_level = level_order.get(
            str(skill['user_proficiency'] or '').lower(), 0
        )

        required_level = level_order.get(
            str(skill['required_level'] or '').lower(), 0
        )

        skill['is_match'] = (
            user_level >= required_level and user_level > 0
        )

        skill['is_missing'] = not skill['is_match']

    matched_skills = sum(
        1 for skill in required_skills if skill['is_match']
    )

    total_skills = len(required_skills)

    match_percentage = (
        round(matched_skills / total_skills * 100)
        if total_skills else 0
    )

    context = {
        'user': user,
        'vacancy': vacancy,
        'required_skills': required_skills,
        'matched_skills': matched_skills,
        'missing_skills': total_skills - matched_skills,
        'match_percentage': match_percentage,
    }

    return render(request, 'core/job_detail.html', context)


# =========================
# APPLY JOB
# =========================

def apply_job_view(request, vacancy_id):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.method != 'POST':
        return redirect('job_detail', vacancy_id=vacancy_id)

    try:
        user = Users.objects.get(
            user_id=request.session['user_id']
        )

        profile = JobSeekers.objects.get(user=user)

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT vacancy_id
                FROM job_vacancies
                WHERE vacancy_id = %s
                  AND status = 'open'
            """, [vacancy_id])

            if not cursor.fetchone():
                messages.error(request, 'This job is no longer available.')
                return redirect('opportunities')

            cursor.execute("""
                SELECT application_id
                FROM applications
                WHERE job_seeker_id = %s
                  AND vacancy_id = %s
            """, [profile.job_seeker_id, vacancy_id])

            if cursor.fetchone():
                messages.warning(request, 'You have already applied for this job.')
                return redirect('job_detail', vacancy_id=vacancy_id)

            cursor.execute("""
                INSERT INTO applications
                    (job_seeker_id, vacancy_id, cover_letter,
                     application_date, status)
                VALUES (%s, %s, %s, %s, %s)
                       """, [
                profile.job_seeker_id,
                vacancy_id,
                '',
                timezone.now(),
                'submitted'
            ])

        messages.success(request, 'Your application has been submitted successfully!')

    except JobSeekers.DoesNotExist:
        messages.error(request, 'Job seeker profile not found.')

    except Exception as e:
        messages.error(request, f'Failed to submit application: {e}')

    return redirect('job_detail', vacancy_id=vacancy_id)

# =========================
# MY APPLICATIONS
# =========================

def my_applications_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    try:
        profile = JobSeekers.objects.get(user=user)
    except JobSeekers.DoesNotExist:
        messages.error(request, 'Job seeker profile not found.')
        return redirect('dashboard')

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                a.application_id,
                a.vacancy_id,
                a.application_date,
                a.status,
                j.job_title,
                c.company_name
            FROM applications a
            JOIN job_vacancies j
                ON a.vacancy_id = j.vacancy_id
            JOIN companies c
                ON j.company_id = c.company_id
            WHERE a.job_seeker_id = %s
            ORDER BY a.application_date DESC
        """, [profile.job_seeker_id])

        columns = [column[0] for column in cursor.description]

        applications = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    context = {
        'user': user,
        'applications': applications,
    }

    return render(
        request,
        'core/my_applications.html',
        context
    )


def company_profile_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    if request.method == 'POST':
        company.company_name = request.POST.get('company_name', '').strip()
        company.industry = request.POST.get('industry', '').strip()
        company.description = request.POST.get('description', '').strip()
        company.website_url = request.POST.get('website_url', '').strip()

        company.save(update_fields=[
            'company_name',
            'industry',
            'description',
            'website_url',
        ])

        messages.success(request, 'Company profile updated successfully!')
        return redirect('company_profile')

    context = {
        'user': user,
        'company': company,
    }

    return render(request, 'core/company_profile.html', context)


# =========================
# COMPANY MANAGE VACANCIES
# =========================


def company_vacancies_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                vacancy_id,
                job_title,
                employment_type,
                work_arrangement,
                salary_min,
                salary_max,
                deadline,
                status
            FROM job_vacancies
            WHERE company_id = %s
            ORDER BY created_at DESC
        """, [company.company_id])

        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        print("LOGIN USER ID:", user.user_id)
        print("COMPANY ID:", company.company_id)
        print("JUMLAH LOWONGAN:", len(rows))
        print("DATA LOWONGAN:", rows)

        vacancies = [
            dict(zip(columns, row))
            for row in rows
        ]

    context = {
        'company': company,
        'vacancies': vacancies,
    }

    return render(
        request,
        'core/company_vacancies.html',
        context
    )


def add_vacancy_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    if request.method == 'POST':
        job_title = request.POST.get('job_title', '').strip()
        employment_type = request.POST.get('employment_type', '').strip()
        work_arrangement = request.POST.get('work_arrangement', '').strip()
        description = request.POST.get('description', '').strip()
        salary_min = request.POST.get('salary_min') or None
        salary_max = request.POST.get('salary_max') or None
        deadline = parse_date(request.POST.get('deadline', ''))

        if not job_title or not employment_type or not work_arrangement or not description:
            messages.error(request, 'Please complete all required fields.')
            return redirect('add_vacancy')

        try:
            JobVacancies.objects.create(
                company=company,
                city=None,
                job_title=job_title,
                employment_type=employment_type,
                work_arrangement=work_arrangement,
                description=description,
                salary_min=salary_min,
                salary_max=salary_max,
                published_at=timezone.now(),
                deadline=deadline,
                status='open',
                created_at=timezone.now(),
                updated_at=timezone.now()
            )

            messages.success(request, 'New vacancy added successfully!')
            return redirect('company_vacancies')

        except Exception as e:
            messages.error(request, f'Failed to add vacancy: {e}')

    return render(
        request,
        'core/add_vacancy.html',
        {'company': company}
    )

def edit_vacancy_view(request, vacancy_id):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    # Ambil lowongan milik perusahaan yang sedang login
    vacancy = get_object_or_404(
        JobVacancies,
        vacancy_id=vacancy_id,
        company=company
    )

    if request.method == 'POST':
        job_title = request.POST.get('job_title', '').strip()
        employment_type = request.POST.get('employment_type', '').strip()
        work_arrangement = request.POST.get('work_arrangement', '').strip()
        description = request.POST.get('description', '').strip()
        salary_min = request.POST.get('salary_min') or None
        salary_max = request.POST.get('salary_max') or None
        deadline = parse_date(request.POST.get('deadline', ''))

        if not job_title or not employment_type or not work_arrangement or not description:
            messages.error(request, 'Please complete all required fields.')
        else:
            try:
                vacancy.job_title = job_title
                vacancy.employment_type = employment_type
                vacancy.work_arrangement = work_arrangement
                vacancy.description = description
                vacancy.salary_min = salary_min
                vacancy.salary_max = salary_max
                vacancy.deadline = deadline
                vacancy.updated_at = timezone.now()

                vacancy.save(update_fields=[
                    'job_title',
                    'employment_type',
                    'work_arrangement',
                    'description',
                    'salary_min',
                    'salary_max',
                    'deadline',
                    'updated_at'
                ])

                messages.success(request, 'Vacancy updated successfully!')
                return redirect('company_vacancies')

            except Exception as e:
                messages.error(request, f'Failed to update vacancy: {e}')

    return render(
        request,
        'core/edit_vacancy.html',
        {
            'company': company,
            'vacancy': vacancy
        }
    )

def delete_vacancy_view(request, vacancy_id):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    vacancy = get_object_or_404(
        JobVacancies,
        vacancy_id=vacancy_id,
        company=company
    )

    if request.method == 'POST':
        try:
            vacancy.delete()
            messages.success(request, 'Vacancy deleted successfully!')
        except Exception as e:
            messages.error(
                request,
                f'Failed to delete vacancy: {e}'
            )

        return redirect('company_vacancies')

    return redirect('company_vacancies')

def company_applicants_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    applications = Applications.objects.filter(
        vacancy__company=company
    ).select_related(
        'job_seeker__user',
        'vacancy'
    ).order_by('-application_date')

    context = {
        'company': company,
        'applications': applications
    }

    return render(
        request,
        'core/company_applicants.html',
        context
    )



def update_application_status_view(request, application_id):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    if request.method == 'POST':
        user = get_object_or_404(
            Users,
            user_id=request.session['user_id']
        )

        company = get_object_or_404(
            Companies,
            user=user
        )

        application = get_object_or_404(
            Applications,
            application_id=application_id,
            vacancy__company=company
        )

        new_status = request.POST.get('status')
        old_status = application.status

        if (
    new_status in ['reviewed', 'shortlisted', 'accepted', 'rejected']
    and new_status != old_status
):
            status_messages = {
    'reviewed': 'Your application has been reviewed by the company.',
    'shortlisted': 'Congratulations! You have been shortlisted.',
    'accepted': 'Congratulations! Your application has been accepted.',
    'rejected': 'Unfortunately, your application was not accepted.'
}

            application.status = new_status
            application.save()

            Notifications.objects.create(
                application=application,
                old_status=old_status,
                new_status=new_status,
                message=status_messages[new_status],
                is_read=False,
                created_at=timezone.now()
            )

    return redirect('company_applicants')


def applicant_detail_view(request, application_id):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'company':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    company = get_object_or_404(
        Companies,
        user=user
    )

    application = get_object_or_404(
        Applications.objects.select_related(
            'job_seeker__user',
            'vacancy'
        ),
        application_id=application_id,
        vacancy__company=company
    )

    job_seeker = application.job_seeker

    skills = JobSeekerSkills.objects.filter(
        job_seeker=job_seeker
    ).select_related('skill')

    experiences = WorkExperiences.objects.filter(
        job_seeker=job_seeker
    ).order_by('-start_date')

    context = {
        'application': application,
        'job_seeker': job_seeker,
        'skills': skills,
        'experiences': experiences,
    }

    return render(
        request,
        'core/applicant_detail.html',
        context
    )


def notifications_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'job_seeker':
        return redirect('dashboard')

    user = get_object_or_404(
        Users,
        user_id=request.session['user_id']
    )

    profile = get_object_or_404(
        JobSeekers,
        user=user
    )

    notifications = Notifications.objects.filter(
        application__job_seeker=profile
    ).select_related(
        'application__vacancy'
    ).order_by('-created_at')

    context = {
        'user': user,
        'notifications': notifications,
    }

    return render(
        request,
        'core/notifications.html',
        context
    )

def training_view(request):
    if not request.session.get('user_id'):
        return redirect('login')

    if request.session.get('user_role') != 'job_seeker':
        return redirect('dashboard')

    trainings = TrainingPrograms.objects.filter(
        status='open'
    ).select_related(
        'provider'
    ).order_by('start_date')

    context = {
        'trainings': trainings,
    }

    return render(
        request,
        'core/training.html',
        context
    )