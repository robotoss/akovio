package org.akovio.bench

import kotlin.test.Test
import kotlin.test.assertEquals

class PlainTextTest {
    @Test fun wordsOfAFile() =
        assertEquals("Не приду, в 15:30.", plainText("tinyasr", """{"file":[[{"text":"Не"},{"text":"приду"},{"text":",","join":true}],[{"text":"в"},{"text":"15:30."}]]}"""))

    @Test fun replaceDropsWhatWasCommitted() =
        assertEquals("Новое слово", plainText("tinyasr-live",
            """{"live":[[{"type":"commit","words":[{"text":"Старое"}]}],[{"type":"replace","words":[{"text":"Новое"}]},{"type":"commit","words":[{"text":"слово"}]},{"type":"partial","open":[]}]]}"""))

    @Test fun otherEnginesAnswerWithText() = assertEquals("Δεν έχει.", plainText("cohere-nano", " Δεν έχει. "))
}
