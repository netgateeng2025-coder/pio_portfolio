from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls import handler404, handler500
from projects import views

handler404 = 'projects.views.custom_404'
handler500 = 'projects.views.custom_500'

urlpatterns = [
    path('admin/', admin.site.urls),          # Admin first
    path('', include('projects.urls')),       # Your app URLs
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
