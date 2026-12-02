
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # REST APIs
    path('api/', include('orders.api_urls')),

    # Customer Website
    path('', include('orders.urls')),

]


# MEDIA FILES
if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
