from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('words.urls')),
    path('api/', include('words.api_urls')),
]