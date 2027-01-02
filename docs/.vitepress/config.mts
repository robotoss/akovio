import { defineConfig, type DefaultTheme } from 'vitepress'

type Lang = 'en' | 'ru'
type Page = [path: string, en: string, ru: string, children?: Page[]]
type Group = [en: string, ru: string, pages: Page[]]

// One structure for both languages: a page exists in both or in neither.
// Pages with children show them only when opened, so the menu stays short.
const sections: Record<string, Group[]> = {
  '/guide/': [
    ['About the app', 'О приложении', [
      ['/guide/', 'What is Akovio', 'Что такое Akovio'],
      ['/guide/how-it-works', 'How it works', 'Как это работает'],
      ['/guide/languages', 'Languages and accuracy', 'Языки и точность'],
      ['/guide/privacy', 'Privacy and history', 'Приватность и история'],
    ]],
    ['How to use it', 'Как пользоваться', [
      ['/guide/getting-started', 'First steps', 'Первые шаги'],
      ['/guide/live', 'Live translation', 'Живой перевод'],
      ['/guide/conversation', 'Conversation', 'Разговор вдвоём'],
    ]],
  ],
  '/dev/': [
    ['Start here', 'С чего начать', [
      ['/dev/', 'The system in one picture', 'Вся система на одной схеме'],
      ['/dev/stack', 'What we use and why', 'Что используем и почему'],
      ['/dev/workflow/', 'How to join in', 'Как подключиться'],
      ['/dev/glossary', 'Terms and numbers', 'Словарь терминов'],
    ]],
    ['How it is built', 'Как устроено', [
      ['/dev/architecture/', 'Parts of the system', 'Части системы'],
      ['/dev/architecture/data-flow', 'From speech to translation', 'Путь от речи до перевода'],
      ['/dev/architecture/uncertainty', 'When the app is unsure', 'Когда приложение не уверено'],
      ['/dev/architecture/session-lifecycle', 'Session and state', 'Сессия и состояние'],
      ['/dev/architecture/audio', 'Audio and background work', 'Звук и работа в фоне'],
      ['/dev/architecture/model-packs', 'Model packs and engines', 'Пакеты моделей и движки'],
      ['/dev/privacy/', 'Privacy and permissions', 'Приватность и разрешения'],
      ['/dev/design/', 'Screens', 'Экраны', [
        ['/dev/design/states', 'Flows and states', 'Сценарии и состояния экрана'],
        ['/dev/design/adaptive', 'Sizes and platforms', 'Размеры и платформы'],
      ]],
    ]],
    ['Why it is this way', 'Почему именно так', [
      ['/dev/research/experiments', 'Step 1: experiments', 'Шаг 1: эксперименты'],
      ['/dev/research/step-1-status', 'Step 1: what we picked', 'Шаг 1: что выбрали'],
      ['/dev/research/first-run', 'First results on a Mac', 'Первые результаты на Mac'],
      ['/dev/research/live-speech', 'First test on live speech', 'Первая проверка на живой речи'],
      ['/dev/research/noise', 'Street and noise', 'Улица и шум'],
      ['/dev/research/phone-test', 'Phone test', 'Тест на телефонах'],
      ['/dev/research/short-pieces', 'Cutting speech into pieces', 'Как резать речь на куски'],
      ['/dev/research/earlier-phrases', 'Do earlier phrases help?', 'Помогают ли прошлые фразы'],
      ['/dev/research/listen', 'Listen to the voices', 'Послушать голоса'],
      ['/dev/research/phone-models', 'Models for the phone', 'Модели для телефона'],
      ['/dev/research/ai-repair', 'Can AI fix misheard words?', 'Может ли ИИ исправить ослышки'],
      ['/dev/research/ai-repair-evidence', 'AI repair: all the numbers', 'ИИ-исправление: все цифры'],
      ['/dev/adr/', 'Architecture decisions', 'Архитектурные решения', [
        ['/dev/adr/0001-repository-layout', '0001 Repository layout', '0001 Структура репозитория'],
        ['/dev/adr/0002-hedged-output', '0002 Say it, but flag doubt', '0002 Говорим, но с оговоркой'],
        ['/dev/adr/0003-size-budget', '0003 Size limit', '0003 Лимит размера'],
        ['/dev/adr/0004-turn-based-conversation', '0004 Conversation in turns', '0004 Разговор по очереди'],
        ['/dev/adr/0005-honest-accuracy', '0005 No accuracy promises', '0005 Не обещаем точность без проверки'],
        ['/dev/adr/0006-shared-core', '0006 Shared core', '0006 Общее ядро'],
        ['/dev/adr/0007-clause-speech', '0007 Translate clause by clause', '0007 Переводим по частям фразы'],
        ['/dev/adr/0008-language-packs', '0008 Language packs', '0008 Языковые пакеты'],
        ['/dev/adr/0009-no-ai-repair', '0009 No AI correction layer', '0009 Без ИИ-слоя для исправлений'],
      ]],
      ['/dev/research/', 'Research', 'Исследования', [
        ['/dev/research/latency', 'Reducing delay', 'Как сократить задержку'],
        ['/dev/research/recognition', 'Recognition', 'Распознавание'],
        ['/dev/research/translation', 'Translation', 'Перевод'],
        ['/dev/research/voices-and-audio', 'Voices and audio', 'Голоса и звук'],
        ['/dev/research/translation-quality', 'Context and mixed languages', 'Контекст и смешанная речь'],
        ['/dev/research/conversation', 'Two-way conversation', 'Разговор вдвоём'],
        ['/dev/research/competitors', 'Competitors', 'Конкуренты'],
      ]],
    ]],
    ['Testing and release', 'Проверка и выпуск', [
      ['/dev/quality/', 'How we test', 'Как мы тестируем', [
        ['/dev/quality/benchmarks', 'Measurements and devices', 'Замеры и устройства'],
        ['/dev/quality/corpus', 'Test speech', 'Тестовая речь'],
        ['/dev/quality/ci', 'Automatic checks (CI)', 'Автоматические проверки (CI)'],
      ]],
      ['/dev/release/', 'Releasing to the stores', 'Выпуск в магазины'],
    ]],
  ],
  '/project/': [
    ['Project', 'Проект', [
      ['/project/', 'The project in a minute', 'Проект за минуту'],
      ['/project/roadmap', 'Roadmap and risks', 'План и риски'],
      ['/project/decisions', 'Decisions and questions', 'Решения и вопросы'],
      ['/project/backlog', 'Tasks and requirements', 'Задачи и требования'],
      ['/project/reports/step-0', 'Step 0 report', 'Отчёт: шаг 0'],
    ]],
  ],
}

