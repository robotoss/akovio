import { computed } from 'vue'
import { useData } from 'vitepress'

export type Text = { en: string; ru: string }

export function useLang() {
  const { lang } = useData()
  const ru = computed(() => lang.value.startsWith('ru'))
  return {
    ru,
    t: (v: Text) => (ru.value ? v.ru : v.en),
    l: (en: string, r: string) => (ru.value ? r : en),
  }
}

const names: Record<string, Text> = {
  TODO: { en: 'To do', ru: 'Не начато' },
  IN_PROGRESS: { en: 'In progress', ru: 'В работе' },
  BLOCKED: { en: 'Blocked', ru: 'Заблокировано' },
  DONE: { en: 'Done', ru: 'Готово' },
  NOT_RUN: { en: 'Not run', ru: 'Не проверялось' },
  accepted: { en: 'Accepted', ru: 'Принято' },
  open: { en: 'Open', ru: 'Открыто' },
  closed: { en: 'Closed', ru: 'Закрыто' },
  high: { en: 'High', ru: 'Высокий' },
  medium: { en: 'Medium', ru: 'Средний' },
  low: { en: 'Low', ru: 'Низкий' },
}
export const statusName = (s: string): Text => names[s] ?? { en: s, ru: s }
