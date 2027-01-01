# One last fix · Chuks on the other side of the mic

The most useful thing about Chuks' face was the pause. When a viewer asked a question,
the rings changed before there was anything to hear. The host could see that a reply
was coming. This little scene keeps that part of the experiment playable.

## Run the scene

Open the extracted [overlay/index.html](../../overlay/index.html) **from disk** in a
browser with JavaScript enabled. Look for **Offline rehearsal / Simulated events**.
If you only see an avatar, check that the address starts with `file:` and that the
other files in `overlay/` are beside it. Don't start the live app.

1. **Play scene.** John cues Chuks with a simulated F9. No need to press the key.
   Chuks starts a clock on John's “tiny fix.”
2. **Watch the rings.** At eight seconds, fictional viewer Ada asks `!chuks Any update?`.
   The broken violet rings mean *thinking*. Here the script waits two seconds;
   that's comic timing, not a measurement of model latency.

<img src="images/chuks-thinking.png" width="300" alt="Narrow offline view: a simulated viewer question arrives and Chuks turns violet">

3. **Read the reply.** The smile appears when the state changes to *talking*.
   The caption is written in advance. There is no audio. At the end, the avatar
   goes idle and the four lines stay on screen.

![Desktop rehearsal: Chuks reports that a two-pixel change somehow required a new database](images/chuks-talking.png)

**Stop scene** or **Esc** cancels the next cue and returns the avatar to idle.
**Replay scene** clears the transcript and starts over. Closing the tab ends the
rehearsal. There's no background process, database or saved transcript.

## What the live code did

| Cue | Original path | What the exhibit substitutes |
| --- | --- | --- |
| Host | [Startup](../../src/main.py) registers [a configurable hotkey](../../src/hotkey.py) (`HOTKEY_TRIGGER`, default F9). It asks for a comment without requiring a wake word. | A caption, not a system keyboard hook. |
| Viewer | With `YOUTUBE_VIDEO_ID`, [the poller](../../src/youtube_chat.py) reads `!ai ` or `!chuks ` plus a question. It passes the author and query to the queue. It doesn't send a chat reply. | One fictional message, no connection to YouTube. |
| Reply | [The orchestrator](../../src/orchestrator.py) signals *thinking* before generation and *talking* on the first audio chunk. It returns to *idle* after playback. | Timed captions drive the [same state renderer](../../overlay/avatar.js), inline SVG and CSS animations. |

A trigger wasn't a guarantee of airtime. The five-place queue could fill, and playback
and a cooldown (eight seconds by default) could delay the next turn. The rehearsal
skips that queue. Its [script](../../overlay/rehearsal.js) runs only on `file:`; the
hosted OBS page still expects `/ws/avatar`. Serving these files over HTTP won't run the scene.

## Evidence and limits

- Both images are local Chromium captures, not footage of a stream. With networking
  disabled, the browser loaded five files from disk, opened no WebSocket and completed
  two `idle → thinking → talking → idle` cycles in about 16 seconds.
- Separately, with keyboard and YouTube clients stubbed, the Python handlers queued
  F9 and two mixed-case commands, ignored ordinary chat and empty commands, and
  dropped both kinds of trigger when full. No real hotkey was registered.
- To repeat the browser checks with Python Playwright and its Chromium binary already
  installed, run `python scripts/test_rehearsal.py`. It checks interruption during
  thinking and talking, replay, page shutdown on reload, and a hosted overlay with
  a fake socket. Playwright is not needed to play the scene.

No microphone, model, voice synthesis, OBS session, real chat, database or live
server was exercised. The screenshots demonstrate the overlay, not the availability
of the old services.
