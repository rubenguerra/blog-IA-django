import random
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import FormView
from django.db.models import Count, Q
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.contrib import messages
from django.urls import reverse_lazy
from taggit.models import Tag

from django.views.decorators.http import require_POST

from .models import Post, Categoria, Suscriptores
from .formularios import ContactForm, ComentarioForm, SuscriptoresForm, EmailPostForm, FormBuscar


class Inicio(View):
    def get(self, request, *args, **kwargs):
        # Obtenemos todos los posts públicos en una sola consulta optimizada
        posts_publicos = list(
            Post.publico.select_related('autor', 'categoria').all()
        )

        # Selección aleatoria segura (no falla si hay menos de 5 posts)
        cantidad_destacados = min(len(posts_publicos), 5)
        destacados = random.sample(posts_publicos, cantidad_destacados) if posts_publicos else []

        principal = destacados[0] if len(destacados) > 0 else None
        post1 = destacados[1] if len(destacados) > 1 else None
        post2 = destacados[2] if len(destacados) > 2 else None
        post3 = destacados[3] if len(destacados) > 3 else None
        post4 = destacados[4] if len(destacados) > 4 else None

        # Helper interno para obtener el último post por categoría sin romper si no existe
        def ultimo_por_categoria(nombre_cat):
            return (
                Post.publico.select_related('autor', 'categoria')
                .filter(categoria__nombre__iexact=nombre_cat)
                .first()  # Ya viene ordenado por '-fecha_publicacion' desde el Meta del modelo
            )

        contexto = {
            'principal': principal,
            'post1': post1,
            'post2': post2,
            'post3': post3,
            'post4': post4,
            'post_general': ultimo_por_categoria('General'),
            'post_machine_learning': ultimo_por_categoria('Machine Learning'),
            'post_deep_learning': ultimo_por_categoria('Deep-learning'),
            'post_programacion': ultimo_por_categoria('Programación'),
            'post_matematica': ultimo_por_categoria('Matemáticas'),
        }
        return render(request, 'blog/inicio.html', contexto)


class Listado(View):
    """
    Despliega una lista paginada de posts filtrados por categoría (por slug o por nombre).
    """
    def get(self, request, categoria_slug=None, nombre_categoria=None, *args, **kwargs):
        if categoria_slug:
            categoria = get_object_or_404(Categoria, slug=categoria_slug, estado=True)
        else:
            categoria = get_object_or_404(Categoria, nombre=nombre_categoria, estado=True)

        posts_list = Post.publico.select_related('autor', 'categoria').filter(categoria=categoria)
        paginator = Paginator(posts_list, 6)  # 6 posts por página
        pagina = request.GET.get('page')
        posts = paginator.get_page(pagina)

        contexto = {
            'posts': posts,
            'categoria': categoria,
        }
        return render(request, 'blog/categoria.html', contexto)


