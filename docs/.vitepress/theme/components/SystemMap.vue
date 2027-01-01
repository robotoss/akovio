<script setup lang="ts">
// The whole system for a developer: what runs where, what it does and where to read more.
import { withBase } from 'vitepress'
import { useLang } from './useLang'
const { l, ru } = useLang()
const to = (p: string) => withBase((ru.value ? '/ru' : '') + p)
</script>

<template>
  <figure class="ak-map">
    <div class="ak-map-phone">
      <section data-k="native">
        <h4>{{ l('Native apps', 'Нативные приложения') }}<small>{{ l('what the user sees and hears', 'то, что человек видит и слышит') }}</small></h4>
        <div>
          <a :href="to('/dev/design/')"><b>iPhone</b><span>{{ l('SwiftUI, UIKit · sound · files', 'SwiftUI, UIKit · звук · файлы') }}</span></a>
          <a :href="to('/dev/design/')"><b>Android</b><span>{{ l('Views, XML · sound · files', 'Views, XML · звук · файлы') }}</span></a>
        </div>
      </section>
      <p class="ak-map-link"><span>{{ l('commands and state; sound goes straight to the engines', 'команды и состояние; звук идёт сразу в движки') }}</span></p>
      <section data-k="shared">
        <h4>{{ l('Shared core, Kotlin', 'Общее ядро, Kotlin') }}<small>{{ l('one logic for both platforms', 'одна логика на обе платформы') }}</small></h4>
        <div>
          <a :href="to('/dev/architecture/session-lifecycle')"><b>{{ l('Session', 'Сессия') }}</b><span>{{ l('start, pause, queues', 'старт, пауза, очереди') }}</span></a>
          <a :href="to('/dev/architecture/uncertainty')"><b>{{ l('Checks', 'Проверки') }}</b><span>{{ l('numbers, “not”, doubt', 'числа, «не», сомнения') }}</span></a>
          <a :href="to('/dev/privacy/')"><b>{{ l('History', 'История') }}</b><span>{{ l('encrypted, optional', 'зашифрована, по желанию') }}</span></a>
        </div>
      </section>
      <p class="ak-map-link"><span>{{ l('the core tells the engines when to work', 'ядро решает, когда движкам работать') }}</span></p>
      <section data-k="model">
        <h4>{{ l('Engines with models', 'Движки с моделями') }}<small>{{ l('candidates, chosen after step 1', 'кандидаты, выберем после шага 1') }}</small></h4>
        <div>
          <a :href="to('/dev/research/recognition')"><b>{{ l('1. Recognition', '1. Распознавание') }}</b><span>TinyASR</span></a>
          <a :href="to('/dev/research/translation')"><b>{{ l('2. Translation', '2. Перевод') }}</b><span>TinyTranslate, Firefox</span></a>
          <a :href="to('/dev/research/voices-and-audio')"><b>{{ l('3. Voice', '3. Голос') }}</b><span>{{ l('one per language', 'свой для каждого языка') }}</span></a>
        </div>
      </section>
    </div>
    <p class="ak-map-link" data-dashed><span>{{ l('downloaded once, when the user asks', 'скачиваются один раз, по просьбе пользователя') }}</span></p>
    <section data-k="guard">
      <h4>{{ l('Outside the phone', 'Снаружи телефона') }}<small>{{ l('files only, no server of ours', 'только файлы, своего сервера нет') }}</small></h4>
      <div><a :href="to('/dev/architecture/model-packs')"><b>{{ l('Language packs', 'Языковые пакеты') }}</b><span>App Store, Google Play, GitHub</span></a></div>
    </section>
    <figcaption>{{ l('The system as designed: there is no code yet. Every block is a link.', 'Так задумано: кода ещё нет. Каждый блок — ссылка на подробности.') }}</figcaption>
  </figure>
</template>
