from django.urls import path
from . import views

# Defines the app's namespace
app_name = 'main'

urlpatterns = [
    # Homepage - Handles data entry and saving
    path('', views.index, name='home'), 
    
    # Display the saved resume data
    path('view/', views.view_resume, name='view_resume'),
    
    # Endpoint to generate and download the PDF
    path('download/', views.download_pdf, name='download_pdf'),
]