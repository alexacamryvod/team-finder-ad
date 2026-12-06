from io import BytesIO

from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.db import models
from django.utils.crypto import get_random_string
from PIL import Image, ImageDraw, ImageFont


class User(AbstractUser):
    username = None
    email = models.EmailField("Электронная почта", unique=True)
    name = models.CharField("Имя", max_length=124)
    surname = models.CharField("Фамилия", max_length=124)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    about = models.CharField("О себе", max_length=256, blank=True)
    phone = models.CharField(
        "Телефон", max_length=12, blank=True, null=True, unique=True
    )
    github_url = models.URLField("GitHub", blank=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:
            image = Image.new("RGB", (160, 160), "#d9e2ec")
            draw = ImageDraw.Draw(image)
            letter = self.name[0].upper()
            try:
                font = ImageFont.truetype("DejaVuSans.ttf", 88)
            except OSError:
                font = ImageFont.load_default()
            bounds = draw.textbbox((0, 0), letter, font=font)
            position = (
                (160 - (bounds[2] - bounds[0])) / 2,
                (160 - (bounds[3] - bounds[1])) / 2 - bounds[1],
            )
            draw.text(position, letter, fill="#334155", font=font)
            buffer = BytesIO()
            image.save(buffer, format="PNG")
            self.avatar.save(
                f"{get_random_string(12)}.png",
                ContentFile(buffer.getvalue()),
                save=False,
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.surname} <{self.email}>"
