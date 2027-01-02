# Исследования: что мы узнали

Это итоги чтения источников на шаге 0 и правила, по которым мы решаем, чему верить. Всё собрано **2027-01-01**. Сами мы начали измерять на [шаге 1](/ru/dev/research/experiments), вот [первые результаты](/ru/dev/research/first-run).

| Тема | Коротко |
|---|---|
| [Как сократить задержку](/ru/dev/research/latency) | Переводить по частям фразы, не дожидаясь конца предложения |
| [Распознавание](/ru/dev/research/recognition) | Первым проверяем TinyASR от Telegram, потом все остальные модели, которые помещаются в телефон |
| [Перевод](/ru/dev/research/translation) | Первым проверяем TinyTranslate, запасной — Firefox Translations; качество греческого неизвестно |
| [Голоса и звук](/ru/dev/research/voices-and-audio) | Одного хорошего голоса на три языка нет, поэтому у каждого языка свой |
| [Контекст и смешанная речь](/ru/dev/research/translation-quality) | Помнить 2–3 предыдущие фразы, исправлять только под строгой проверкой |
| [Разговор вдвоём](/ru/dev/research/conversation) | Говорить по очереди реально, одновременно — не доказано |
| [Конкуренты](/ru/dev/research/competitors) | Бесплатного приложения с теми же возможностями не нашли |

## Какие языки поддерживаем

| Этап | Языки |
|---|---|
| P0: эксперимент и первый сквозной MVP | английский (en), русский (ru), греческий (el) |
| P1: цель публичного релиза | P0 плюс es, it, fr, de, pt |
| Следующие кандидаты | турецкий (важен на Кипре), украинский |

Мы хотим поддержать все 56 направлений перевода между восемью языками, но не заявляем ни одного, пока его не подтвердили. Начинаем с шести направлений между EL, RU и EN; на шаге 1 измеряем ещё и испанский (D-25). Отдельно проверяем `el-GR` и `el-CY`, `en-GB` и `en-US`, `pt-PT` и `pt-BR`, региональные варианты испанского: если модель знает язык, это ещё не значит, что она понимает акцент. Язык интерфейса не зависит от языков речи. Для тестов нужны хотя бы EN и RU, к релизу — все восемь, и каждый должен проверить человек.

## Насколько можно верить данным

| Метка | Что значит |
|---|---|
| **измерено** | Запускали сами: есть версии, устройство, дата и лог |
| **заявление авторов** | Так говорит автор или поставщик |
| **оценка** | Посчитали по заявлениям и допущениям |
| **не проверено** | Никто не проверял; в файлах данных `UNVERIFIED` |
| **NOT RUN** | Тест запланирован, но не запускался |

Посты на Hacker News и Reddit подсказывают, где искать, и рассказывают о чужом опыте, но производительность не доказывают.

## Что записываем о каждом кандидате

| Группа | Что записать |
|---|---|
| Что это | URL, дата проверки, commit или тег, хеши файлов |
| Лицензии | Код, веса, токенизаторы, фонемизаторы, словари, датасеты, голоса; можно ли распространять и пустят ли в магазины |
| Ресурсы | Точный размер в сжатом и распакованном виде, RAM, холодный и тёплый старт, поддержка железа |
| Поведение | Настоящая потоковая обработка или пересчёт окна, промежуточный и стабильный вывод, таймкоды, оценка уверенности |
| Языки | Все восемь языков, 56 направлений перевода |
| Эксплуатация | Точно ли работает без интернета, есть ли мобильные сборки, поддерживается ли проект, какие issues открыты |
| Результаты | Замеры с логом машины |

Читаем саму лицензию, а не значок в репозитории. Условия GPL, AGPL, BSL, OpenRAIL, NC и CC и правила магазинов разбираем отдельно: то, что приложение бесплатное, от них не освобождает. Предпочитаем компоненты с разрешительными лицензиями. Остальные берём, только если разрешение на распространение подтверждено документами и владелец согласен. Закрытые системные API держим отдельно от открытого ядра. Если лицензии что-то ограничивают, не обещаем, что все веса полностью открыты.

## Писать своё, форкать или брать готовое

- Прежде чем решать, проверяем лучшие готовые продукты на настоящем устройстве в авиарежиме.
- Объясняем, почему пришли к такому выводу, и не подгоняем его под желание писать своё.
- Не берём код из закрытых проектов и проектов с несовместимой лицензией.
- Смотрим, нельзя ли внести вклад в исходный проект, вместо того чтобы делать то же самое заново.

## Источники {#sources}

