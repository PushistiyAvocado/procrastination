from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .content import ARTICLES, ARTICLE_CATEGORIES, BLOG_POSTS, BOOKS, FEATURED_ARTICLE_SLUGS, RESEARCH
from .forms import SiteRequestForm
from .models import SiteRequest


FORMAT_CARDS = (
    {
        'title': 'Совместная работа онлайн',
        'description': (
            'Тихая онлайн-комната, общий ритм и куратор рядом. Если одному '
            'трудно начать и удержать фокус — это ваш формат.'
        ),
        'duration': '60–90 минут',
        'rhythm': '1–2 раза в неделю',
        'group': 'до 6 участников',
        'includes': (
            'Короткий круг в начале: с чем пришли и что планируете.',
            'Работа в общем ритме — с камерой или без.',
            'Куратор по очереди подключается и помогает вернуться к делу.',
        ),
        'image': 'images/online-work.jpg',
        'url_name': 'online_work',
        'badge': 'Первая встреча бесплатно',
    },
    {
        'title': 'Индивидуальная работа онлайн',
        'description': (
            'Всё внимание — на вашу задачу и ваш темп. Если нужно разобраться '
            'без группы и не потерять направление — выбирайте этот формат.'
        ),
        'duration': '50 минут',
        'rhythm': 'по договорённости',
        'group': 'один на один',
        'includes': (
            'Разбор ситуации: что именно не получается начать.',
            'Выбор приоритета и отказ от лишнего на эту неделю.',
            'План из нескольких конкретных действий и точка проверки.',
        ),
        'image': 'images/individual-work.jpg',
        'url_name': 'individual_work',
        'badge': 'Первая встреча бесплатно',
    },
    {
        'title': 'Семинары',
        'description': (
            'Практические встречи без лекций «на потом». Если хочется понять '
            'механизм и сразу попробовать инструменты — сюда.'
        ),
        'duration': '90 минут',
        'rhythm': 'по расписанию',
        'group': 'небольшая группа',
        'includes': (
            'Короткая теория — только то, что можно применить.',
            'Упражнения прямо на встрече.',
            'Разбор реальных ситуаций участников.',
        ),
        'image': 'images/AdobeStock_283135206.jpeg',
        'url_name': 'seminars',
    },
    {
        'title': 'Выездной специалист',
        'description': (
            'Поддержка там, где вы работаете. Если нужна помощь на месте — '
            'обсудим возможность и условия.'
        ),
        'duration': '2–3 часа',
        'rhythm': 'по договорённости',
        'group': 'индивидуально',
        'includes': (
            'Разговор о задаче и о том, что мешает именно здесь.',
            'Совместное планирование рабочего места и порядка действий.',
            'Первый шаг рядом и договорённость на следующую неделю.',
        ),
        'image': 'images/field-specialist.jpg',
        'url_name': 'field_specialist',
    },
)

FORMATS_FAQ = (
    {
        'question': 'Нужно ли приходить с готовым планом?',
        'answer': (
            'Нет. Достаточно знать, какое дело вы хотите сдвинуть. '
            'Разобраться с шагами можно на месте.'
        ),
    },
    {
        'question': 'Это психотерапия?',
        'answer': (
            'Нет. Мы предлагаем организационную поддержку: помочь начать, '
            'структурировать работу и не потерять ритм. Медицинскую и '
            'психотерапевтическую помощь мы не оказываем и не заменяем.'
        ),
    },
    {
        'question': 'Что делать, если я не смогу посетить встречу?',
        'answer': (
            'Достаточно предупредить заранее. Пропуск встречи — не повод '
            'для чувства вины и не повод бросать формат.'
        ),
    },
)

HOMEPAGE_FORMAT_IMAGES = {
    'individual_work': {
        'image': 'images/personal-support-online.jpg',
        'image_alt': 'Женщина на онлайн-встрече со специалистом смотрит на ноутбук и делает записи',
    },
    'seminars': {
        'image': 'images/AdobeStock_283135206.jpeg',
        'image_alt': 'Участники семинара за ноутбуком обсуждают задачу',
    },
    'field_specialist': {
        'image': 'images/field-specialist.jpg',
        'image_alt': 'Две женщины за столом обсуждают задачу и делают записи на доске',
    },
}

HOMEPAGE_FORMAT_COPY = {
    'individual_work': {
        'title': 'Индивидуальная работа онлайн',
        'description': (
            'Специалист рядом в онлайн-встрече: поможет приступить к важным делам, '
            'разобраться с затруднениями и не потерять направление.'
        ),
    },
    'field_specialist': {
        'description': (
            'Специалист приезжает к вам, чтобы помочь разобраться с задачами '
            'и приступить к работе непосредственно на месте.'
        ),
    },
}


def _breadcrumbs(*items):
    return [
        {'label': label, 'url': reverse(url_name)} if url_name else {'label': label}
        for label, url_name in items
    ]


def _format_card(url_name):
    return next(item for item in FORMAT_CARDS if item['url_name'] == url_name)


