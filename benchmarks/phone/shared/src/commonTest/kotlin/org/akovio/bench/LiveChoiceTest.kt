package org.akovio.bench

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull

class LiveChoiceTest {
    @Test fun readsTheLaunchText() {
        assertEquals(LiveChoice("cohere-nano", "el", "ru", "recordings", 60), LiveChoice.parse("cohere-nano el ru recordings 60"))
        assertEquals(LiveChoice("tinyasr", "el", "ru", "mic", 0), LiveChoice.parse(" tinyasr el  ru"))
    }

    @Test fun picksAVoice() {
        assertEquals("ru-43", LiveChoice.parse("tinyasr el ru mic 0 roman")?.target)
        assertEquals("ru-16", LiveChoice("tinyasr", "el", "ru").target)
        assertNotNull(LiveChoice("tinyasr", "ru", "el", voice = "roman").problem)
    }

    @Test fun refusesWhatItCannotRead() {
        assertNull(LiveChoice.parse("tinyasr el"))
        assertNull(LiveChoice.parse("tinyasr el ru mic long"))
    }

    @Test fun namesWhatCannotRun() {
        assertNull(LiveChoice("gigaam-v4", "ru", "el").problem)
        assertNotNull(LiveChoice("gigaam-v4", "el", "ru").problem)
        assertNotNull(LiveChoice("tinyasr", "ru", "ru").problem)
        assertNotNull(LiveChoice("tinyasr", "ru", "el", "radio").problem)
    }
}
