from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from team_finder.pagination import paginate_queryset

from .forms import EmailLoginForm, ProfileForm, RegistrationForm
from .models import User


@require_http_methods(["GET", "POST"])
def register(request):
    form = RegistrationForm(request.POST or None)

    if not form.is_valid():
        return render(request, "users/register.html", {"form": form})

    form.save()
    messages.success(request, "Аккаунт создан. Теперь войдите в систему.")
    return redirect("users:login")


@require_http_methods(["GET", "POST"])
def user_login(request):
    form = EmailLoginForm(request, request.POST or None)

    if not form.is_valid():
        return render(request, "users/login.html", {"form": form})

    login(request, form.user)
    return redirect(request.GET.get("next") or "projects:list")


@login_required
def user_logout(request):
    logout(request)
    return redirect("projects:list")


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )

    if not form.is_valid():
        return render(
            request,
            "users/edit_profile.html",
            {"form": form, "user": request.user},
        )

    form.save()
    messages.success(request, "Профиль сохранён.")
    return redirect("users:detail", user_id=request.user.id)


class ChangePasswordView(PasswordChangeView):
    form_class = PasswordChangeForm
    template_name = "users/change_password.html"
    success_url = reverse_lazy("users:password_changed")

    def form_valid(self, form):
        messages.success(self.request, "Пароль изменён.")
        return super().form_valid(form)


@login_required
def password_changed(request):
    return redirect("users:detail", user_id=request.user.id)


def user_detail(request, user_id):
    profile = get_object_or_404(User, id=user_id)
    return render(request, "users/user-details.html", {"user": profile})


def user_list(request):
    users = User.objects.all()
    active_filter = request.GET.get("filter", "")
    current = request.user

    if current.is_authenticated:
        if active_filter == "owners-of-favorite-projects":
            users = users.filter(owned_projects__interested_users=current)
        elif active_filter == "owners-of-participating-projects":
            users = users.filter(owned_projects__participants=current)
        elif active_filter == "interested-in-my-projects":
            users = users.filter(favorites__owner=current)
        elif active_filter == "participants-of-my-projects":
            users = users.filter(participated_projects__owner=current)

    users = users.distinct()
    page_obj = paginate_queryset(request, users)

    query = request.GET.copy()
    query.pop("page", None)
    query_prefix = f"{query.urlencode()}&" if query else ""

    return render(
        request,
        "users/participants.html",
        {
            "page_obj": page_obj,
            "participants": page_obj.object_list,
            "active_filter": active_filter,
            "query_prefix": query_prefix,
        },
    )
