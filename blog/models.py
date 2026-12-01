from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django.utils import timezone
from django.utils.text import slugify
from django.urls import reverse
from django.contrib.auth.models import User
from taggit.managers import TaggableManager
import math
import re


class ModeloBase(models.Model):
    id = models.AutoField(primary_key=True)
    estado = models.BooleanField('Estado', default=True)
    fecha_creacion = models.DateTimeField('Fecha de Creación', auto_now_add=True)
    fecha_modificacion = models.DateTimeField('Fecha de Modificación', auto_now=True)
    fecha_eliminacion = models.DateTimeField('Fecha de Eliminación', null=True, blank=True)

    class Meta:
        abstract = True


class AdminPublicado(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(estado=True, publicado=True)


class Categoria(ModeloBase):
    nombre = models.CharField('Nombre de la Categoría', max_length=100, unique=True)
    slug = models.SlugField('Slug', max_length=120, unique=True, blank=True, null=True)
    imagen_referencial = models.ImageField('Imagen Referencial', upload_to='categoria/', blank=True, null=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        slug_valido = self.slug or slugify(self.nombre)
        return reverse('blog:categoria_detalle', args=[slug_valido])

    def __str__(self):
        return self.nombre


class Post(ModeloBase):
    NIVELES = (
        ('principiante', 'Principiante'),
        ('intermedio', 'Intermedio'),
        ('avanzado', 'Avanzado'),
    )

    titulo = models.CharField('Título del Post', max_length=150, unique=True)
    slug = models.SlugField('Slug', max_length=250, unique=True, blank=True)
    descripcion = models.TextField('Descripción corta (SEO)')
    resumen_ia = models.TextField('Resumen generado por IA (TL;DR)', blank=True, null=True)

    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts')
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='posts')

    contenido = CKEditor5Field('Contenido', config_name='extends')
    imagen_referencial = models.ImageField('Imagen Referencial', upload_to='imagenes/', max_length=255)

    # Campos específicos para IA / Tecnología
    nivel = models.CharField('Nivel Técnico', max_length=15, choices=NIVELES, default='principiante')
    tiempo_lectura = models.PositiveIntegerField('Tiempo de lectura (min)', default=1, editable=False)
    repositorio_github = models.URLField('Enlace a GitHub', blank=True, null=True)
    paper_url = models.URLField('Enlace a Paper (arXiv, etc.)', blank=True, null=True)

    # Control de publicación
    publicado = models.BooleanField('Publicado', default=False)
    fecha_publicacion = models.DateTimeField('Fecha de Publicación', default=timezone.now)

    objects = models.Manager()
    publico = AdminPublicado()
    tags = TaggableManager()

    class Meta:
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'
        ordering = ('-fecha_publicacion',)

    def save(self, *args, **kwargs):
        # Generar slug automáticamente
        if not self.slug:
            self.slug = slugify(self.titulo)

        # Calcular tiempo de lectura (promedio 200 palabras por minuto)
        texto_limpio = re.sub(r'<[^>]*>', '', self.contenido)
        palabras = len(texto_limpio.split())
        self.tiempo_lectura = max(1, math.ceil(palabras / 200))

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog:detalle_post', args=[self.slug])

    def __str__(self):
        return self.titulo


class Contacto(ModeloBase):
    nombre = models.CharField(max_length=100)
    correo = models.EmailField(max_length=250)
    asunto = models.CharField(max_length=100)
    mensaje = models.TextField('Mensaje')

    class Meta:
        verbose_name = 'Contacto'
        verbose_name_plural = 'Contactos'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return self.asunto


class Suscriptores(ModeloBase):
    correo = models.EmailField(unique=True, max_length=200)

    class Meta:
        verbose_name = 'Suscriptor'
        verbose_name_plural = 'Suscriptores'

    def __str__(self):
        return self.correo


class Comentario(ModeloBase):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comentarios')
    nombre = models.CharField(max_length=80)
    email = models.EmailField()
    contenido = models.TextField()

    class Meta:
        ordering = ('fecha_creacion',)
        verbose_name = 'Comentario'
        verbose_name_plural = 'Comentarios'

    def __str__(self):
        return f'Comentario de {self.nombre} en {self.post}'
