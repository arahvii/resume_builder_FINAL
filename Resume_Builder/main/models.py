from django.db import models

class PersonalInfo(models.Model):
    # Core fields
    name = models.CharField(max_length=200)
    email = models.EmailField()
    
    # Optional fields now include default='' for smooth migration of existing records
    phone = models.CharField(max_length=20, blank=True, default='')
    title = models.CharField(max_length=200, blank=True, default='', help_text="The professional role or job title you are applying for (e.g., Senior Software Engineer).")
    address = models.CharField(max_length=255, blank=True, default='', help_text="Your city, region, or full address for contact.")

    # Links
    linkedin = models.URLField(blank=True, default='')
    github = models.URLField(blank=True, default='')
    
    # Summary
    summary = models.TextField(blank=True, default='', help_text="A concise professional summary or objective (4-5 lines).")
    
    # Photo is optional and can be managed via the admin or custom form logic if needed
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)

    def __str__(self):
        return self.name

class Experience(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    start_date = models.DateField()
    
    end_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=100, blank=True, default='', help_text="City, State, or Country (e.g., New York, NY).")
    
    description = models.TextField(help_text="Describe your accomplishments using bullet points (one point per line).")

    def __str__(self):
        return f"{self.title} at {self.company}"

class Education(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    degree = models.CharField(max_length=200)
    institution = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    gpa = models.CharField(max_length=10, blank=True, default='')

    def __str__(self):
        return f"{self.degree} from {self.institution}"

class Skill(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    category = models.CharField(max_length=100, default='Miscellaneous', help_text="e.g., Programming Languages, Databases, Soft Skills")
    name = models.CharField(max_length=100, help_text="e.g., Python, JavaScript, SQL, Teamwork")

    def __str__(self):
        return f"[{self.category}] {self.name}"

# --- NEW MODELS ---

class KeyAchievement(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, help_text="A brief title for the achievement.")
    description = models.TextField(max_length=500, help_text="Detailed description of the achievement or contribution.")
    
    def __str__(self):
        return self.name

class Course(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, help_text="Name of the course, certification, or training program.")
    institution = models.CharField(max_length=200, blank=True, default='', help_text="The provider or institution (e.g., Coursera, Udemy).")
    
    def __str__(self):
        return self.name

class Interest(models.Model):
    person = models.ForeignKey(PersonalInfo, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, help_text="e.g., Hiking, Chess, Photography, AI Ethics")
    
    def __str__(self):
        return self.name