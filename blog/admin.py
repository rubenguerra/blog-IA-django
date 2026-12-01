from django.contrib import admin, messages
from django.utils import timezone
from .models import Categoria, Post, Comentario, Contacto, Suscriptores
from .servicios_ia import generar_resumen_articulo


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'estado', 'fecha_creacion')
    list_filter = ('estado',)
    search_fields = ('nombre',)
    prepopulated_fields = {'slug': ('nombre',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'nivel', 'tiempo_lectura', 'publicado', 'estado', 'fecha_publicacion')
    list_filter = ('publicado', 'estado', 'nivel', 'categoria', 'fecha_publicacion')
    search_fields = ('titulo', 'descripcion', 'contenido')
    prepopulated_fields = {'slug': ('titulo',)}
    date_hierarchy = 'fecha_publicacion'
    ordering = ('-fecha_publicacion',)
    readonly_fields = ('tiempo_lectura', 'fecha_creacion', 'fecha_modificacion')
    actions = ['marcar_publicado', 'marcar_borrador', 'generar_resumen_ia']

    # Agrupación visual de los campos en el formulario de edición
    fieldsets = (
        ('Información Principal', {
            'fields': ('titulo', 'slug', 'autor', 'categoria', 'nivel', 'imagen_referencial')
        }),
        ('Contenido y SEO', {
            'fields': ('descripcion', 'contenido', 'tags')
        }),
        ('Recursos de IA y Enlaces', {
            'fields': ('resumen_ia', 'repositorio_github', 'paper_url'),
            'classes': ('collapse',),  # Sección plegable para mantener limpia la vista
        }),
        ('Control de Publicación', {
            'fields': ('publicado', 'estado', 'fecha_publicacion', 'tiempo_lectura')
        }),
    )

    @admin.action(description='Publicar posts seleccionados')
    def marcar_publicado(self, request, queryset):
        queryset.update(publicado=True, estado=True, fecha_publicacion=timezone.now())

    @admin.action(description='Mover a borrador')
    def marcar_borrador(self, request, queryset):
        queryset.update(publicado=False)

    @admin.action(description='Generar resumen TL;DR con Gemini AI')
    def generar_resumen_ia(self, request, queryset):
        procesados = 0
        for post in queryset:
            try:
                resumen = generar_resumen_articulo(post.titulo, post.contenido)
                post.resumen_ia = resumen
                post.save(update_fields=['resumen_ia'])
                procesados += 1
            except Exception as e:
                self.message_user(
                    request,
                    f"Error al procesar '{post.titulo}': {str(e)}",
                    level=messages.ERROR
                )

        if procesados > 0:
            self.message_user(
                request,
                f"Se generó el resumen con Gemini para {procesados} artículo(s).",
                level=messages.SUCCESS
            )


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'post', 'fecha_creacion', 'estado')
    list_filter = ('estado', 'fecha_creacion', 'fecha_modificacion')
    search_fields = ('nombre', 'email', 'contenido')
    actions = ['aprobar_comentarios', 'ocultar_comentarios']

    @admin.action(description='Aprobar comentarios seleccionados')
    def aprobar_comentarios(self, request, queryset):
        queryset.update(estado=True)

    @admin.action(description='Ocultar comentarios seleccionados')
    def ocultar_comentarios(self, request, queryset):
        queryset.update(estado=False)


@admin.register(Contacto)
class ContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'correo', 'asunto', 'fecha_creacion', 'estado')
    list_filter = ('estado', 'fecha_creacion')
    search_fields = ('nombre', 'correo', 'asunto', 'mensaje')
    readonly_fields = ('nombre', 'correo', 'asunto', 'mensaje', 'fecha_creacion')


@admin.register(Suscriptores)
class SuscriptoresAdmin(admin.ModelAdmin):
    list_display = ('correo', 'estado', 'fecha_creacion')
    list_filter = ('estado', 'fecha_creacion')
    search_fields = ('correo',)
