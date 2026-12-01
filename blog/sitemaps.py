from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Post, Categoria


class PostSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.9

    def items(self):
        return Post.publico.all()

    def lastmod(self, obj):
        # Si el post fue modificado después de publicarse, informamos la fecha de edición
        return obj.fecha_modificacion or obj.fecha_publicacion


class CategoriaSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return Categoria.objects.filter(estado=True)

    def location(self, obj):
        return reverse('blog:categoria_detalle', args=[obj.slug])

    def lastmod(self, obj):
        return obj.fecha_modificacion
