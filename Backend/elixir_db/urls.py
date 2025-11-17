from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static
from inventario import views as inventario_views

admin.site.site_header = "Elixir - Administración"
admin.site.site_title = "Elixir Admin"

urlpatterns = [
    # Redirigir la raíz a la página principal del inventario
    path('', RedirectView.as_view(pattern_name='inventario:home', permanent=False)),
    path('admin/', admin.site.urls),
    path('home/', RedirectView.as_view(pattern_name='inventario:home', permanent=False)),
    path('inventario/', include('inventario.urls')),
    # API raíz para compatibilidad con el proxy del frontend (fetch('/api/productos'))
    path('api/productos', inventario_views.api_productos, name='api_productos_root'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