Здесь по темам собраны внешние ссылки из первого плана исследований. Дата проверки: **2027-01-01**. Основные ссылки мы в этот день сверили с открытыми описаниями, с остальных можно начать поиск. Ни одна из них не закрепляет зависимость: перед использованием запишите теги, коммиты, версии моделей и лицензии. В более новых исследованиях ссылки стоят рядом с утверждениями: [задержка](/ru/dev/research/latency), [распознавание](/ru/dev/research/recognition), [перевод](/ru/dev/research/translation), [голоса и звук](/ru/dev/research/voices-and-audio), [конкуренты](/ru/dev/research/competitors).

### Распознавание, определение языка, потоковая обработка

| Ссылка | Заметка |
|---|---|
| [TinyASR and TinyLID](https://github.com/dkaraush/tinyasr) | Потоковое ASR и отдельное определение языка |
| [TinyASR model catalogue](https://github.com/dkaraush/tinyasr/blob/main/web/index.html) | Группы языков; английские вставки зависят от пакета |
| [Nemotron Labs Unified ASR 0.6B](https://huggingface.co/nvidia/nemotron-labs-unified-asr-0.6b) | Потоковый кандидат |
| [SimulStreaming](https://github.com/ufal/SimulStreaming) | Исследовательский код синхронного декодирования |
| [Apple SpeechAnalyzer](https://developer.apple.com/documentation/Speech/SpeechAnalyzer) | Системное распознавание iOS |

### Перевод

| Ссылка | Заметка |
|---|---|
| [TinyTranslate](https://github.com/dkaraush/tinytranslate) | Компактный модульный перевод, ранняя стадия |
| [ML Kit translation](https://developers.google.com/ml-kit/language/translation/) | Перевод через английский, указание авторства |
| [ML Kit terms and privacy](https://developers.google.com/ml-kit/terms) | Сбор метрик |
| [ML Kit data disclosure](https://developers.google.com/ml-kit/android-data-disclosure) | Обязательно, если когда-нибудь будем использовать |
| [ML Kit translation attribution](https://developers.google.com/ml-kit/language/translation/translation-terms) | Правила указания авторства |
| [ML Kit GenAI Speech Translation](https://developers.google.com/ml-kit/genai/speech-translation/android) | API в статусе alpha, через AICore |
| [SpeechTranslator reference](https://developers.google.com/android/reference/kotlin/com/google/mlkit/genai/speechtranslation/SpeechTranslator) | Двусторонняя сессия, вывод звука |
| [Apple TranslationSession](https://developer.apple.com/documentation/Translation/TranslationSession) | На устройстве, но собирает метрики использования |

### Голос

| Ссылка | Заметка |
|---|---|
| [Supertonic in sherpa-onnx](https://k2-fsa.github.io/sherpa/onnx/tts/supertonic.html) | Supertonic 3 и INT8 |
| [Supertonic 3 model card](https://huggingface.co/Supertone/supertonic-3) | Веса и лицензия |
| [Русские примеры](https://k2-fsa.github.io/sherpa/onnx/tts/all/Russian/supertonic-3-ru.html) | Аудиопримеры |
| [Греческие примеры](https://k2-fsa.github.io/sherpa/onnx/tts/all/Greek/supertonic-3-el.html) | Аудиопримеры |
| [Silero models](https://github.com/snakers4/silero-models) | Русские ударения и омографы |

### Готовые продукты

| Ссылка | Заметка |
|---|---|
| [Offline Translator](https://github.com/DavidVentura/offline-translator) | Android, пакеты на устройстве |
| [Glose](https://apps.apple.com/us/app/glose-transcribe-translate/id6845801950) | Субтитры на устройстве, облако по желанию |
| [EarPal](https://apps.apple.com/us/app/earpal-translator/id6761786603) | Заявлена обработка на устройстве, голос платный |

### Литература

| Ссылка | Заметка |
|---|---|
| [CoVoGER, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.320/) | Генеративное исправление ошибок |
| [Inverted Projection, IWSLT 2021](https://aclanthology.org/2021.iwslt-1.28/) | Перевод речи, устойчивый к ошибкам |
| [ASR errors and MT, AMTA 2014](https://aclanthology.org/2014.amta-researchers.20/) | Как влияют разные виды ошибок |
| [Error detection, IWSLT 2012](https://aclanthology.org/2012.iwslt-papers.1/) | Как уточнять у собеседника |
| [Columbia speech projects](https://www.cs.columbia.edu/speech/projects.cgi?view=classic) | Смешение языков |

### Аудио, хранение и доставка моделей

| Ссылка | Заметка |
|---|---|
| [iOS A2DP option](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/allowbluetootha2dp) | Маршрут на наушники |
| [Android AudioRecord](https://developer.android.com/reference/android/media/AudioRecord) | Захват звука |
| [Foreground service types](https://developer.android.com/develop/background-work/services/fgs/service-types) | Правила для сервиса с микрофоном |
| [Apple-hosted asset packs](https://developer.apple.com/documentation/backgroundassets/downloading-apple-hosted-asset-packs) | Заявлено до 200 ГБ сжатых файлов на приложение; это не лимит одного файла и не свободное место на устройстве |
| [Asset packs overview](https://developer.apple.com/help/app-store-connect/manage-asset-packs/overview-of-apple-hosted-asset-packs/) | Требования к ОС и пакетам |
| [Managed asset packs](https://developer.apple.com/documentation/backgroundassets/creating-managed-asset-packs) | Как создавать |
| [On-demand resources limits](https://developer.apple.com/help/app-store-connect/reference/app-uploads/on-demand-resources-size-limits) | Apple отказывается от ODR |
| [Play Asset Delivery](https://developer.android.com/guide/playcore/asset-delivery) | В основном описан для игр; проверить в Play Console |
| [PAD integration](https://developer.android.com/guide/playcore/asset-delivery/integrate-java) | Интеграция |
| [Feature Delivery on demand](https://developer.android.com/guide/playcore/feature-delivery/on-demand) | Другой вариант; в моделях не должно быть исполняемого кода |
| [Google Play size limits](https://support.google.com/googleplay/android-developer/answer/9859372) | Лимиты |
| [SQLCipher](https://github.com/sqlcipher/sqlcipher) | Предпочитаем его; проверить реальную линковку, WAL, FTS, миграции, release-сборку |
| [SQLCipher Community terms](https://www.zetetic.net/sqlcipher/community/) | Условия в духе BSD |
| [Keychain accessibility](https://developer.apple.com/documentation/Security/restricting-keychain-item-accessibility) | Защита ключа |

### Правила магазинов

| Ссылка | Заметка |
|---|---|
| [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) | Ни одна сборка проекта ещё не проходила ревью |
| [Apple privacy and data use](https://developer.apple.com/support/user-privacy-and-data-use/) | Что нужно сообщать о данных |
| [Getting featured](https://developer.apple.com/app-store/getting-featured/) | Как попасть в рекомендации |
| [Featuring nominations](https://developer.apple.com/help/app-store-connect/manage-featuring-nominations/nominate-your-app-for-featuring/) | Как подать заявку на рекомендацию |

### Дизайн: Apple

| Ссылка | Заметка |
|---|---|
| [Preparing for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) | Подготовка |
| [Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo) | HIG |
| [Adaptive layout Tech Talk](https://developer.apple.com/videos/play/tech-talks/111463/) | Видео |
| [Prepare your app Tech Talk](https://developer.apple.com/videos/play/tech-talks/111461/) | Видео |
| [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout) | Макет |
| [Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/liquid-glass) | Материал интерфейса |
| [iPad multitasking](https://developer.apple.com/documentation/uikit/multitasking-on-ipad-mac-and-apple-vision-pro) | Многооконность |
| [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) | Магазин |
| [Duo store announcement](https://developer.apple.com/news/?id=kkphp5qo) | Новость |

### Дизайн: Android

Некоторые актуальные руководства написаны для Compose. Берём из них принципы, а реализуем на Views и WindowManager.

| Ссылка | Заметка |
|---|---|
| [Foldables](https://developer.android.com/develop/adaptive-apps/guides/foldables/learn-about-foldables) | Основы |
| [Fold aware](https://developer.android.com/develop/adaptive-apps/guides/foldables/make-your-app-fold-aware) | Положение сгиба |
| [Responsive Views](https://developer.android.com/develop/ui/views/layout/responsive-adaptive-design-with-views) | Макет |
| [Window size classes](https://developer.android.com/develop/ui/views/layout/use-window-size-classes) | Классы размеров окна |
| [Two-pane Views](https://developer.android.com/develop/ui/views/layout/twopane) | Две панели |
| [Activity embedding](https://developer.android.com/develop/ui/views/layout/activity-embedding) | Встраивание Activity |
| [FAB in Views](https://developer.android.com/develop/ui/views/components/floating-action-button) | Компонент |

### Архитектура и UI-платформы

| Ссылка | Заметка |
|---|---|
| [KMP native UI](https://kotlinlang.org/docs/multiplatform/build-ios-android-app.html) | Общая логика, нативный UI |
| [Kotlin Multiplatform](https://kotlinlang.org/docs/multiplatform.html) | Документация |
| [Android architecture](https://developer.android.com/topic/architecture) | Руководство |
| [Recommendations for Views](https://developer.android.com/topic/architecture/views/recommendations-views) | Руководство |
| [UI layer for Views](https://developer.android.com/topic/architecture/views/ui-layer) | Руководство |
| [SwiftUI](https://developer.apple.com/documentation/swiftui) | Документация |