def home(request):
    articles_by_slug = {article['slug']: article for article in ARTICLES}
    featured_articles = [
        articles_by_slug[slug] for slug in FEATURED_ARTICLE_SLUGS
    ]
    homepage_formats = [
        {
            **item,
            **HOMEPAGE_FORMAT_COPY.get(item['url_name'], {}),
            **HOMEPAGE_FORMAT_IMAGES.get(item['url_name'], {}),
            'url': reverse(item['url_name']),
        }
        for item in FORMAT_CARDS
        if item['url_name'] != 'online_work'
    ]
    return render(request, 'index.html', {
        'featured_articles': featured_articles,
        'homepage_formats': homepage_formats,
    })


def formats(request):
    formats = [
        {**item, 'url': reverse(item['url_name'])}
        for item in FORMAT_CARDS
    ]
    return render(request, 'formats.html', {
        'formats': formats,
        'faq': FORMATS_FAQ,
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('Форматы', None)),
    })


def online_work(request):
    return render(request, 'online_work.html', {
        'format_card': _format_card('online_work'),
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Совместная работа онлайн', None),
        ),
    })


def individual_work(request):
    return render(request, 'individual_work.html', {
        'format_card': _format_card('individual_work'),
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Индивидуальная работа онлайн', None),
        ),
    })


def seminars(request):
    return render(request, 'seminars.html', {
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Семинары', None),
        ),
    })


def field_specialist(request):
    return render(request, 'field_specialist.html', {
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Выездной специалист', None),
        ),
    })


def knowledge(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    filtered_articles = list(ARTICLES)
    invalid_category = category and category not in ARTICLE_CATEGORIES

    if category in ARTICLE_CATEGORIES:
        filtered_articles = [
            article for article in filtered_articles
            if article['category'] == category
        ]
    elif invalid_category:
        filtered_articles = []

    if query:
        search_text = query.casefold()
        filtered_articles = [
            article for article in filtered_articles
            if search_text in ' '.join((
                article['title'],
                article['category'],
                article['excerpt'],
            )).casefold()
        ]

    return render(request, 'knowledge.html', {
        'articles': filtered_articles,
        'total_articles': len(ARTICLES),
        'books': BOOKS,
        'research': RESEARCH,
        'categories': ARTICLE_CATEGORIES,
        'selected_category': category,
        'query': query,
        'invalid_category': invalid_category,
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('База знаний', None),
        ),
    })


def book_detail(request, slug):
    book = next((item for item in BOOKS if item['slug'] == slug), None)
    if book is None:
        raise Http404('Книга не найдена')

    return render(request, 'book.html', {
        'book': book,
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('База знаний', 'knowledge'),
            (book['title'], None),
        ),
    })


def article_detail(request, slug):
    article = next((item for item in ARTICLES if item['slug'] == slug), None)
    if article is None:
        raise Http404('Статья не найдена')

    related_articles = [
        item for item in ARTICLES
        if item['slug'] != slug and item['category'] == article['category']
    ][:2]
    if len(related_articles) < 2:
        related_articles.extend([
            item for item in ARTICLES
            if item['slug'] != slug and item not in related_articles
        ][:2 - len(related_articles)])

    return render(request, 'article.html', {
        'article': article,
        'related_articles': related_articles,
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('База знаний', 'knowledge'),
            (article['title'], None),
        ),
    })


def blog(request):
    return render(request, 'blog.html', {
        'posts': BLOG_POSTS,
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('Блог', None)),
    })


def about(request):
    return render(request, 'about.html', {
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('О проекте', None)),
    })


def _request_form_page(request, *, service, template_name, title, intro, redirect_name, breadcrumbs):
    if request.method == 'POST':
        form = SiteRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Обращение сохранено. Автоматическое письмо не отправляется, '
                'срок ответа пока не установлен.',
            )
            return redirect(redirect_name)
    else:
        form = SiteRequestForm(initial={'service': service})

    return render(request, template_name, {
        'form': form,
        'form_title': title,
        'form_intro': intro,
        'breadcrumbs': breadcrumbs,
    })


def application(request):
    requested_service = request.GET.get('service', '')
    valid_services = {value for value, _label in SiteRequest.Service.choices}
    service = requested_service if requested_service in valid_services else SiteRequest.Service.GENERAL
    return _request_form_page(
        request,
        service=service,
        template_name='application.html',
        title='Оставить заявку',
        intro='Расскажите, какой формат вам интересен. Обращение сохранится на сайте; отправка письма и подтверждение времени пока не настроены.',
        redirect_name='application',
        breadcrumbs=_breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Заявка', None),
        ),
    )


def contacts(request):
    return _request_form_page(
        request,
        service=SiteRequest.Service.GENERAL,
        template_name='contacts.html',
        title='Контакты',
        intro='Публичные телефон, почта и социальные сети пока не указаны. Можно оставить сообщение через форму ниже.',
        redirect_name='contacts',
        breadcrumbs=_breadcrumbs(('Главная', 'home'), ('Контакты', None)),
    )


def privacy(request):
    return render(request, 'privacy.html', {
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('Обработка данных', None)),
    })


def pricing(request):
    return render(request, 'pricing.html', {
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('Стоимость и условия', None)),
    })
