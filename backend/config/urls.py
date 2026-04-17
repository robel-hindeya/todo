from django.contrib import admin
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.urls import include, path


def root(_request):
    return redirect("/admin/")


def favicon(_request):
    # This backend is API-first; returning 204 avoids noisy 404s in logs.
    return HttpResponse(status=204)

def health(_request):
    return JsonResponse({"ok": True})

urlpatterns = [
    path("", root),
    path("favicon.ico", favicon),
    path("healthz", health),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]
