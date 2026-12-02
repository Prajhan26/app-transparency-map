#!/usr/bin/env python3
"""HobbyLM-1B reads one policy sentence and answers YES / NO / NOT_MENTIONED for one data type."""
import time
from mlx_hobbylm.chat import resolve_model, load_tokenizer, serialize_messages, generate
from mlx_hobbylm import chat as _chat

MODEL_DIR = "/Users/prajhan/refuel/HobbyLM/work/hobbylm-1B-mlx-release"

QUESTIONS = {
    "location": "collect or access the user's location",
    "contacts": "collect or access the contacts stored on the user's phone (address book)",
    "sms": "read or collect the SMS text messages on the user's phone",
    "call_logs": "collect the user's call log or call history",
    "installed_apps": "collect information about other apps installed on the user's phone",
    "photos_files": "access photos, media or files stored on the user's phone",
    "mic_camera": "access the user's microphone or camera",
    "notifications": "read the notifications shown on the user's phone",
    "device_ids": "collect device identifiers such as advertising ID, IMEI or device ID",
    "financial": "collect financial information such as bank, card, income or credit details",
    "usage": "track how the user uses the app or browses",
    "shared_partners": "share user data with partners, advertisers or other third parties",
    "kept_after_delete": "keep user data after the user deletes their account",
}

PROMPT = """Read the sentence from an app's privacy policy and answer with one word.

Question: Does this sentence say the app may {q}?
Sentence: "{s}"

Answer YES if the sentence says the app may do this.
Answer NO if the sentence says the app does not do this.
Answer NOT_MENTIONED if the sentence is not about this.
One word only: YES, NO or NOT_MENTIONED."""


class Checker:
    def __init__(self):
        d = resolve_model(MODEL_DIR)
        self.model, self.cfg = _chat.load_local(d)
        self.tok = load_tokenizer(d)

    def ask(self, data_type, sentence):
        msgs = [{"role": "user", "content": PROMPT.format(q=QUESTIONS[data_type], s=sentence)}]
        ids = serialize_messages(msgs, tokenizer=self.tok, context=self.cfg.max_position_embeddings)
        out, _ = generate(self.model, ids, max_tokens=6, temperature=0.0, repetition_penalty=1.0,
                          context=self.cfg.max_position_embeddings,
                          eos_token_id=self.tok.eos_token_id, vocab_size=len(self.tok))
        text = self.tok.decode([t for t in out if t != self.tok.eos_token_id], skip_special_tokens=True).strip().upper()
        for a in ("NOT_MENTIONED", "NOT MENTIONED", "YES", "NO"):
            if text.startswith(a):
                return a.replace(" ", "_"), text
        return "INVALID", text


if __name__ == "__main__":
    c = Checker()
    tests = [
        ("sms", "We may access SMS messages stored on your device to read OTPs.", "YES"),
        ("sms", "No personal SMS data is collected, read or stored.", "NO"),
        ("sms", "We will send you an SMS to confirm your booking.", "NOT_MENTIONED"),
        ("contacts", "We do not collect or store contact information.", "NO"),
        ("installed_apps", "We may collect information about the presence and/ or absence and/ or details pertaining to other applications on your mobile phone.", "YES"),
        ("installed_apps", "Any sensitive information about other programs that you are running on your Device are not collected.", "NO"),
        ("location", "We may also derive your approximate location from your IP address.", "YES"),
        ("location", "Please read our terms of use before using the platform.", "NOT_MENTIONED"),
        ("shared_partners", "We may also combine and share data we have collected about you with third-party advertising partners.", "YES"),
        ("kept_after_delete", "We store your details as backup for up to three years following account deletion.", "YES"),
    ]
    ok = 0
    for t, s, want in tests:
        t0 = time.time(); got, raw = c.ask(t, s); dt = time.time() - t0
        ok += got == want
        print(f"{'✓' if got == want else '✗'} want={want:13} got={got:13} raw={raw!r:20} {dt:.1f}s | {s[:60]}")
    print(f"{ok}/{len(tests)} correct")
