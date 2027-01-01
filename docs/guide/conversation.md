# Conversation

Two people, two languages, one phone. Choose both languages, and the app translates for each of you.

## Take turns

This gives the most reliable translation, so it is where we start.

```mermaid How a conversation goes
flowchart TB
  A["Tap the speaker's button"] --> B[They say a phrase]
  B --> C{Clear enough?}:::guard
  C -- Yes --> D[The other person hears and reads the translation]
  C -- No --> E[The app asks to repeat]:::stop
  E --> B
  D --> F["Now the other person speaks"]
```

Each person has their own button, and that tells the app which language to expect. Short phrases with a small pause after them work best.

## Can we skip the buttons?

The app may learn to tell who is speaking. We will add this **only if tests show that it doesn't mix people up**. The buttons stay either way.

Very short phrases, noise and names will be the hardest. If the app gets confused, go back to the buttons.

## If you both talk at once

The microphone hears two voices as one sound, and we don't promise to separate them. The app will say that it couldn't make out the words and ask you to repeat them one at a time.

## Shared screen

Put the phone on the table between you. The screen splits in two, and one half can be turned around so the other person can read it. Both of you can reach Stop.

## Speaker or headphones

For two people, the phone's speaker is simplest. Translations play one after another and never talk over each other. Whether you can share one pair of headphones or use two depends on the phone and the headphones, so we don't promise it.
