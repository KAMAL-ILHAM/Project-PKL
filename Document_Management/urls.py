from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('agenda.urls')), # Mengarahkan halaman utama ke app agenda
]

# Konfigurasi agar file PDF dan CSS bisa diakses di browser lokal
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


    