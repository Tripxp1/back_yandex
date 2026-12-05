from django.test import TestCase, Client
from django.urls import reverse
from .models import User, Project, Skill

class TeamFinderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("one@example.com", "Иван", "Иванов", "StrongPass123!")
        self.other = User.objects.create_user("two@example.com", "Анна", "Петрова", "StrongPass123!")
        self.client = Client()
    def test_registration_creates_user_and_avatar(self):
        response = self.client.post(reverse("register"), {
            "name": "Пётр", "surname": "Сидоров", "email": "p@example.com", "password": "StrongPass123!"
        })
        self.assertRedirects(response, reverse("login"))
        created = User.objects.get(email="p@example.com")
        self.assertTrue(created.avatar)
    def test_project_creation_adds_owner_as_participant(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("create_project"), {"name":"Мой проект", "description":"Описание", "status":"open"})
        project = Project.objects.get(name="Мой проект")
        self.assertRedirects(response, reverse("project_detail", args=[project.pk]))
        self.assertIn(self.user, project.participants.all())
    def test_skill_filter_for_users(self):
        skill = Skill.objects.create(name="Python")
        self.user.skills.add(skill)
        response = self.client.get(reverse("user_list"), {"skill":"Python"})
        self.assertContains(response, "Иван")
        self.assertNotContains(response, "Анна")
    def test_only_owner_can_edit_project(self):
        project = Project.objects.create(name="Test", owner=self.user)
        self.client.force_login(self.other)
        response = self.client.get(reverse("edit_project", args=[project.pk]))
        self.assertEqual(response.status_code, 403)
    def test_ajax_skill_add_and_remove(self):
        self.client.force_login(self.user)
        add = self.client.post(reverse("add_user_skill", args=[self.user.pk]), {"name":"Django"})
        self.assertEqual(add.status_code, 200)
        skill_id = add.json()["skill_id"]
        remove = self.client.post(reverse("remove_user_skill", args=[self.user.pk, skill_id]))
        self.assertEqual(remove.status_code, 200)
        self.assertFalse(self.user.skills.filter(pk=skill_id).exists())
