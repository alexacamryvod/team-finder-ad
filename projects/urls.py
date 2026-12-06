from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.project_list, name="list"),
    path("list/", views.project_list, name="list_page"),
    path("favorites/", views.favorite_projects, name="favorites"),
    path("create-project/", views.project_create, name="create"),
    path("<int:project_id>/", views.project_detail, name="detail"),
    path("<int:project_id>/edit/", views.project_edit, name="edit"),
    path("<int:project_id>/toggle-favorite/", views.toggle_favorite, name="toggle_favorite"),
    path(
        "<int:project_id>/toggle-participate/",
        views.toggle_participation,
        name="toggle_participation",
    ),
    path("<int:project_id>/complete/", views.complete_project, name="complete"),
]
