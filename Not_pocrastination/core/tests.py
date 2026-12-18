from django.test import TestCase
from django.urls import reverse

from .content import FEATURED_ARTICLE_SLUGS
from .models import SiteRequest


class SitePageTests(TestCase):
    def test_homepage_sections_have_the_approved_text_and_destinations(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [article['slug'] for article in response.context['featured_articles']],
            [
                'chto-takoe-prokrastinatsiya',
                'pomodoro-myagkie-intervaly',
                'den-bez-nasiliya',
            ],
        )
        for slug in (
            'chto-takoe-prokrastinatsiya',
            'pomodoro-myagkie-intervaly',
            'den-bez-nasiliya',
        ):
            with self.subTest(article=slug):
                self.assertContains(
                    response,
                    f'href="{reverse("article_detail", args=(slug,))}"',
                )
        self.assertEqual(
            [item['url_name'] for item in response.context['homepage_formats']],
            ['individual_work', 'seminars', 'field_specialist'],
        )
        self.assertEqual(
            {
                item['url_name']: item['image']
                for item in response.context['homepage_formats']
            },
            {
                'individual_work': 'images/home-workspace.jpg',
                'seminars': 'images/online-work.jpg',
                'field_specialist': 'images/individual-work.jpg',
            },
        )

        self.assertContains(
            response,
            'Помогаем приступить к тому, что уже давно хочется закончить — '
            'через совместную работу, поддержку куратора и понятные небольшие шаги.',
        )
        self.assertContains(response, 'Хорошее начало тоже.')
        self.assertContains(
            response,
            f'<a class="button button-primary" href="{reverse("online_work")}">Начать вместе</a>',
        )
        self.assertContains(
            response,
            f'<a class="text-link" href="{reverse("formats")}">Выбрать формат',
        )
        self.assertContains(response, 'images/home-workspace.jpg')
        self.assertContains(response, 'images/online-work-support.png')
        self.assertEqual(response.content.count(b'<article class="format-card"'), 3)
        for route_name in ('individual_work', 'seminars', 'field_specialist'):
            with self.subTest(format=route_name):
                self.assertContains(response, f'href="{reverse(route_name)}"')

        for label in ('Разобраться', 'Начать', 'Получить помощь', 'Продвинуться'):
            with self.subTest(online_point=label):
                self.assertContains(response, f'<h3>{label}</h3>')

        for icon in ('calm.svg', 'steps.svg', 'steady-growth.svg', 'conversation.svg'):
            with self.subTest(icon=icon):
                self.assertContains(response, f'images/icons/{icon}')

        for principle in (
            'Не заставляем, не стыдим и не требуем оправдываться за невыполненные планы.',
            'Не обязательно решить всё сразу. Иногда достаточно немного продвинуться.',
            'Важны не соревнование и количество выполненных дел, а движение к собственным целям.',
            'У каждого свои обстоятельства, возможности и темп.',
        ):
            with self.subTest(principle=principle):
                self.assertContains(response, principle)

        self.assertContains(response, 'Можно начать с того формата, который подходит вам сейчас.')
        self.assertContains(
            response,
            f'<a class="button button-dark" href="{reverse("application")}">Оставить заявку</a>',
        )
        self.assertContains(response, 'aria-label="Дополнительная навигация"')

    def test_formats_catalog_keeps_joint_work_and_online_work_page_image(self):
        formats_response = self.client.get(reverse('formats'))
        online_response = self.client.get(reverse('online_work'))

        self.assertEqual(formats_response.status_code, 200)
        self.assertIn(
            'online_work',
            [item['url_name'] for item in formats_response.context['formats']],
        )
        catalog_formats = {
            item['url_name']: item.get('image')
            for item in formats_response.context['formats']
        }
        self.assertEqual(
            catalog_formats['individual_work'],
            'images/individual-work.jpg',
        )
        self.assertIsNone(catalog_formats['seminars'])
        self.assertIsNone(catalog_formats['field_specialist'])
        self.assertContains(formats_response, 'Совместная работа онлайн')
        self.assertContains(
            formats_response,
            f'href="{reverse("online_work")}"',
        )
        self.assertEqual(online_response.status_code, 200)
        self.assertContains(online_response, 'images/online-work.jpg')
        self.assertContains(online_response, 'Не нужно справляться в одиночку.')
        self.assertContains(
            online_response,
            'Вы работаете над своим делом в тихой онлайн-комнате',
        )
        self.assertContains(online_response, 'Как проходит встреча')
        self.assertContains(online_response, 'Куратор — поддержка, а не контроль')
        self.assertContains(online_response, 'Что взять с собой')
        self.assertContains(
            online_response,
            f'href="{reverse("application")}?service=online"',
        )

    def test_homepage_keeps_the_featured_article_data(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(
            [article['slug'] for article in response.context['featured_articles']],
            list(FEATURED_ARTICLE_SLUGS),
        )
        self.assertContains(response, '4 минуты')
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
