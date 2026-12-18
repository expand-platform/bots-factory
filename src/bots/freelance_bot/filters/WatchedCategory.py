from dataclasses import dataclass


@dataclass(frozen=True)
class WatchedSkill:
    id: int
    name: str


@dataclass(frozen=True)
class WatchedCategory:
    """FreelanceHunt skill group we care about, with nested skills."""

    id: int
    name: str
    skills: tuple[WatchedSkill, ...]


PROGRAMMING = WatchedCategory(
    id=1,
    name="Программирование",
    skills=(
        WatchedSkill(175, "AI и машинное обучение"),
        WatchedSkill(185, "AR и VR разработка"),
        WatchedSkill(199, "BI и аналитика данных"),
        WatchedSkill(2, "C и C++"),
        WatchedSkill(24, "C#"),
        WatchedSkill(78, "CMS"),
        WatchedSkill(124, "HTML и CSS верстка"),
        WatchedSkill(13, "Java"),
        WatchedSkill(28, "Javascript и Typescript"),
        WatchedSkill(1, "PHP"),
        WatchedSkill(22, "Python"),
        WatchedSkill(86, "Базы данных и SQL"),
        WatchedSkill(99, "Веб-программирование"),
        WatchedSkill(176, "Встраиваемые системы и микроконтроллеры"),
        WatchedSkill(103, "Десктопные приложения"),
        WatchedSkill(182, "Криптовалюта и blockchain"),
        WatchedSkill(169, "Парсинг данных"),
        WatchedSkill(180, "Разработка ботов"),
        WatchedSkill(88, "Разработка игр"),
        WatchedSkill(57, "Тестирование и QA"),
    ),
)

TEXTS = WatchedCategory(
    id=7,
    name="Работа с текстами",
    skills=(
        WatchedSkill(197, "AI обработка текстов"),
        WatchedSkill(76, "Копирайтинг"),
        WatchedSkill(38, "Написание статей"),
        WatchedSkill(163, "Написание сценария"),
        WatchedSkill(123, "Нейминг и слоганы"),
        WatchedSkill(138, "Публикация объявлений"),
        WatchedSkill(168, "Редактура и корректура текстов"),
        WatchedSkill(125, "Рерайтинг"),
        WatchedSkill(140, "Стихи, песни, проза"),
        WatchedSkill(97, "Техническая документация"),
    ),
)

SERVICES = WatchedCategory(
    id=6,
    name="Услуги",
    skills=(
        WatchedSkill(189, "Автоматизация управления предприятием"),
        WatchedSkill(129, "Интеграция платежных систем"),
        WatchedSkill(68, "Интернет-магазины и электронная коммерция"),
        WatchedSkill(65, "Кибербезопасность и защита данных"),
        WatchedSkill(190, "Консультирование по AI"),
        WatchedSkill(104, "Контент-менеджер"),
        WatchedSkill(178, "Обработка данных"),
        WatchedSkill(95, "Обучение"),
        WatchedSkill(170, "Поиск и сбор информации"),
        WatchedSkill(171, "Работа с клиентами"),
        WatchedSkill(96, "Создание сайта под ключ"),
        WatchedSkill(45, "Сопровождение сайтов"),
    ),
)

WATCHED_CATEGORIES: tuple[WatchedCategory, ...] = (PROGRAMMING, TEXTS, SERVICES)
