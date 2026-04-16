from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import include, path


def root(_request):
  return redirect('/admin/', permanent=False)


def favicon(_request):
  return HttpResponse(status=204)


urlpatterns = [
  path('', root),
  path('favicon.ico', favicon),
  path('admin/', admin.site.urls),
  path('api/', include('api.urls')),
]

if settings.DEBUG:
  urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
