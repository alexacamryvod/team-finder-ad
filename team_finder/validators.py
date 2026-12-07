from urllib.parse import urlparse

from django.core.exceptions import ValidationError


def validate_github_url(value):
    value = value.strip()
    if value and urlparse(value).hostname not in {"github.com", "www.github.com"}:
        raise ValidationError("Укажите ссылку на github.com.")
    return value
