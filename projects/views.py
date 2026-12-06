from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project


def project_list(request):
    projects = Project.objects.select_related("owner").prefetch_related(
        "participants", "interested_users"
    )
    page_obj = Paginator(projects, 12).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    query_prefix = f"{query.urlencode()}&" if query else ""
    return render(request, "projects/project_list.html", {
        "projects": projects,
        "page_obj": page_obj,
        "query_prefix": query_prefix,
    })


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related(
            "participants", "interested_users"
        ),
        pk=project_id,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def favorite_projects(request):
    projects = Project.objects.filter(interested_users=request.user).select_related("owner")
    return render(request, "projects/favorite_projects.html", {"projects": projects})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project_id=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": False})


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.pk and not request.user.is_staff:
        return redirect("projects:detail", project_id=project.pk)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("projects:detail", project_id=project.pk)
    return render(request, "projects/create-project.html", {
        "form": form,
        "is_edit": True,
        "project": project,
    })


@login_required
@require_POST
def toggle_favorite(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.interested_users.filter(pk=request.user.pk).exists():
        project.interested_users.remove(request.user)
        is_favorite = False
    else:
        project.interested_users.add(request.user)
        is_favorite = True
    return JsonResponse({"status": "ok", "favorited": is_favorite})


@login_required
@require_POST
def toggle_participation(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id == request.user.pk or project.status != Project.Status.OPEN:
        return JsonResponse({"status": "error"}, status=400)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        joined = False
    else:
        project.participants.add(request.user)
        joined = True
    return JsonResponse({"status": "ok", "participant": joined})


@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if (
        project.owner_id != request.user.pk and not request.user.is_staff
    ) or project.status != Project.Status.OPEN:
        return JsonResponse({"status": "error"}, status=403)
    project.status = Project.Status.CLOSED
    project.save(update_fields=["status", "updated_at"])
    return JsonResponse({"status": "ok", "project_status": project.status})
