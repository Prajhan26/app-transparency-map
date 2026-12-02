# ATM-UI-008 · Word-for-word cards as a slider
**Status:** shipped · **Inspired by:** testimonial carousel reference (centre card, peeking neighbours, round arrows)

**What:** The six "And what they did tell you, word for word" cards (KreditBee, CASHe, Moneyview, My11Circle, Dream11, Aisle) become a centred slider.
- Centre card in focus (ink border, soft shadow); neighbours peek at 90% scale, 42% opacity; others hidden. Soft fade at both edges.
- Controls: ← (grey) · "n / 6" · → (accent blue), 52px round buttons.
- Swipe (pointer drag > 40px), ←/→ keys, tap a side card to bring it to centre; tap the centre card to open that app's page.
- Auto-advance every 1s (requested), slide .42s; pauses on hover and keyboard focus; **off** when the visitor's system asks for reduced motion.
**Kept unchanged:** fonts, card box, quote highlighter, copy, and every quote is still checked word for word (data check 10).
**Copy change:** "Every line above…" → "Every card above…".
