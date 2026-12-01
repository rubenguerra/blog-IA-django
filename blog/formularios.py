from django import forms
from .models import Contacto, Comentario, Suscriptores

# Estilos reutilizables para mantener el código limpio y fácil de ajustar
ESTILO_INPUT = {
    'style': 'width: 100%; font-size: 90%; padding: 6px;',
}

ESTILO_TEXTAREA = {
    'rows': 5,
    'style': 'width: 100%; min-height: 5rem; max-height: 12rem; font-size: 90%; padding: 6px;',
}


class SuscriptoresForm(forms.ModelForm):
    correo = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'placeholder': 'Tu correo electrónico...',
            'aria-label': 'Correo electrónico para newsletter',
        }),
        error_messages={
            'unique': 'Este correo electrónico ya está suscrito a nuestro boletín.',
            'invalid': 'Por favor, ingresa una dirección de correo válida.',
        }
    )

    class Meta:
        model = Suscriptores
        fields = ('correo',)

    def clean_correo(self):
        return self.cleaned_data['correo'].strip().lower()


class FormBuscar(forms.Form):
    query = forms.CharField(
        required=False,
        min_length=3,
        widget=forms.TextInput(attrs={
            'placeholder': 'Buscar artículos sobre IA...',
        })
    )
    buscar_en = forms.ChoiceField(
        required=False,
        choices=(
            ('titulo', 'Título'),
            ('contenido', 'Contenido'),
            ('autor', 'Autor'),
        )
    )


class ComentarioForm(forms.ModelForm):
    nombre = forms.CharField(
        max_length=80,
        widget=forms.TextInput(attrs={
            'placeholder': 'Tu nombre',
            **ESTILO_INPUT,
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Tu correo electrónico',
            **ESTILO_INPUT,
        })
    )
    contenido = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Escribe tu comentario o duda sobre el artículo...',
            **ESTILO_TEXTAREA,
        })
    )

    class Meta:
        model = Comentario
        fields = ('nombre', 'email', 'contenido')


class EmailPostForm(forms.Form):
    """
    Formulario para compartir un artículo por correo electrónico.
    """
    nombre = forms.CharField(
        max_length=80,
        widget=forms.TextInput(attrs={
            'placeholder': 'Tu nombre',
            **ESTILO_INPUT,
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Tu correo electrónico',
            **ESTILO_INPUT,
        })
    )
    a = forms.EmailField(
        required=True,
        label='Para',
        widget=forms.EmailInput(attrs={
            'placeholder': 'Correo del destinatario',
            **ESTILO_INPUT,
        })
    )
    comentario = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'Añade una nota personal (opcional)...',
            **ESTILO_TEXTAREA,
        })
    )


class ContactForm(forms.ModelForm):
    """
    Formulario para los mensajes de contacto.
    """
    nombre = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': '* Nombre...',
        })
    )
    correo = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': '* Email...',
        })
    )
    asunto = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': '* Asunto...',
        })
    )
    mensaje = forms.CharField(
        max_length=1000,
        required=True,
        widget=forms.Textarea(attrs={
            'placeholder': '* Mensaje...',
            'rows': 7,
        })
    )

    class Meta:
        model = Contacto
        fields = ('nombre', 'correo', 'asunto', 'mensaje')
