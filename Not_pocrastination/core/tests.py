from django.test import TestCase
from django.urls import reverse

from .content import FEATURED_ARTICLE_SLUGS
from .models import SiteRequest


class SitePageTests(TestCase):
    def test_homepage_shows_featured_articles_without_distractions(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [article['slug'] for article in response.context['featured_articles']],
            list(FEATURED_ARTICLE_SLUGS),
        )
        self.assertContains(response, '4 минуты')
        self.assertContains(response, 'Хватит откладывать. Давайте начнём вместе.')
        self.assertNotContains(response, 'Выберите, что сейчас мешает')
        self.assertNotContains(response, 'focus-duration')

    def test_primary_pages_render_with_breadcrumbs(self):
        page_names = (
            'formats',
            'online_work',
            'individual_work',
            'seminars',
            'field_specialist',
            'knowledge',
            'blog',
            'about',
            'contacts',
            'application',
            'privacy',
        )

        for page_name in page_names:
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'aria-label="Хлебные крошки"')

    def test_navigation_expands_and_marks_the_current_page(self):
        response = self.client.get(reverse('online_work'))

        self.assertContains(response, '<details class="nav-group is-current" open>')
        self.assertContains(
            response,
            'href="/online-work/" aria-current="page"',
        )

    def test_knowledge_search_and_category_filter(self):
        search_response = self.client.get(
            reverse('knowledge'),
            {'q': 'Помодоро'},
        )
        category_response = self.client.get(
            reverse('knowledge'),
            {'category': 'Практики'},
        )

        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(len(search_response.context['articles']), 1)
        self.assertEqual(category_response.status_code, 200)
        self.assertTrue(category_response.context['articles'])
        self.assertTrue(all(
            article['category'] == 'Практики'
            for article in category_response.context['articles']
        ))

    def test_article_detail_has_related_links_and_unknown_slug_is_404(self):
        response = self.client.get(
            reverse('article_detail', args=('chto-takoe-prokrastinatsiya',))
        )
        unknown_response = self.client.get(
            reverse('article_detail', args=('missing-article',))
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['related_articles'])
        self.assertContains(response, 'Сформулировать один видимый шаг')
        self.assertNotContains(response, "('heading'")
        self.assertEqual(unknown_response.status_code, 404)


class SiteRequestTests(TestCase):
    def setUp(self):
        self.form_data = {
            'full_name': 'Алексей',
            'email': 'alex@example.com',
            'service': SiteRequest.Service.ONLINE,
            'message': 'Хочу узнать о формате.',
            'privacy_consent': 'on',
        }

    def test_application_prefills_requested_service(self):
        response = self.client.get(
            reverse('application'),
            {'service': SiteRequest.Service.ONLINE},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['form']['service'].value(),
            SiteRequest.Service.ONLINE,
        )

    def test_valid_contact_submission_is_saved(self):
        response = self.client.post(
            reverse('contacts'),
            {**self.form_data, 'service': SiteRequest.Service.GENERAL},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(SiteRequest.objects.count(), 1)
        self.assertContains(response, 'Обращение сохранено')
        self.assertContains(response, 'срок ответа пока не установлен')

    def test_missing_privacy_consent_does_not_save_submission(self):
        form_data = {**self.form_data}
        del form_data['privacy_consent']
        response = self.client.post(reverse('application'), form_data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(SiteRequest.objects.count(), 0)
        self.assertIn('privacy_consent', response.context['form'].errors)
