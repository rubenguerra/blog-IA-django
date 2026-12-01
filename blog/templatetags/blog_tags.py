from django import template
from django.db.models import Q, Count
from taggit.models import Tag
from ..models import Post, Categoria


register = template.Library()


@register.simple_tag
def total_posts():
    return Post.publico.count()


@register.inclusion_tag('blog/ultimo_post.html')
def mostrar_ultimos_posts(count=5):
    ultimos_posts = Post.publico.order_by('-fecha_publicacion')[:count]
    return {'ultimos_posts': ultimos_posts}


@register.inclusion_tag('blog/mas_comentados.html')
def get_posts_mas_comentados(count=5):
    mas_comentados = Post.publico.annotate(total_comentarios=Count('comentarios')).order_by('-total_comentarios')[
                     :count]
    return {'mas_comentados': mas_comentados, 'cuenta': count}


@register.simple_tag
def obtener_categorias_con_conteo():
    """
    Devuelve las categorías activas anotadas con el total de posts publicados.
    """
    return Categoria.objects.filter(estado=True).annotate(
        total_posts=Count(
            'posts',
            filter=Q(posts__estado=True, posts__publicado=True)
        )
    ).filter(total_posts__gt=0).order_by('-total_posts', 'nombre')


@register.simple_tag
def obtener_tags_populares(cantidad=8):
    """
    Devuelve las etiquetas más usadas únicamente en posts publicados.
    """
    return Tag.objects.filter(
        post__estado=True,
        post__publicado=True
    ).annotate(
        num_times=Count('post', distinct=True)
    ).order_by('-num_times', 'name')[:cantidad]