def post_list(request, tag_slug=None):
    object_list = Post.publico.select_related('autor', 'categoria').prefetch_related('tags').all()
    tag = None
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        object_list = object_list.filter(tags__in=[tag])

    paginator = Paginator(object_list, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    return render(request, 'blog/lista.html', {
        'page': page,
        'posts': posts,
        'tag': tag
    })


class DetallePost(View):
    def _obtener_contexto(self, post, comentario_form=None, nuevo_comentario=None):
        comentarios = post.comentarios.filter(estado=True)

        # Posts similares basados en etiquetas compartidas (solo publicados)
        post_tags_ids = post.tags.values_list('id', flat=True)
        similar_posts = (
            Post.publico.filter(tags__in=post_tags_ids)
            .exclude(id=post.id)
            .annotate(same_tags=Count('tags'))
            .order_by('-same_tags', '-fecha_publicacion')[:4]
        )

        return {
            'post': post,
            'comentarios': comentarios,
            'similar_posts': similar_posts,
            'comentario_form': comentario_form or ComentarioForm(),
            'nuevo_comentario': nuevo_comentario,
        }

    def get(self, request, slug):
        post = get_object_or_404(
            Post.publico.select_related('autor', 'categoria'),
            slug=slug
        )
        contexto = self._obtener_contexto(post)
        return render(request, 'blog/post.html', contexto)

    def post(self, request, slug):
        post = get_object_or_404(
            Post.publico.select_related('autor', 'categoria'),
            slug=slug
        )
        comentario_form = ComentarioForm(data=request.POST)
        nuevo_comentario = None

        if comentario_form.is_valid():
            nuevo_comentario = comentario_form.save(commit=False)
            nuevo_comentario.post = post
            nuevo_comentario.save()
            messages.success(request, 'Tu comentario ha sido publicado.')
            comentario_form = ComentarioForm()  # Limpia el formulario tras guardar

        contexto = self._obtener_contexto(post, comentario_form, nuevo_comentario)
        return render(request, 'blog/post.html', contexto)


def post_share(request, post_id):
    post = get_object_or_404(Post.publico, id=post_id)
    enviado = False

    if request.method == 'POST':
        form = EmailPostForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            messages.success(request, f"El post {post.titulo} fue enviado de manera exitosa a {cd['a']}.")

            post_url = request.build_absolute_uri(post.get_absolute_url())
            subject = f"{cd['nombre']} recomienda que leas este post: {post.titulo}"
            mensaje = (
                f"Lee '{post.titulo}' en este enlace: {post_url}\n\n"
                f"Comentario de {cd['nombre']} ({cd['email']}): {cd['comentario']}"
            )
            remitente = getattr(settings, 'EMAIL_HOST_USER', 'noreply@tublog.com')
            send_mail(subject, mensaje, remitente, [cd['a']], fail_silently=False)
            enviado = True
    else:
        form = EmailPostForm()

    return render(request, 'blog/share.html', {'post': post, 'form': form, 'sent': enviado})


@require_POST
def suscribir(request):
    form = SuscriptoresForm(request.POST)
    url_anterior = request.META.get('HTTP_REFERER', reverse_lazy('blog:index'))

    if form.is_valid():
        suscriptor = form.save()
        messages.success(request, "¡Te has suscrito a nuestro boletín sobre IA! Gracias por tu apoyo.")

        asunto = '¡GRACIAS POR SUSCRIBIRTE!'
        mensaje = 'Te has suscrito exitosamente a nuestro blog sobre Inteligencia Artificial. ¡¡Gracias por tu apoyo!!'
        remitente = getattr(settings, 'EMAIL_HOST_USER', 'noreply@tublog.com')

        try:
            send_mail(asunto, mensaje, remitente, [suscriptor.correo], fail_silently=True)
        except Exception:
            pass
    else:
        # Extrae el mensaje personalizado que definimos en SuscriptoresForm (ej. correo duplicado)
        for error in form.errors.values():
            messages.error(request, error[0])

    return redirect(url_anterior)


def buscar_posts(request):
    form = FormBuscar(request.GET or None)
    resultados = Post.publico.none()
    query = ''
    buscar_en = 'titulo'

    if form.is_valid():
        query = form.cleaned_data.get('query', '').strip()
        buscar_en = form.cleaned_data.get('buscar_en') or 'titulo'

        if query:
            base_qs = Post.publico.select_related('autor', 'categoria').prefetch_related('tags')

            if buscar_en == 'autor':
                resultados = base_qs.filter(
                    Q(autor__username__icontains=query) |
                    Q(autor__first_name__icontains=query) |
                    Q(autor__last_name__icontains=query)
                )
            elif buscar_en == 'contenido':
                # Busca en el contenido completo y también en el resumen generado por Gemini AI
                resultados = base_qs.filter(
                    Q(contenido__icontains=query) |
                    Q(resumen_ia__icontains=query) |
                    Q(descripcion__icontains=query)
                )
            else:  # Por defecto: 'titulo'
                resultados = base_qs.filter(
                    Q(titulo__icontains=query) |
                    Q(tags__name__icontains=query)
                ).distinct()

    paginator = Paginator(resultados, 6)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    return render(request, 'blog/buscar.html', {
        'form': form,
        'query': query,
        'buscar_en': buscar_en,
        'posts': posts,
        'total_resultados': resultados.count() if query else 0,
    })


class ContactView(FormView):
    template_name = "blog/contacto.html"
    form_class = ContactForm
    success_url = reverse_lazy('blog:index')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Gracias. Estaremos en contacto pronto.")
        return super().form_valid(form)
