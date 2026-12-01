import os
from io import BytesIO
from PIL import Image
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage


class OptimizedImageStorage(FileSystemStorage):
    def _save(self, name, content):
        # Verificamos si el archivo subido es una imagen
        ext = os.path.splitext(name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.webp']:
            try:
                img = Image.open(content)

                # Convertir a RGB si tiene transparencia (ej. PNG) para evitar errores al guardar
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')

                # 1. Redimensionar si supera los 1200px de ancho manteniendo la proporción
                max_width = 1200
                if img.width > max_width:
                    ratio = max_width / float(img.width)
                    new_height = int(float(img.height) * ratio)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

                # 2. Guardar en memoria comprimido en formato WebP
                buffer = BytesIO()
                img.save(buffer, format='WEBP', quality=82, optimize=True)

                # Cambiar la extensión del nombre de archivo a .webp
                base_name = os.path.splitext(name)[0]
                name = f"{base_name}.webp"

                # Reemplazar el contenido original por el optimizado
                content = ContentFile(buffer.getvalue())
            except Exception as e:
                # Si ocurre algún error leyendo la imagen, se guarda el archivo original sin romper la subida
                print(f"Error optimizando imagen: {e}")

        return super()._save(name, content)
