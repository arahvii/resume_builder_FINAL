from django.contrib import admin
from django.urls import path, include # <--- Need to import 'include'

urlpatterns = [
    # This maps the admin page
    path('admin/', admin.site.urls),
    
    # This maps the root URL ('') to the main application's urls.py
    path('', include('main.urls')),
]