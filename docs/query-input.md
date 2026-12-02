# How users give us a song (Phase 4 research)

Checked 2026-12-02. Not legal advice; re-check the terms before launch.

The model needs **audio** of the query song. The plan was: Spotify link / YouTube link / typed name
→ find title and artist → fetch a legal 30-second preview → embed it. The terms of every preview
source we checked rule that out.

## Preview sources

| Source | Can we get a 30 s preview? | Can we feed it to our model? |
|---|---|---|
| **Deezer API** | Yes, but only playable to users through the Deezer widget | **No.** [Developer terms](https://developers.deezer.com/termsofuse) (updated 27 Oct 2026) forbid using any content with AI systems, forbid local copies, require approval, and allow non-commercial use only |
| **Spotify Web API** | Mostly no: `preview_url` is [deprecated for new apps](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api) (Nov 2024) and returns null | **No.** The [Developer Policy](https://developer.spotify.com/policy/) forbids ingesting Spotify content into any ML/AI model |
| **iTunes Search API** | Yes (`previewUrl`), no key, ~20 requests/min | **Unclear, likely no.** The [docs](https://performance-partners.apple.com/search-api) say previews are only for promoting store content |
| **YouTube** | Downloading or ripping audio breaks YouTube's terms | **No** |

## What *is* fine

- **Identifying a song from a link** (title and artist only, no audio). The
  [Spotify oEmbed API](https://developer.spotify.com/documentation/embeds/reference/oembed) and YouTube's oEmbed
  endpoint return the title without an API key. That's useful for showing "you searched: …", but doesn't give us audio.
- **Audio the user provides themselves**, used once and not stored:
  1. **Upload a file** (already planned).
  2. **"Let it listen"**: the user plays the song (Spotify, YouTube, the radio…) and the browser records ~15 s from the
     microphone, like Shazam. Works with any song in any app. Adds room noise, so we should measure how much it hurts
     the matches.

## Decision (2026-12-02)

Phase 4 supports **upload** and **record from microphone**, with the same backend endpoint (both are just audio).
A pasted link or typed name only fills in the display title, and the UI asks the user to play it.

For a future "type a mainstream song name" feature without audio, the candidate is
[AcousticBrainz](https://acousticbrainz.org/): millions of recordings with pre-computed audio features, CC0-licensed
(no longer collecting new data since 2022),
looked up by MusicBrainz ID. Its features aren't CLAP embeddings, so it would need its own model; that's a later phase.
