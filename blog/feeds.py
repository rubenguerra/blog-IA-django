from django.contrib.syndication.views import Feed
from django.template.defaultfilters import truncatewords_html
from django.urls import reverse_lazy
from .models import Post


class LatestPostsFeed(Feed):
    title = 'IA en Español'
    link = reverse_lazy('blog:index')
    description = 'Últimos artículos, tutoriales y novedades sobre Inteligencia Artificial.'

    def items(self):
        # Usamos select_related para evitar consultas extra al traer el autor
        return Post.publico.select_related('autor').all()[:10]

    def item_title(self, item):
        return item.titulo

    def item_description(self, item):
        # Si ya tiene resumen de IA o descripción corta, la usamos; si no, truncamos el HTML de forma segura
        if item.resumen_ia:
            return item.resumen_ia
        if item.descripcion:
            return item.descripcion
        return truncatewords_html(item.contenido, 40)

    def item_pubdate(self, item):
        return item.fecha_publicacion

    def item_author_name(self, item):
        return item.autor.get_full_name() or item.autor.username
