from django.shortcuts import render, redirect, get_object_or_404
from .models import PersonalInfo, Experience, Education, Skill, KeyAchievement, Course, Interest
from .forms import (
    PersonalInfoForm, ExperienceForm, EducationForm, SkillForm, 
    KeyAchievementForm, CourseForm, InterestForm
)
from datetime import datetime
from django.db.models import Max
from django.http import HttpResponse
from django.template.loader import render_to_string
import pdfkit 

# --- Helper Functions ---

def parse_date_input(date_str):
    """Converts YYYY-MM string to a date object, or returns None."""
    if not date_str:
        return None
    try:
        # We assume the 1st day of the month for YYYY-MM input
        return datetime.strptime(date_str, '%Y-%m').date()
    except ValueError:
        # If the format is invalid, return None
        return None

# --- Main Views ---

def index(request):
    """Handles data entry and saving for all resume sections."""
    
    # 1. Get or Create PersonalInfo (main entry point)
    person, created = PersonalInfo.objects.get_or_create(
        pk=PersonalInfo.objects.aggregate(Max('pk'))['pk__max'] or 1
    )

    # 2. Instantiate Forms (Default GET behavior)
    # These are used for rendering in GET request
    forms = {
        'personal_info_form': PersonalInfoForm(instance=person),
        'experience_form': ExperienceForm(),
        'education_form': EducationForm(),
        'skill_form': SkillForm(),
        'key_achievement_form': KeyAchievementForm(),
        'course_form': CourseForm(),
        'interest_form': InterestForm(),
    }

    # 3. Handle POST Request
    if request.method == 'POST':
        
        # Instantiate PersonalInfo form with POST data (for all actions)
        personal_info_form_instance = PersonalInfoForm(request.POST, request.FILES, instance=person)
        
        # --- PERSONAL INFO SAVE ---
        if 'save_info' in request.POST:
            form = personal_info_form_instance # Use the instantiated form
            
            if form.is_valid():
                # CRITICAL FIX FOR IntegrityError:
                optional_fields = ['phone', 'title', 'address', 'linkedin', 'github', 'summary']
                for field in optional_fields:
                    value = form.cleaned_data.get(field)
                    if value is None:
                        # Ensures optional fields are saved as '' instead of NULL
                        setattr(person, field, '')
                
                form.save()
        
        # --- EXPERIENCE ADD/DELETE ---
        elif 'add_exp' in request.POST:
            # Instantiate the specific form with POST data
            form = ExperienceForm(request.POST) 
            if form.is_valid():
                new_exp = form.save(commit=False)
                new_exp.person = person
                
                # Handle Date Parsing
                new_exp.start_date = parse_date_input(form.cleaned_data['start_date'])
                new_exp.end_date = parse_date_input(form.cleaned_data['end_date'])
                
                if new_exp.start_date:
                    new_exp.save()
                    
            # If form is NOT valid, we need to pass it back to context
            forms['experience_form'] = form

        elif 'delete_exp' in request.POST:
            Experience.objects.filter(pk=request.POST['delete_exp'], person=person).delete()

        # --- EDUCATION ADD/DELETE ---
        elif 'add_edu' in request.POST:
            form = EducationForm(request.POST)
            if form.is_valid():
                new_edu = form.save(commit=False)
                new_edu.person = person
                
                # Handle Date Parsing
                new_edu.start_date = parse_date_input(form.cleaned_data['start_date'])
                new_edu.end_date = parse_date_input(form.cleaned_data['end_date'])
                
                if new_edu.start_date:
                    new_edu.save()
                    
            forms['education_form'] = form

        elif 'delete_edu' in request.POST:
            Education.objects.filter(pk=request.POST['delete_edu'], person=person).delete()
            
        # --- SKILL ADD/DELETE ---
        elif 'add_skill' in request.POST:
            form = SkillForm(request.POST)
            if form.is_valid():
                new_skill = form.save(commit=False)
                new_skill.person = person
                new_skill.save()
                
            forms['skill_form'] = form

        elif 'delete_skill' in request.POST:
            Skill.objects.filter(pk=request.POST['delete_skill'], person=person).delete()

        # --- KEY ACHIEVEMENT ADD/DELETE (New) ---
        elif 'add_achievement' in request.POST:
            form = KeyAchievementForm(request.POST)
            if form.is_valid():
                new_achievement = form.save(commit=False)
                new_achievement.person = person
                new_achievement.save()
                
            forms['key_achievement_form'] = form
                
        elif 'delete_achievement' in request.POST:
            KeyAchievement.objects.filter(pk=request.POST['delete_achievement'], person=person).delete()

        # --- COURSE ADD/DELETE (New) ---
        elif 'add_course' in request.POST:
            form = CourseForm(request.POST)
            if form.is_valid():
                new_course = form.save(commit=False)
                new_course.person = person
                new_course.save()
                
            forms['course_form'] = form
                
        elif 'delete_course' in request.POST:
            Course.objects.filter(pk=request.POST['delete_course'], person=person).delete()

        # --- INTEREST ADD/DELETE (New) ---
        elif 'add_interest' in request.POST:
            form = InterestForm(request.POST)
            if form.is_valid():
                new_interest = form.save(commit=False)
                new_interest.person = person
                new_interest.save()
                
            # Interest form handling passed validation, but still update forms dictionary
            forms['interest_form'] = form

        elif 'delete_interest' in request.POST:
            Interest.objects.filter(pk=request.POST['delete_interest'], person=person).delete()

        # If any action was successful and redirected, we stop here.
        # If a form failed validation, we continue to the context generation below 
        # to render the page with the failed form and error messages.
        if personal_info_form_instance.is_valid() and 'save_info' in request.POST:
            return redirect('main:index')
        # If it was an add/delete action on sub-model, also redirect for clean refresh, 
        # unless a form failed validation (which will drop through).
        if any(key in request.POST for key in ['delete_exp', 'delete_edu', 'delete_skill', 'delete_achievement', 'delete_course', 'delete_interest']):
             return redirect('main:index')
        if any(key in request.POST for key in ['add_exp', 'add_edu', 'add_skill', 'add_achievement', 'add_course', 'add_interest']):
             # If an 'add' action occurred, only redirect if the form was valid. 
             # If invalid, drop through to show errors.
             # We rely on 'forms' dictionary having the correct instance now.
             pass
        
        # CRITICAL: If a form failed validation, update the forms dictionary with the POST instance
        forms['personal_info_form'] = personal_info_form_instance


    # 4. Context for GET Request / After POST Redirect / Failed POST Validation
    context = {
        'person': person,
        'experiences': Experience.objects.filter(person=person).order_by('-start_date'),
        'educations': Education.objects.filter(person=person).order_by('-start_date'),
        'skills': Skill.objects.filter(person=person).order_by('category', 'name'),
        'key_achievements': KeyAchievement.objects.filter(person=person).order_by('pk'),
        'courses': Course.objects.filter(person=person).order_by('pk'),
        'interests': Interest.objects.filter(person=person).order_by('pk'),
        **forms # unpack forms for the template, now potentially including error-filled forms
    }
    
    return render(request, 'index.html', context)


