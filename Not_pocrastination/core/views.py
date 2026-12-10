from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .content import ARTICLES, ARTICLE_CATEGORIES, FEATURED_ARTICLE_SLUGS
from .forms import SiteRequestForm
from .models import SiteRequest


FORMAT_CARDS = (
    {
        'title': 'Совместная работа онлайн',
        'description': 'Своя задача, общий рабочий ритм и возможность обратиться к куратору.',
        'image': 'images/online-work.jpg',
        'url_name': 'online_work',
    },
    {
        'title': 'Индивидуальная работа',
        'description': 'Спокойно разобрать ситуацию и выбрать подходящий следующий шаг.',
        'image': 'images/individual-work.jpg',
        'url_name': 'individual_work',
    },
    {
        'title': 'Семинары',
        'description': 'Практические темы о планировании, внимании и привычках.',
        'url_name': 'seminars',
    },
    {
        'title': 'Выездной специалист',
        'description': 'Возможность обсудить поддержку на месте; условия пока уточняются.',
        'url_name': 'field_specialist',
    },
)

HOMEPAGE_FORMAT_IMAGES = {
    'individual_work': {
        'image': 'images/online-work-support.png',
        'image_alt': 'Участница получает индивидуальную поддержку онлайн',
    },
    'seminars': {
        'image': 'images/online-work.jpg',
        'image_alt': 'Участники онлайн-встречи на экране ноутбука',
    },
    'field_specialist': {
        'image': 'images/individual-work.jpg',
        'image_alt': 'Два человека обсуждают задачу за столом',
    },
}

HOMEPAGE_FORMAT_COPY = {
    'individual_work': {
        'title': 'Персональная поддержка онлайн',
        'description': (
            'Индивидуальная работа онлайн со специалистом, который поможет '
            'приступить к важным делам, преодолеть затруднения и не потерять направление.'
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
        'breadcrumbs': _breadcrumbs(('Главная', 'home'), ('Форматы', None)),
    })


def online_work(request):
    return render(request, 'online_work.html', {
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Совместная работа онлайн', None),
        ),
    })


def individual_work(request):
    return render(request, 'individual_work.html', {
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('Форматы', 'formats'),
            ('Индивидуальная работа', None),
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
        'categories': ARTICLE_CATEGORIES,
        'selected_category': category,
        'query': query,
        'invalid_category': invalid_category,
        'breadcrumbs': _breadcrumbs(
            ('Главная', 'home'),
            ('База знаний', None),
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
