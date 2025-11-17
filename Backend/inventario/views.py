from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Producto, Categoria
from django.http import JsonResponse



def home(request):
    # Mostrar todas las categorías activas (evita dependencias de nombres singulares/plurales)
    categorias = Categoria.objects.filter(activa=True)
    productos_destacados = Producto.objects.filter(activo=True)[:8]
    productos_prueba = Producto.objects.filter(nombre__icontains="Prueba", activo=True)

    context = {
        'categorias': categorias,
        'productos_destacados': productos_destacados,
        'productos_prueba': productos_prueba,
    }
    return render(request, 'home.html', context)



def catalogo(request):
    productos = Producto.objects.filter(activo=True)
    categorias = Categoria.objects.filter(activa=True)
    categoria_id = request.GET.get('categoria')
    busqueda = request.GET.get('q')

    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    if busqueda:
        productos = productos.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )
    context = {
        'productos': productos,
        'categorias': categorias,
        'filtros_activos': {
            'categoria': categoria_id,
            'busqueda': busqueda,
        }
    }
    return render(request, 'catalogo.html', context)


def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    productos_relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        activo=True
    ).exclude(id=producto_id)[:4]

    context = {
        'producto': producto,
        'productos_relacionados': productos_relacionados,
    }
    return render(request, 'detalle_producto.html', context)


def checkout(request):
    return render(request, 'checkout.html')


def api_productos(request):
    """API simple que devuelve productos y categorias. Las URLs de las imágenes
    son absolutas (request.build_absolute_uri) para que el frontend React las
    pueda consumir directamente desde el backend.
    """
    productos_qs = Producto.objects.filter(activo=True)
    categorias_qs = Categoria.objects.filter(activa=True)

    productos = []
    for p in productos_qs:
        imagen_url = ''
        try:
            # Preferir imágenes relacionadas (ProductoImagen) si existen
            if hasattr(p, 'imagenes') and p.imagenes.exists():
                primera = p.imagenes.first()
                if primera and getattr(primera, 'imagen', None):
                    imagen_url = request.build_absolute_uri(primera.imagen.url)
            # Si no hay imágenes relacionadas, usar el campo imagen del producto
            elif p.imagen:
                imagen_url = request.build_absolute_uri(p.imagen.url)
        except Exception:
            imagen_url = ''
        # Si no hay imagen en absoluto, usar un placeholder público
        if not imagen_url:
            imagen_url = 'https://via.placeholder.com/400x250?text=Sin+imagen'
        productos.append({
            'id': p.id,
            'nombre': p.nombre,
            'sku': p.sku,
            'precio': float(p.precio) if p.precio is not None else 0,
            'costo': float(p.costo) if p.costo is not None else 0,
            'stock': p.stock,
            'descripcion': p.descripcion,
            'imagen': imagen_url,
            'categoria': {
                'id': p.categoria.id,
                'nombre': p.categoria.nombre,
            },
            'activo': p.activo,
        })

    categorias = [{'id': c.id, 'nombre': c.nombre} for c in categorias_qs]

    return JsonResponse({'productos': productos, 'categorias': categorias}, safe=False)
