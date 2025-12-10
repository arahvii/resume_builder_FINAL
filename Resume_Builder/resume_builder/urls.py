"""
URL configuration for resume_builder project.
This is the main router that directs traffic to applications.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings # NEW
from django.conf.urls.static import static # NEW

urlpatterns = [
    # Path for Django's administrative interface
    path('admin/', admin.site.urls),

    # Route the project root (homepage '/') to the 'main' app's URL configuration
    path('', include('main.urls')),
]

# NEW: Add URL patterns for serving media files (user uploads) only in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)