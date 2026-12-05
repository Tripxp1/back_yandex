from django.urls import path
from . import views

urlpatterns = [
    path("projects/list/", views.project_list, name="project_list"),
    path("projects/create-project/", views.create_project, name="create_project"),
    path("projects/<int:project_id>/", views.project_detail, name="project_detail"),
    path("projects/<int:project_id>/edit/", views.edit_project, name="edit_project"),
    path("projects/<int:project_id>/complete/", views.complete_project, name="complete_project"),
    path("projects/<int:project_id>/toggle-participate/", views.toggle_participate, name="toggle_participate"),
    path("users/list/", views.user_list, name="user_list"),
    path("users/register/", views.register, name="register"),
    path("users/login/", views.user_login, name="login"),
    path("users/logout/", views.user_logout, name="logout"),
    path("users/<int:user_id>/", views.user_detail, name="user_detail"),
    path("users/edit/", views.edit_profile, name="edit_profile"),
    path("users/change-password/", views.change_password, name="change_password"),
    path("users/skills/", views.skill_suggestions, name="skill_suggestions"),
    path("users/<int:user_id>/skills/add/", views.add_user_skill, name="add_user_skill"),
    path("users/<int:user_id>/skills/<int:skill_id>/remove/", views.remove_user_skill, name="remove_user_skill"),
]
