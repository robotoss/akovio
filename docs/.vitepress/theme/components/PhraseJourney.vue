<script setup lang="ts">
// What the app does, in one picture: used on the home page and the first user page.
import { useLang } from './useLang'
const { l } = useLang()
</script>

<template>
  <figure class="ak-journey" :aria-label="l('From someone else\'s words to your headphones', 'От чужой речи до ваших наушников')">
    <div class="ak-j-side">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="4" /><path d="M2 21c0-4 3-7 7-7s7 3 7 7M17 7c1.3 1.2 1.3 3.8 0 5M20 4.5c2.7 2.7 2.7 7.3 0 10" /></svg>
      <strong>{{ l('Someone speaks Greek', 'Рядом говорят по-гречески') }}</strong>
      <q lang="el">Πού είναι ο σταθμός;</q>
      <small>{{ l('1–2 m from your phone', 'в 1–2 метрах от телефона') }}</small>
    </div>
    <span class="ak-j-arrow" aria-hidden="true" />
    <div class="ak-j-phone">
      <strong>{{ l('Your phone', 'Ваш телефон') }}</strong>
      <ol>
        <li><b>{{ l('Listens', 'Слушает') }}</b><span>{{ l('turns speech into text', 'превращает речь в текст') }}</span></li>
        <li><b>{{ l('Translates', 'Переводит') }}</b><span>{{ l('and shows it on the screen', 'и показывает на экране') }}</span></li>
        <li><b>{{ l('Speaks', 'Говорит') }}</b><span>{{ l('reads the translation aloud', 'читает перевод вслух') }}</span></li>
      </ol>
      <small>{{ l('All on the phone, no internet', 'Всё внутри телефона, без интернета') }}</small>
    </div>
    <span class="ak-j-arrow" aria-hidden="true" />
    <div class="ak-j-side">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 15v-3a8 8 0 0 1 16 0v3" /><rect x="2.5" y="14" width="5" height="7" rx="2" /><rect x="16.5" y="14" width="5" height="7" rx="2" /></svg>
      <strong>{{ l('You hear English', 'Вы слышите по-русски') }}</strong>
      <q>{{ l('Where is the station?', 'Где вокзал?') }}</q>
      <small>{{ l('in ordinary headphones', 'в обычных наушниках') }}</small>
    </div>
    <figcaption>{{ l('The goal is to start within 3 seconds after the phrase ends. From Greek into Russian two phones manage it.', 'Цель — начинать перевод не позже 3 секунд после конца фразы. С греческого на русский два телефона уже успевают.') }}</figcaption>
  </figure>
</template>
