from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import MyModel, Profile, Post


class MyModelCRUDTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser', password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser', password='testpass123'
        )
        self.item = MyModel.objects.create(
            field_name='Test Item',
            description='Test description',
            is_active=True,
            created_by=self.user
        )
        self.list_url = reverse('myapp:my-list')
        self.detail_url = reverse('myapp:my-detail', args=[self.item.pk])
        self.create_url = reverse('myapp:my-create')
        self.update_url = reverse('myapp:my-update', args=[self.item.pk])
        self.delete_url = reverse('myapp:my-delete', args=[self.item.pk])


class ListViewTests(MyModelCRUDTests):

    def test_list_view_returns_200(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)

    def test_list_view_uses_correct_template(self):
        response = self.client.get(self.list_url)
        self.assertTemplateUsed(response, 'myapp/list.html')

    def test_list_view_shows_active_items_only(self):
        MyModel.objects.create(
            field_name='Inactive Item', is_active=False, created_by=self.user
        )
        response = self.client.get(self.list_url)
        self.assertContains(response, 'Test Item')
        self.assertNotContains(response, 'Inactive Item')

    def test_list_view_pagination(self):
        for i in range(15):
            MyModel.objects.create(
                field_name=f'Item {i}', is_active=True, created_by=self.user
            )
        response = self.client.get(self.list_url)
        self.assertTrue(response.context['is_paginated'])
        self.assertEqual(len(response.context['items']), 10)


class DetailViewTests(MyModelCRUDTests):

    def test_detail_view_returns_200(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)

    def test_detail_view_uses_correct_template(self):
        response = self.client.get(self.detail_url)
        self.assertTemplateUsed(response, 'myapp/detail.html')

    def test_detail_view_shows_correct_item(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.context['item'], self.item)
        self.assertContains(response, 'Test Item')

    def test_detail_view_404_for_nonexistent_item(self):
        url = reverse('myapp:my-detail', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class CreateViewTests(MyModelCRUDTests):

    def test_create_view_redirects_unauthenticated(self):
        response = self.client.get(self.create_url)
        self.assertRedirects(
            response, f'/accounts/login/?next={self.create_url}',
            fetch_redirect_response=False
        )

    def test_create_view_returns_200_for_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)

    def test_create_view_uses_correct_template(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.create_url)
        self.assertTemplateUsed(response, 'myapp/form.html')

    def test_create_view_creates_item(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(self.create_url, {
            'field_name': 'New Item',
            'description': 'New description',
            'is_active': True,
        })
        self.assertRedirects(response, self.list_url)
        self.assertTrue(MyModel.objects.filter(field_name='New Item').exists())

    def test_create_sets_created_by(self):
        self.client.login(username='testuser', password='testpass123')
        self.client.post(self.create_url, {
            'field_name': 'Owned Item',
            'description': '',
            'is_active': True,
        })
        item = MyModel.objects.get(field_name='Owned Item')
        self.assertEqual(item.created_by, self.user)

    def test_create_view_invalid_data_returns_form(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(self.create_url, {'field_name': ''})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'field_name', 'This field is required.')


class UpdateViewTests(MyModelCRUDTests):

    def test_update_view_redirects_unauthenticated(self):
        response = self.client.get(self.update_url)
        self.assertRedirects(
            response, f'/accounts/login/?next={self.update_url}',
            fetch_redirect_response=False
        )

    def test_update_view_returns_200_for_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.update_url)
        self.assertEqual(response.status_code, 200)

    def test_update_view_uses_correct_template(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.update_url)
        self.assertTemplateUsed(response, 'myapp/form.html')

    def test_update_view_updates_item(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(self.update_url, {
            'field_name': 'Updated Item',
            'description': 'Updated description',
            'is_active': True,
        })
        self.assertRedirects(response, self.list_url)
        self.item.refresh_from_db()
        self.assertEqual(self.item.field_name, 'Updated Item')

    def test_update_view_403_for_non_owner(self):
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.get(self.update_url)
        self.assertEqual(response.status_code, 404)

    def test_update_view_404_for_nonexistent_item(self):
        self.client.login(username='testuser', password='testpass123')
        url = reverse('myapp:my-update', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class DeleteViewTests(MyModelCRUDTests):

    def test_delete_view_redirects_unauthenticated(self):
        response = self.client.get(self.delete_url)
        self.assertRedirects(
            response, f'/accounts/login/?next={self.delete_url}',
            fetch_redirect_response=False
        )

    def test_delete_view_returns_200_for_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)

    def test_delete_view_uses_correct_template(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.delete_url)
        self.assertTemplateUsed(response, 'myapp/confirm_delete.html')

    def test_delete_view_deletes_item(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, self.list_url)
        self.assertFalse(MyModel.objects.filter(pk=self.item.pk).exists())

    def test_delete_view_403_for_non_owner(self):
        self.client.login(username='otheruser', password='testpass123')
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(MyModel.objects.filter(pk=self.item.pk).exists())

    def test_delete_view_404_for_nonexistent_item(self):
        self.client.login(username='testuser', password='testpass123')
        url = reverse('myapp:my-delete', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class PostAvatarIntegrationTests(TestCase):
    """Full integration of Post + Profile + the avatar partial."""

    def setUp(self):
        self.client = Client()
        self.list_url = reverse('myapp:post-list')

        # Author with a profile image -> <img> branch of the avatar partial.
        self.author_with_image = User.objects.create_user(
            username='logan', password='testpass123'
        )
        Profile.objects.create(
            user=self.author_with_image, image='profiles/logan.png'
        )
        self.post_with_image = Post.objects.create(
            author=self.author_with_image,
            title='First Post',
            content='Hello world',
        )

        # Author without an image -> fallback initial branch.
        self.author_no_image = User.objects.create_user(
            username='sam', password='testpass123'
        )
        Profile.objects.create(user=self.author_no_image)
        self.post_no_image = Post.objects.create(
            author=self.author_no_image,
            title='Second Post',
            content='No avatar',
        )

    def test_post_list_returns_200(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)

    def test_post_list_uses_expected_templates(self):
        response = self.client.get(self.list_url)
        self.assertTemplateUsed(response, 'myapp/post_list.html')
        self.assertTemplateUsed(response, 'myapp/_author_avatar.html')

    def test_avatar_renders_image_when_present(self):
        response = self.client.get(self.list_url)
        self.assertContains(response, 'src="/media/profiles/logan.png"')
        self.assertContains(response, "class='logo3'")

    def test_avatar_renders_fallback_initial_when_no_image(self):
        response = self.client.get(self.list_url)
        # 'sam' -> first initial 's' inside the fallback <div>.
        self.assertContains(response, 'padding-top: 25%">s</p>')

    def test_post_list_shows_all_posts(self):
        response = self.client.get(self.list_url)
        self.assertContains(response, 'First Post')
        self.assertContains(response, 'Second Post')
