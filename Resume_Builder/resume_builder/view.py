from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest, HttpResponse
from django.db import transaction # For atomic operations

from .models import PersonalInfo, Experience, Education, Skill
from .reportlab_generator import create_resume_pdf

# --- Utility to get all data for the primary person ---
def get_resume_data():
    """Fetches all related data for the single PersonalInfo object (or None)."""
    try:
        person = PersonalInfo.objects.first()
        if not person:
            return None, {}

        data = {
            'personal_info': person,
            'experiences': Experience.objects.filter(person=person),
            'educations': Education.objects.filter(person=person),
            'skills': Skill.objects.filter(person=person),
        }
        return person, data
    except Exception:
        # Handle case where tables are not ready/empty, return default data
        return None, {}

# --- 1. Data Entry/Homepage View ---
def index(request: HttpRequest) -> HttpResponse:
    """
    Handles displaying the main page and processing the form submission 
    to save/update data.
    """
    person, data = get_resume_data()
    
    if request.method == 'POST':
        # --- Handle Data Saving ---
        
        # 1. Update/Create Personal Info
        # We assume one person, so we grab or create the first instance
        if not person:
            person = PersonalInfo.objects.create(name=request.POST.get('name', 'N/A'), email='temp@example.com') 
            
        # Update fields from POST data, handling the photo separately
        person.name = request.POST.get('name', person.name)
        person.email = request.POST.get('email', person.email)
        person.phone = request.POST.get('phone', person.phone)
        person.linkedin = request.POST.get('linkedin')
        person.github = request.POST.get('github')
        person.summary = request.POST.get('summary', person.summary)
        
        # Handle Photo Upload
        if 'photo' in request.FILES:
            person.photo = request.FILES['photo']
            
        person.save()
        
        # NOTE: For simplicity, we are not handling saving Experiences, Education, 
        # and Skills via this single form yet. 
        # For now, it will redirect to the view page where the PDF can be generated.
        return redirect('main:view_resume')

    # --- Handle Initial Page Load ---
    context = {
        'person': person,
        'data': data
    }
    return render(request, 'index.html', context)

# --- 2. Resume Display View (to trigger PDF download) ---
def view_resume(request: HttpRequest) -> HttpResponse:
    """
    Displays the current saved resume data and provides the download link.
    """
    person, data = get_resume_data()
    
    if not person:
        # If no data exists, redirect back to the data entry form
        return redirect('main:index')
    
    context = {
        'person': person,
        'experiences': data.get('experiences'),
        'educations': data.get('educations'),
        'skills': data.get('skills'),
    }
    return render(request, 'resume_view.html', context)

# --- 3. PDF Download View ---
def download_pdf(request: HttpRequest) -> HttpResponse:
    """
    Generates and returns the PDF file for download.
    """
    person, data = get_resume_data()
    
    if not person:
        return HttpResponse("No resume data found to generate PDF.", status=404)
        
    try:
        # Generate the PDF content using the ReportLab function
        pdf_bytes = create_resume_pdf(data)
    except Exception as e:
        # ReportLab requires a file path for the image, which might fail if no photo exists
        return HttpResponse(f"PDF Generation Error: {e}", status=500)
    
    # Create the HTTP response with the PDF content
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{person.name.replace(" ", "_")}_Resume.pdf"'
    return response