def view_resume(request):
    """Renders the resume preview."""
    person = PersonalInfo.objects.last()
    if not person:
        return redirect('main:index')

    context = {
        'person': person,
        'experiences': Experience.objects.filter(person=person).order_by('-start_date'),
        'educations': Education.objects.filter(person=person).order_by('-start_date'),
        'skills': Skill.objects.filter(person=person).order_by('category', 'name'),
        'key_achievements': KeyAchievement.objects.filter(person=person).order_by('pk'),
        'courses': Course.objects.filter(person=person).order_by('pk'),
        'interests': Interest.objects.filter(person=person).order_by('pk'),
    }
    
    return render(request, 'resume_view.html', context)


# --- Template Filter (Needs to be in main/templatetags/main_filters.py) ---

def download_pdf(request):
    """
    Generates a PDF of the resume using pdfkit.
    NOTE: Requires wkhtmltopdf installed and configured.
    """
    person = PersonalInfo.objects.last()
    if not person:
        return redirect('main:index')

    context = {
        'person': person,
        'experiences': Experience.objects.filter(person=person).order_by('-start_date'),
        'educations': Education.objects.filter(person=person).order_by('-start_date'),
        'skills': Skill.objects.filter(person=person).order_by('category', 'name'),
        'key_achievements': KeyAchievement.objects.filter(person=person).order_by('pk'),
        'courses': Course.objects.filter(person=person).order_by('pk'),
        'interests': Interest.objects.filter(person=person).order_by('pk'),
    }

    html = render_to_string('resume_view.html', context)

    # Note: You may need to configure pdfkit path if wkhtmltopdf is not in system PATH
    try:
        pdf = pdfkit.from_string(html, False, options={
            'page-size': 'A4',
            'orientation': 'Portrait',
            'margin-top': '0.5in',
            'margin-right': '0.5in',
            'margin-bottom': '0.5in',
            'margin-left': '0.5in',
            'encoding': "UTF-8",
        })
    except Exception as e:
        # Handle case where wkhtmltopdf is not installed or configured
        return HttpResponse(f"PDF generation error. Ensure wkhtmltopdf is installed and accessible by pdfkit. Error: {e}", status=500)

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{person.name}_Resume.pdf"'
    return response