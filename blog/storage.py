import os
from io import BytesIO
from PIL import Image
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from cloudinary_storage.storage import MediaCloudinaryStorage

# Usa Cloudinary si está configurada la variable en la nube; si no, usa almacenamiento local
BaseStorage = MediaCloudinaryStorage if os.getenv('CLOUDINARY_CLOUD_NAME') else FileSystemStorage


class OptimizedImageStorage(BaseStorage):
    def get_available_name(self, name, max_length=None):
        # Evita un bug de django-cloudinary-storage en Django 5/6 al comprobar nombres duplicados
        if os.getenv('CLOUDINARY_CLOUD_NAME'):
            return name
        return super().get_available_name(name, max_length=max_length)

    def _save(self, name, content):
        ext = os.path.splitext(name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.webp']:
            try:
                img = Image.open(content)

                # Convertir a RGB si tiene transparencia para evitar errores al guardar WebP
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')

                # Redimensionar si supera los 1200px de ancho manteniendo la proporción
                max_width = 1200
                if img.width > max_width:
                    ratio = max_width / float(img.width)
                    new_height = int(float(img.height) * ratio)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

                # Guardar en memoria comprimido en formato WebP
                buffer = BytesIO()
                img.save(buffer, format='WEBP', quality=82, optimize=True)

                # Cambiar la extensión del nombre de archivo a .webp
                base_name = os.path.splitext(name)[0]
                name = f"{base_name}.webp"

                # Asignar .name al ContentFile (necesario para que Cloudinary lo acepte)
                content = ContentFile(buffer.getvalue(), name=os.path.basename(name))
            except Exception as e:
                print(f"Error optimizando imagen: {e}")

        return super()._save(name, content)
