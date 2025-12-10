from django import forms
from .models import PersonalInfo, Experience, Education, Skill, KeyAchievement, Course, Interest

# --- PERSONAL INFO FORM ---
class PersonalInfoForm(forms.ModelForm):
    class Meta:
        model = PersonalInfo
        fields = ['name', 'title', 'email', 'phone', 'address', 'linkedin', 'github', 'summary', 'photo']
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4, 'placeholder': 'A concise professional summary (4-5 lines)'}),
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Senior Software Engineer'}),
            'address': forms.TextInput(attrs={'placeholder': 'City, Region (e.g., New York, NY)'}),
            'linkedin': forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/...'}),
            'github': forms.URLInput(attrs={'placeholder': 'https://github.com/...'}),
        }
        
# --- EXPERIENCE FORM ---
class ExperienceForm(forms.ModelForm):
    # Use CharField for dates to allow flexible input (YYYY-MM or just YYYY)
    start_date = forms.CharField(max_length=7, help_text="Format: YYYY-MM")
    end_date = forms.CharField(max_length=7, required=False, help_text="Format: YYYY-MM (Leave blank for 'Present')")

    class Meta:
        model = Experience
        fields = ['title', 'company', 'location', 'start_date', 'end_date', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Use a new line for each bullet point.'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, State/Country'}),
        }

# --- EDUCATION FORM ---
class EducationForm(forms.ModelForm):
    start_date = forms.CharField(max_length=7, help_text="Format: YYYY-MM")
    end_date = forms.CharField(max_length=7, required=False, help_text="Format: YYYY-MM (Leave blank for 'Present')")

    class Meta:
        model = Education
        fields = ['degree', 'institution', 'start_date', 'end_date', 'gpa']
        widgets = {
            'gpa': forms.TextInput(attrs={'placeholder': 'e.g., 3.8/4.0'}),
        }

# --- SKILL FORM ---
class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['category', 'name']
        widgets = {
            'category': forms.TextInput(attrs={'placeholder': "e.g., Programming Languages"}),
            'name': forms.TextInput(attrs={'placeholder': "e.g., Python, JavaScript, SQL"}),
        }

# --- NEW FORMS ---

class KeyAchievementForm(forms.ModelForm):
    class Meta:
        model = KeyAchievement
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': "e.g., Led Cross-Functional Team"}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Quantify your impact (e.g., Reduced processing time by 40%).'}),
        }

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'institution']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': "e.g., AWS Certified Developer - Associate"}),
            'institution': forms.TextInput(attrs={'placeholder': "e.g., Amazon Web Services (AWS)"}),
        }

class InterestForm(forms.ModelForm):
    class Meta:
        model = Interest
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': "e.g., Chess, Hiking, Piano"}),
        }