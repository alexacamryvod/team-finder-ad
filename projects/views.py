from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project
from team_finder.pagination import paginate_queryset


def project_list(request):
    projects = Project.objects.select_related("owner").prefetch_related(
        "participants", "interested_users"
    )
    page_obj = paginate_queryset(request, projects)
    query = request.GET.copy()
    query.pop("page", None)
    query_prefix = f"{query.urlencode()}&" if query else ""
    return render(request, "projects/project_list.html", {
        "projects": projects,
        "page_obj": page_obj,
        "query_prefix": query_prefix,
    })


def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    return render(
        request,
        "projects/project-details.html",
        {"project": project},
    )


@login_required
def favorite_projects(request):
    projects = Project.objects.filter(
        interested_users=request.user
    ).select_related("owner")
    return render(request, "projects/favorite_projects.html", {"projects": projects})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)

    if not form.is_valid():
        return render(
            request,
            "projects/create-project.html",
            {"form": form, "is_edit": False},
        )

    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)

    return redirect("projects:detail", project_id=project.id)


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner != request.user:
        return redirect("projects:detail", project_id=project.id)

    form = ProjectForm(request.POST or None, instance=project)

    if not form.is_valid():
        return render(
            request,
            "projects/create-project.html",
            {"form": form, "is_edit": True, "project": project},
        )

    form.save()
    return redirect("projects:detail", project_id=project.id)


@login_required
@require_POST
def toggle_favorite(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    is_favorite = project.interested_users.filter(id=request.user.id).exists()

    if is_favorite:
        project.interested_users.remove(request.user)
    else:
        project.interested_users.add(request.user)

    return JsonResponse({"status": "ok", "favorited": not is_favorite})


@login_required
@require_POST
def toggle_participation(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner == request.user:
        return JsonResponse(
            {"status": "error", "message": "Нельзя присоединиться к собственному проекту."},
            status=HTTPStatus.BAD_REQUEST,
        )

    if project.status != Project.Status.OPEN:
        return JsonResponse(
            {"status": "error", "message": "Проект уже закрыт."},
            status=HTTPStatus.BAD_REQUEST,
        )

    is_participant = project.participants.filter(id=request.user.id).exists()

    if is_participant:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)

    return JsonResponse({"status": "ok", "participant": not is_participant})


@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner != request.user or project.status != Project.Status.OPEN:
        return JsonResponse(
            {"status": "error"},
            status=HTTPStatus.FORBIDDEN,
        )

    project.status = Project.Status.CLOSED
    project.save(update_fields=["status", "updated_at"])

    return JsonResponse({"status": "ok", "project_status": project.status})
