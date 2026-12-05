from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import ensure_csrf_cookie
from .forms import RegisterForm, LoginForm, ProfileForm, ProjectForm, ChangePasswordForm
from .models import User, Project, Skill

def home(request):
    return redirect("project_list")

def project_list(request):
    qs = Project.objects.select_related("owner").prefetch_related("skills", "participants")
    skill = request.GET.get("skill", "").strip()
    if skill:
        qs = qs.filter(skills__name=skill)
    paginator = Paginator(qs.distinct(), 12)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "projects/project_list.html", {
        "projects": page, "all_skills": Skill.objects.all(), "active_skill": skill,
    })

def user_list(request):
    qs = User.objects.prefetch_related("skills")
    skill = request.GET.get("skill", "").strip()
    if skill:
        qs = qs.filter(skills__name=skill)
    page = Paginator(qs.distinct(), 12).get_page(request.GET.get("page"))
    return render(request, "users/participants.html", {
        "participants": page, "all_skills": Skill.objects.all(), "active_skill": skill,
    })

def user_detail(request, user_id):
    profile = get_object_or_404(User.objects.prefetch_related("skills", "owned_projects"), pk=user_id)
    return render(request, "users/user_detail.html", {"profile": profile})

@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Профиль обновлён.")
        return redirect("user_detail", user_id=request.user.pk)
    return render(request, "users/edit_profile.html", {"form": form})

def register(request):
    if request.user.is_authenticated:
        return redirect("project_list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Аккаунт создан. Теперь войдите.")
        return redirect("login")
    return render(request, "users/register.html", {"form": form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect("project_list")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.user)
        return redirect(request.GET.get("next") or "project_list")
    return render(request, "users/login.html", {"form": form})

@login_required
def user_logout(request):
    logout(request)
    return redirect("project_list")

@login_required
def change_password(request):
    form = ChangePasswordForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        request.user.set_password(form.cleaned_data["new_password1"])
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, "Пароль изменён.")
        return redirect("user_detail", user_id=request.user.pk)
    return render(request, "users/change_password.html", {"form": form})

def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants", "skills"),
        pk=project_id
    )
    return render(request, "projects/project_detail.html", {"project": project})

@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
        return redirect("project_detail", project_id=project.pk)
    return render(request, "projects/project_form.html", {"form": form, "is_edit": False})

@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return HttpResponseForbidden("Редактировать проект может только его автор.")
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("project_detail", project_id=project.pk)
    return render(request, "projects/project_form.html", {"form": form, "is_edit": True, "project": project})

@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return JsonResponse({"error": "forbidden"}, status=403)
    if project.status != "open":
        return JsonResponse({"error": "already_closed"}, status=400)
    project.status = "closed"
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": "closed"})

@login_required
@require_POST
def toggle_participate(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id == request.user.id:
        return JsonResponse({"error": "owner_is_already_member"}, status=400)
    if project.status != "open":
        return JsonResponse({"error": "project_closed"}, status=400)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        participating = False
    else:
        project.participants.add(request.user)
        participating = True
    return JsonResponse({"status": "ok", "participating": participating})

@login_required
@require_GET
def skill_suggestions(request):
    query = request.GET.get("q", "").strip()
    skills = Skill.objects.filter(name__istartswith=query).order_by("name").values("id", "name")[:10]
    return JsonResponse(list(skills), safe=False)

@login_required
@require_POST
def add_user_skill(request, user_id):
    if request.user.pk != user_id:
        return JsonResponse({"error": "forbidden"}, status=403)
    skill, created = _get_or_create_skill(request)
    if skill is None:
        return JsonResponse({"error": "Передайте skill_id или name."}, status=400)
    _, added = request.user.skills.get_or_create(pk=skill.pk)
    return JsonResponse({"skill_id": skill.pk, "created": created, "added": added, "name": skill.name})

@login_required
@require_POST
def remove_user_skill(request, user_id, skill_id):
    if request.user.pk != user_id:
        return JsonResponse({"error": "forbidden"}, status=403)
    skill = get_object_or_404(Skill, pk=skill_id)
    if not request.user.skills.filter(pk=skill.pk).exists():
        return JsonResponse({"error": "skill_not_assigned"}, status=404)
    request.user.skills.remove(skill)
    return JsonResponse({"status": "ok", "removed": skill.pk})

def _get_or_create_skill(request):
    skill_id = request.POST.get("skill_id")
    name = request.POST.get("name", "").strip()
    if skill_id:
        return get_object_or_404(Skill, pk=skill_id), False
    if name:
        skill, created = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
        return skill, created
    return None, False
