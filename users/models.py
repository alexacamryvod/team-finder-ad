from io import BytesIO

from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.db import models
from django.utils.crypto import get_random_string
from PIL import Image, ImageDraw, ImageFont

from .constants import (
    AVATAR_FILENAME_LENGTH,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
)


class User(AbstractUser):
    username = None
    email = models.EmailField("Электронная почта", unique=True)
    name = models.CharField("Имя", max_length=USER_NAME_MAX_LENGTH)
    surname = models.CharField("Фамилия", max_length=USER_SURNAME_MAX_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    about = models.CharField(
        "О себе",
        max_length=USER_ABOUT_MAX_LENGTH,
        blank=True,
    )
    phone = models.CharField(
        "Телефон",
        max_length=USER_PHONE_MAX_LENGTH,
        blank=True,
        null=True,
        unique=True,
    )
    github_url = models.URLField("GitHub", blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        ordering = ["-date_joined"]
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:
            image = Image.new(
                "RGB",
                (AVATAR_SIZE, AVATAR_SIZE),
                "#d9e2ec",
            )
            draw = ImageDraw.Draw(image)
            letter = self.name[0].upper()

            try:
                font = ImageFont.truetype(
                    "DejaVuSans.ttf",
                    AVATAR_FONT_SIZE,
                )
            except OSError:
                font = ImageFont.load_default()

            bounds = draw.textbbox((0, 0), letter, font=font)
            position = (
                (AVATAR_SIZE - (bounds[2] - bounds[0])) / 2,
                (AVATAR_SIZE - (bounds[3] - bounds[1])) / 2 - bounds[1],
            )
            draw.text(position, letter, fill="#334155", font=font)

            buffer = BytesIO()
            image.save(buffer, format="PNG")
            self.avatar.save(
                f"{get_random_string(AVATAR_FILENAME_LENGTH)}.png",
                ContentFile(buffer.getvalue()),
                save=False,
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.surname} <{self.email}>"
