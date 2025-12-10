from django.contrib import admin
from .models import PersonalInfo, Experience, Education, Skill

# --- Inline Classes for Related Models ---

class ExperienceInline(admin.StackedInline):
    """Allows adding/editing Experience entries directly on the PersonalInfo page."""
    model = Experience
    extra = 1 # Show one empty form for a new entry

class EducationInline(admin.StackedInline):
    """Allows adding/editing Education entries directly on the PersonalInfo page."""
    model = Education
    extra = 1

class SkillInline(admin.StackedInline):
    """Allows adding/editing Skill entries directly on the PersonalInfo page."""
    model = Skill
    extra = 3 # Show three empty forms for new entries

# --- Main Admin Model for PersonalInfo ---

@admin.register(PersonalInfo)
class PersonalInfoAdmin(admin.ModelAdmin):
    """The primary model admin that embeds all other resume sections."""
    fieldsets = (
        (None, {'fields': ('name', 'email', 'phone')}),
        ('Professional Summary & Links', {'fields': ('summary', 'linkedin', 'github')}),
    )
    # Include the related models as inlines
    inlines = [
        ExperienceInline,
        EducationInline,
        SkillInline,
    ]
    list_display = ('name', 'email', 'phone')
    search_fields = ['name']

# If you wanted to register the models separately, you would use:
# admin.site.register(Experience)
# admin.site.register(Education)
# admin.site.register(Skill)

# But using the Inlines above makes the workflow much cleaner!