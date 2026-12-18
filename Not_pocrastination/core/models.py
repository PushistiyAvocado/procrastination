from django.db import models


class SiteRequest(models.Model):
    class Service(models.TextChoices):
        ONLINE = 'online', 'Совместная работа онлайн'
        INDIVIDUAL = 'individual', 'Индивидуальная работа онлайн'
        SEMINAR = 'seminar', 'Семинары'
        FIELD = 'field', 'Выездной специалист'
        GENERAL = 'general', 'Общий вопрос'

    full_name = models.CharField('Имя', max_length=100)
    email = models.EmailField('Электронная почта')
    service = models.CharField('Тема обращения', max_length=20, choices=Service.choices)
    message = models.TextField('Комментарий', blank=True, max_length=2000)
    privacy_consent = models.BooleanField('Согласие на обработку данных')
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'Обращение'
        verbose_name_plural = 'Обращения'

    def __str__(self):
        return f'{self.full_name} — {self.get_service_display()}'
