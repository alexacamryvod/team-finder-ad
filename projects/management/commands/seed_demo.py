from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from projects.models import Project


class Command(BaseCommand):
    help = "Создаёт локальных демонстрационных пользователей и проекты."

    def handle(self, *args, **options):
        user_model = get_user_model()
        demo_users = [
            {
                "email": "demo.alex@example.test",
                "name": "Алексей",
                "surname": "Разработчик",
            },
            {
                "email": "demo.maria@example.test",
                "name": "Мария",
                "surname": "Дизайнер",
            },
            {
                "email": "demo.ivan@example.test",
                "name": "Иван",
                "surname": "Аналитик",
            },
        ]

        for index, details in enumerate(demo_users, start=1):
            user, created = user_model.objects.get_or_create(
                email=details["email"],
                defaults={
                    "name": details["name"],
                    "surname": details["surname"],
                },
            )
            if created:
                user.set_password("TeamFinderDemo2026!")
                user.save(update_fields=["password"])
            project, _ = Project.objects.get_or_create(
                owner=user,
                name=f"Демонстрационный проект {index}",
                defaults={
                    "description": (
                        "Пример проекта для проверки карточек, профиля и участия "
                        "в команде."
                    ),
                    "status": Project.Status.OPEN,
                },
            )
            project.participants.add(user)

        self.stdout.write(self.style.SUCCESS("Демо-пользователи и проекты готовы."))
