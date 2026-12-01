from django.urls import path
from .feeds import LatestPostsFeed
from .views import (
    Inicio,
    Listado,
    DetallePost,
    ContactView,
    post_list,
    post_share,
    suscribir,
    buscar_posts,
)

app_name = 'blog'

urlpatterns = [
    # Página principal
    path('', Inicio.as_view(), name='index'),

    # Listados generales y por etiquetas
    path('articulos/', post_list, name='post_list'),
    path('buscar/', buscar_posts, name='buscar_posts'),
    path('tag/<slug:tag_slug>/', post_list, name='post_list_by_tag'),

    # Categorías dinámicas (para cualquier categoría nueva que crees en el admin)
    path('categoria/<slug:categoria_slug>/', Listado.as_view(), name='categoria_detalle'),

    # Rutas heredadas de categorías (mantenidas para compatibilidad con tus plantillas actuales)
    path('general/', Listado.as_view(), {'nombre_categoria': 'General'}, name='general'),
    path('machinelearning/', Listado.as_view(), {'nombre_categoria': 'Machine Learning'}, name='machinelearning'),
    path('deeplearning/', Listado.as_view(), {'nombre_categoria': 'Deep-learning'}, name='deeplearning'),
    path('matematica/', Listado.as_view(), {'nombre_categoria': 'Matemáticas'}, name='matematica'),
    path('programacion/', Listado.as_view(), {'nombre_categoria': 'Programación'}, name='programacion'),

    # Contacto y Suscripciones
    path('contacto/', ContactView.as_view(), name='contacto'),
    path('suscribir/', suscribir, name='suscribir'),

    # Feed RSS y compartir
    path('feed/', LatestPostsFeed(), name='post_feed'),
    path('<int:post_id>/compartir/', post_share, name='post_share'),

    # Detalle del post (SIEMPRE AL FINAL para que no capture otras rutas como slugs)
    path('<slug:slug>/', DetallePost.as_view(), name='detalle_post'),
]