const prefix = (l: Lang) => (l === 'ru' ? '/ru' : '')
const item = (l: Lang, [path, en, ru, children]: Page): DefaultTheme.SidebarItem => ({
  text: l === 'ru' ? ru : en,
  link: prefix(l) + path,
  ...(children && { collapsed: true, items: children.map((c) => item(l, c)) }),
})
const sidebar = (l: Lang) => Object.fromEntries(
  Object.entries(sections).map(([base, groups]) => [
    prefix(l) + base,
    groups.map(([en, ru, pages]) => ({ text: l === 'ru' ? ru : en, items: pages.map((p) => item(l, p)) })),
  ]),
)
const nav = (l: Lang) => (
  [['/guide/', 'For users', 'Пользователям'], ['/dev/', 'For developers', 'Разработчикам'], ['/project/', 'Project', 'Проект']] as Page[]
).map(([p, en, ru]) => ({ text: l === 'ru' ? ru : en, link: prefix(l) + p, activeMatch: `^${prefix(l)}${p}` }))

// GitHub Pages serves the site from /akovio/, a local run from /.
const base = process.env.DOCS_BASE ?? '/'

export default defineConfig({
  base,
  title: 'Akovio',
  description: 'Offline personal interpreter',
  cleanUrls: true,
  appearance: 'dark',
  head: [['link', { rel: 'icon', type: 'image/svg+xml', href: `${base}logo.svg` }]],
  lastUpdated: false,
  srcExclude: ['**/README.md'],
  markdown: {
    config(md) {
      const fence = md.renderer.rules.fence!
      md.renderer.rules.fence = (tokens, i, ...rest) => {
        const [kind, ...title] = tokens[i].info.trim().split(' ')
        if (kind !== 'mermaid') return fence(tokens, i, ...rest)
        const attr = (v: string) => encodeURIComponent(v).replace(/'/g, '%27')
        return `<Diagram code="${attr(tokens[i].content)}" title="${attr(title.join(' '))}" />`
      }
    },
  },
  locales: {
    root: { label: 'English', lang: 'en', themeConfig: { nav: nav('en'), sidebar: sidebar('en') } },
    ru: {
      label: 'Русский', lang: 'ru', description: 'Персональный офлайн-переводчик',
      themeConfig: {
        nav: nav('ru'), sidebar: sidebar('ru'),
        outline: { label: 'На этой странице' },
        docFooter: { prev: 'Назад', next: 'Дальше' },
        returnToTopLabel: 'Наверх', sidebarMenuLabel: 'Меню',
        darkModeSwitchLabel: 'Тема', langMenuLabel: 'Язык',
      },
    },
  },
  themeConfig: {
    logo: { src: '/logo.svg', alt: '' },
    search: {
      provider: 'local',
      options: { locales: { ru: { translations: {
        button: { buttonText: 'Поиск', buttonAriaLabel: 'Поиск' },
        modal: { noResultsText: 'Ничего не найдено', resetButtonTitle: 'Сбросить', footer: { selectText: 'выбрать', navigateText: 'перейти', closeText: 'закрыть' } },
      } } } },
    },
  },
})
