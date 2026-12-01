from .models import Post


def posts_footer(request):
    """
    Envía 6 posts publicados con imagen a todas las plantillas para el footer.
    """
    posts_galeria = (
        Post.publico.exclude(imagen_referencial='')
        .order_by('-fecha_publicacion')[:6]
    )
    return {
        'posts_footer_fila1': posts_galeria[:3],
        'posts_footer_fila2': posts_galeria[3:6],
    }
