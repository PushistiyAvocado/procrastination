from django.test import TestCase


class HomepageTests(TestCase):
    def test_homepage_uses_the_approved_section_headings(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        for heading in (
            "Хватит откладывать. Давайте начнём вместе.",
            "Не просто присутствовать, а двигаться к результату.",
            "Выберите подходящий формат",
            "Понять, что происходит",
            "Как мы работаем",
        ):
            with self.subTest(heading=heading):
                self.assertContains(response, heading)

    def test_homepage_shows_three_knowledge_previews_and_local_images(self):
        response = self.client.get("/")

        self.assertContains(response, "Что такое прокрастинация и почему это не лень")
        self.assertContains(response, "Помодоро и мягкие интервалы: ритм, в котором не хочется сбежать")
        self.assertContains(response, "Как выстроить день без насилия над собой")
        self.assertContains(response, "images/home-workspace.jpg")
        self.assertContains(response, "images/online-work.jpg")
        self.assertContains(response, "images/individual-work.jpg")
        self.assertEqual(response.content.count(b'class="knowledge-card"'), 3)

    def test_homepage_does_not_show_the_removed_start_prompt_or_problem_picker(self):
        response = self.client.get("/")

        self.assertNotContains(response, "Попробуйте начать прямо сейчас")
        self.assertNotContains(response, "Выберите, что сейчас мешает")
