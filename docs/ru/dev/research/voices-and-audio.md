# Голоса и звук

На 2027-01-01 мы не нашли голоса, который говорил бы на греческом, русском и английском, имел понятную лицензию и живую поддержку и доказанно успевал на телефоне. Supertonic 3 по-прежнему единственный компактный кандидат на все три языка, но авторы перенесли его в архив. Поэтому владелец решил брать для каждого языка свой лучший голос и разрешил некоммерческие ([ADR 0008](/ru/dev/adr/0008-language-packs)). Ниже — о голосах, задержке вывода, работе в фоне и доставке моделей. Первый прогон голосов на Mac — [ниже](#первый-прогон-голосов), остальное мы сами не измеряли.

## Первый прогон голосов

2027-01-02 мы озвучили одни и те же 30 фраз 61 голосом на Mac. Какие голоса звучат приятнее, решает владелец: он слушает их вслепую, оценок пока нет. Греческие и испанские фразы носитель языка ещё не проверил.

| Движок | Языки | Работа на секунду звука, Mac | Обычная фраза целиком, Mac |
|---|---|---|---|
| Silero v5 CIS base | RU | 0,008 с | 24 мс |
| Piper | EL, RU, ES | 0,02–0,03 с | 59–63 мс |
| Pokka Mini | RU, EN, ES | 0,028 с | 69 мс |
| Pocket TTS, INT8 | EL | 0,14 с | 353–404 мс |
| Supertonic 3, INT8 | все четыре | 0,19 с | 565–686 мс |

Один прогон, процессор, по одному-два голоса на движок: Silero и Pokka на русском, Piper и Supertonic на русском и греческом, Pocket TTS на греческом. О скорости на телефоне эти цифры не говорят, но порядок понятен: Supertonic примерно в семь раз медленнее Piper.

Затем голоса прослушал TinyASR. Разница в словах между голосами одного языка небольшая, а сам распознаватель тоже ошибается, поэтому красоту голоса это не измеряет. Заметно другое:

- **Supertonic подводит на русских числах.** У обоих отобранных голосов вместо «15%» распознаётся 50% или 53%, вместо «1987 году» — другой год, вместо «шестьдесят» — «6:10». У Piper, Pokka и Silero на этих фразах такого нет. Это нужно подтвердить на слух.
- **Числа лучше превращать в слова самим.** «2 таблетки» как «две» прочитал только Silero, потому что получил число словами.
- **По-гречески** «7:45» разобрали только у одного из семи голосов на странице для прослушивания. Кто ошибся, голос или распознаватель, неизвестно.

`NOT_RUN`: Pocket TTS на испанском (лицензия готового образца голоса не указана), Kokoro (нужен MediaPipe, он по умолчанию отправляет Google статистику использования), системные голоса, любые телефоны, время до первого звука внутри фразы.

Греческому Pocket TTS мы дали два образца голоса его авторов, `eleni` и `kostas`. По их словам, это записи Mozilla Common Voice (CC0). Модель работает через наш собственный запуск, поэтому у авторов она может звучать иначе.

Скрипт: `benchmarks/voice_bench.py`, фразы: `benchmarks/fixtures/voice-phrases.json`.

## Голоса для греческого, русского и английского

| Голос | EL / RU / EN | Сколько скачивать | Условия | Главная проблема |
|---|---|---|---|---|
| [Supertonic 3, INT8](https://huggingface.co/csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/tree/main) | да / да / да | 145 МБ | OpenRAIL-M | Авторы больше не поддерживают |
| [Piper](https://huggingface.co/rhasspy/piper-voices) | да / да / да | 63 МБ на голос | У каждого голоса свои; фонемизатор GPL | Лицензии |
| [Pocket TTS Greek](https://huggingface.co/myned-ai/pocket-tts-greek/tree/main) | да / нет / отдельная модель | 438 МБ, FP32 | CC BY 4.0 | Сделана сообществом |
| [Silero v5, русский](https://github.com/snakers4/silero-models) | нет / да / не проверяли | не нашли | Некоммерческая, можно отдельным пакетом | Размер, сборка для телефона |
| [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M/raw/main/VOICES.md) | нет / нет / да | не проверяли | Apache-2.0 | Нет греческого и русского |
| Системные голоса | зависит от устройства | в наш лимит не входят | ОС | Качество, работа без интернета |

### Supertonic 3

- **Размер.** Файлы INT8 в пакете sherpa-onnx вместе занимают 145 295 768 байт (145 МБ, 139 МиБ), мы посчитали по списку файлов. [Исходные FP32 ONNX](https://huggingface.co/api/models/Supertone/supertonic-3/tree/main?recursive=true) — 398 МБ. Прежняя цифра, около 105 МБ, неверна.
- **Сколько места уйдёт всего (оценка).** С этим голосом трём языкам нужно около 520 МБ, всем восьми — около 700 МБ. Полная таблица — в [ADR 0003](/ru/dev/adr/0003-size-budget).
- **Поддержка.** [Репозиторий с кодом в архиве](https://github.com/supertone-oss-archive/supertonic): разработка и поддержка прекращены, исправлений и патчей безопасности не будет. Веса пока можно скачать.
- **Лицензия.** [BigScience Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/raw/main/LICENSE). Нам пришлось бы распространить её ограничения на пользователей и приложить текст лицензии.
- **Качество греческого (заявление авторов).** В [README](https://raw.githubusercontent.com/supertone-oss-archive/supertonic/main/README.md) доля ошибочных слов на Minimax-MLS-test — 3,54 (у OmniVoice 2,96, у VoxCPM2 3,22). Это показывает, насколько речь понятна распознавателю, а не насколько она естественна. Независимых отзывов о греческом мы не нашли. Кипрский не проверен.

::: warning Два пункта лицензии касаются и переводчика
Лицензия запрещает выдавать сгенерированную речь, не говоря, что её создала машина. Ещё она запрещает использовать модель для информации в правосудии, полиции, миграционных делах и делах об убежище. И то и другое пришлось бы написать в руководстве и в описании для магазинов.
:::

### Голоса Piper и их лицензии

Одна греческая или русская модель — это файл около 63 МБ. Лицензия зависит от данных, на которых обучен голос.

| Голос | Лицензия данных | Можно ли нам |
|---|---|---|
| [el rapunzelina](https://huggingface.co/rhasspy/piper-voices/raw/main/el/el_GR/rapunzelina/medium/MODEL_CARD) | CC0 | да |
| [el joy](https://huggingface.co/rhasspy/piper-voices/raw/main/el/el_GR/joy/medium/MODEL_CARD) | CC BY-NC 4.0 | только некоммерческим пакетом |
| [ru denis](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/denis/medium/MODEL_CARD) | CC0 | да |
| [ru ruslan](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/ruslan/medium/MODEL_CARD) | CC BY-NC-SA 4.0 | только некоммерческим пакетом |
| [ru irina](https://huggingface.co/rhasspy/piper-voices/raw/main/ru/ru_RU/irina/medium/MODEL_CARD) | неизвестна | нет |

У Piper есть движок, который продолжают поддерживать, — [piper1-gpl](https://github.com/OHF-Voice/piper1-gpl), но он под GPL-3.0. Фонемизатор [espeak-ng](https://github.com/espeak-ng/espeak-ng), на который опирается Piper, — под GPL 3 или новее. Наш код под Apache-2.0, поэтому, прежде чем идти этим путём, нужно решить вопрос с лицензией. Можно ли собрать Piper в sherpa-onnx без части под GPL, не проверено.

### Русские ударения, омографы и числа

- [Лицензия репозитория Silero](https://raw.githubusercontent.com/snakers4/silero-models/master/LICENSE) — CC BY-NC-SA 4.0. Она распространяется и на русские голоса v5 с автоматическими ударениями. Под MIT только базовые модели CIS, но для них ударения нужно расставлять в тексте самим.
- [silero-stress](https://github.com/snakers4/silero-stress) — отдельный пакет под MIT, около 50 МБ. Авторы заявляют F1 0,92 примерно на 2200 омографах. Правильно ли Supertonic читает знаки ударения, не проверено.
- Авторы Supertonic заявляют, что он сам читает числа и валюты, без подготовки текста, но все опубликованные примеры на английском. Греческие и русские числа не проверены. Планируем превращать числа в слова своим кодом и первыми проверить цены.

### Что вышло с октября 2026 по 2027-01-01

Telegram выпустил **распознавание** речи ([TinyASR](https://t.me/s/durov)) и раннюю версию [переводчика текста](https://github.com/dkaraush/tinytranslate). Синтеза голоса или модели «речь в речь» от Telegram мы не нашли ни в [его аккаунте Hugging Face](https://huggingface.co/api/models?author=TelegramMessenger), ни в [репозиториях автора](https://api.github.com/users/dkaraush/repos?sort=pushed&per_page=12), ни в блоге, ни в канале основателя.

| Модель | EL / RU | Размер | Почему не сейчас |
|---|---|---|---|
| [ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini) | да / да | около 1,1 ГБ, GGUF-модель и кодек (оценка) | Одна больше всего лимита |
| [ZONOS3-Small](https://huggingface.co/Zyphra/ZONOS3-Small) | да / да | 61B параметров | Не для телефона |
| [Orin TTS](https://huggingface.co/iForge-Technologies/Orin-TTS) | да / да | 192 МБ | Файлы похожи на переименованный Supertonic 3 |
| [Pokka Mini](https://huggingface.co/bgub/pokka) | нет / да | 162 МБ, Q8 | Нет греческого |
| [NeuTTS Mini 1](https://huggingface.co/neuphonic/neutts-mini-1) | нет / нет | 80 МБ | Нет ни греческого, ни русского |
| [Gradium Phonon](https://gradium.ai/blog/phonon-15-languages-dec-2026) | нет / нет | 40M на язык | Нет ни греческого, ни русского |
| [Mat-TTS v3](https://huggingface.co/matreek/mat-tts-v3) | нет / да | 407 МБ, INT8 | Не успевает в реальном времени на процессоре ПК |
| [Zubr TTS 2](https://huggingface.co/Zubr-AI/zubr-tts-2-multilingual) | нет / да | 0,6B параметров | Нет греческого, велика |
| [GigaEdge TTS](https://huggingface.co/drakulavich/gigaedge-tts-ru) | нет / да | 280 МБ | Только русский |
| [Chotu](https://huggingface.co/KingNish/Chotu-TTS-v0.3), [caramel-2](https://huggingface.co/naklecha/caramel-2) | нет / нет | 1 МБ, 2,4 ГБ | Только английский |

Языковым меткам на Hugging Face верить нельзя: NeuTTS Mini 1 находится по фильтрам греческого и русского, хотя в карточке нет ни того, ни другого. Стоит послушать ещё две модели: греческий [Pocket TTS](https://huggingface.co/myned-ai/pocket-tts-greek) (28 сентября 2026, около 110M параметров, потоковый; по словам авторов, кипрский оценивали только на слух) и [греческий ONNX-пакет Echo](https://huggingface.co/stavros-gnp/echo-pocket-tts-onnx) на 160 МБ.

### Потоковый синтез и ожидание первого звука

| Движок | Выдаёт звук потоком | Данные с телефонов | Кто сообщает |
|---|---|---|---|
| Supertonic 3 INT8 | Внутри фразы — не описано | RTF 1,06–1,20 на Snapdragon 685, ниже 0,50 на чипах мощнее | [Один разработчик](https://dev.to/fromych1/shipping-25-offline-neural-tts-voices-on-a-180-android-phone-in-flutter-supertonic-3-piper-cik) |
| Piper | Внутри фразы — не описано | RTF 0,29–0,33 на Snapdragon 685 | Тот же разработчик |
| Pocket TTS | Да | Около 200 мс до первой порции звука, устройство не названо | [Заявление авторов](https://github.com/kyutai-labs/pocket-tts) |
| Системные голоса | Отдают буферы через callback | RTF системного голоса Android ниже 0,10 | Тот же разработчик |

RTF — это время синтеза, делённое на длину звука. Если он больше 1, голос не успевает за речью. Цифр Supertonic 3 для iPhone мы не нашли. Пока не измерим, считаем, что движок синтезирует фразу или её часть целиком, поэтому режем текст на короткие части.

Системные голоса скачивать не нужно. iOS умеет [писать речь в буферы](https://developer.apple.com/documentation/avfaudio/avspeechsynthesizer), а Android помечает голоса, которым [нужна сеть](https://developer.android.com/reference/android/speech/tts/Voice). Какие греческие и русские голоса работают без интернета на наших тестовых телефонах, не проверено.

## Задержка вывода

По проводу измеренная задержка меньше десятой доли секунды, по Bluetooth доходит почти до половины секунды. Это время от касания до звука, его измеряли в разные годы и на разных стендах. В него входит и задержка самого касания, поэтому напрямую сравнивать строки нельзя.

| Куда идёт звук | Задержка | Условия | Источник |
|---|---|---|---|
| Провод | 61 мс | Тестовое приложение, 2016 | [Coyle](https://stephencoyle.net/airpods) |
| Встроенный динамик | 83 мс | iPad Pro, 2022 | [Notebookcheck](https://www.notebookcheck.net/AirPods-Pro-2-Apple-s-latest-TWS-earbuds-offer-significantly-lower-Bluetooth-latency-than-their-predecessors.670224.0.html) |
| AirPods Pro 2 | 126 мс | Тот же тест | Там же |
| Android A2DP | 244–484 мс, зависит от телефона | Четыре телефона, 2021 | [SoundGuys](https://www.soundguys.com/android-bluetooth-latency-22732/) |
| LE Audio | не нашли | Измерений всей цепочки не нашли | не подтверждено |

В тесте SoundGuys средние по кодекам такие: SBC 308, aptX 316, LDAC 324, AAC 369 мс. У новых телефонов задержка может быть меньше, нужно измерить на своих. Для AirPods Pro 3 цифр мы не нашли.

## Микрофон и наушники

В живом переводе слушаем микрофоном телефона, а перевод выводим в наушники по A2DP.

- Обычный Bluetooth ухудшает звук, как только включается микрофон гарнитуры, а сам A2DP умеет [только выводить звук](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/allowbluetootha2dp). Если устройство поддерживает оба профиля и включены обе опции, iOS предпочитает HFP, поэтому включаем только A2DP.
- В iOS 26 для некоторых AirPods появилась опция [`bluetoothHighQualityRecording`](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/bluetoothhighqualityrecording). По словам Apple, она **не поддерживается в Евросоюзе**, может увеличить задержку входа и не рекомендуется для общения в реальном времени. Рассчитывать на неё не будем.
- На Android микрофон гарнитуры выбирают через [`setCommunicationDevice`](https://developer.android.com/develop/connectivity/bluetooth/ble-audio/audio-manager). LE Audio на Android 13 и новее даёт вход и выход до [32 кГц](https://developer.android.com/develop/connectivity/bluetooth/ble-audio/overview), если его поддерживают и телефон, и наушники.
- Чем дальше микрофон, тем хуже распознавание. На записях совещаний AMI [работа 2013 года](https://www.cstr.ed.ac.uk/downloads/publications/2013/Swietojanski_ASRU2013.pdf) показала 26,7% ошибочных слов с микрофонами гарнитур и 55,4% с одним далёким микрофоном. Там были не телефоны и не современные модели. Свои телефоны проверим с 0,3, 1 и 3 м.

## Работа в фоне и нагрев

- **iOS.** Чтобы звук играл в фоне, нужен [фоновый режим audio](https://developer.apple.com/documentation/avfoundation/configuring-your-app-for-media-playback). А вот непрерывную запись при заблокированном экране нужно проверить на устройстве: на страницах, которые мы открывали, её условия не расписаны.
- **Android.** Foreground service с микрофоном [нужно запускать, пока приложение на экране](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start). [Лимит в шесть часов](https://developer.android.com/develop/background-work/services/fgs/timeout) действует для `dataSync` и `mediaProcessing`, но не для микрофона и воспроизведения.
- **Нагрев.** Исследований о том, как речевые модели долго работают на телефоне, мы не нашли. Про языковую модель [одна статья](https://arxiv.org/abs/2603.23640) сообщает, что iPhone 16 Pro теряет почти половину скорости за два прогона. Прежде чем обещать что-то о батарее и скорости, нужен прогон на 60 минут.

## Как доставлять модели

- **Apple.** Если пакеты лежат на серверах Apple, ими управляет [`AssetPackManager`](https://developer.apple.com/documentation/backgroundassets/assetpackmanager), он доступен с **iOS 26.0**. Сам фреймворк Background Assets есть с iOS 16, но там загрузками нужно управлять самим. Лимиты: [200 ГБ и 200 пакетов](https://developer.apple.com/help/app-store-connect/reference/app-uploads/apple-hosted-asset-pack-size-limits).
- **Google.** На страницах Play Asset Delivery речь идёт об играх. Для моделей в любом приложении Google предлагает [Play for On-device AI](https://developer.android.com/google/play/on-device-ai): AI-пакеты до 1,5 ГБ каждый, всего 4 ГБ, версия библиотеки `0.1.1-alpha01`. Примет ли Play наше приложение, узнаем, только когда загрузим его во внутренний трек.
- **Данные.** На [странице Play Asset Delivery](https://developer.android.com/guide/playcore/asset-delivery) сказано, что для выдачи пакетов Google собирает метаданные устройства и версию приложения. На AI-библиотеку тоже распространяются условия Play Core. Владелец согласился на это как на узкое исключение, только ради доставки пакетов ([ADR 0008](/ru/dev/adr/0008-language-packs)).

## Чего мы не знаем и как это проверим

| Чего не знаем | Эксперимент |
|---|---|
| Как звучат греческий, кипрский и русский | Вслепую послушать одни и те же 30 фраз каждым голосом |
| Сколько ждать первого звука | Замерить каждый голос на трёх тестовых телефонах |
| Числа и ударения | Прогнать список цен и омографов через все голоса |
| Задержка наушников | Записать звук по петле для каждого способа вывода |
| Заблокированный экран, нагрев | Прогон 60 минут на каждом телефоне |

Все источники открывали 2027-01-01.
