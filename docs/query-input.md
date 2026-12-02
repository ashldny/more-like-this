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

## Update (2026-12-02): name search instead of the microphone

The microphone was dropped: too much work for what it adds. Instead you **pick a song by name**, and results come
from what people do and say about it, not from its audio:

- **Finding the song:** [MusicBrainz search](https://musicbrainz.org/doc/MusicBrainz_API/Search). It returns every
  recording with those words, covers included, so [ListenBrainz](https://listenbrainz.org) play counts pick the
  original. MusicBrainz "works" (songs as written) find originals that a plain title search buries.
- **Well-known results:** ListenBrainz's similar artists (artists played in the same listening sessions) and their
  most played songs. These songs have no audio here; they link out to YouTube and Spotify searches.
- **Archive results:** the song's MusicBrainz genres, mapped to AST's AudioSet genre tags
  ([`genres.py`](../src/more_like_this/genres.py)), matched against what AST hears in each archive song.

Terms, checked 2026-12-02: free. Searching and similar artists need no account, but during testing ListenBrainz started refusing an artist's top songs without a token ("Due to bad actors and AI scrapers…"), so a free ListenBrainz account token (`MLT_LISTENBRAINZ_TOKEN`) is needed for the full list of well-known songs. MusicBrainz core data is CC0; its genres and tags are
CC BY-NC-SA 3.0 (fine while the app is non-commercial). ListenBrainz data is CC0. Every request must carry a
User-Agent naming the app and a contact (`MLT_USER_AGENT`), MusicBrainz asks for about one request a second, and
some ListenBrainz endpoints (radio, metadata lookup) now need a token because of AI scrapers, so the app avoids them.
The similar-artists data comes from ListenBrainz's "labs" API, which is less stable than its main API.
Shazam-style recognition of uploads (AcoustID) is a possible later step: free for non-commercial use, needs a key.

## Update (2026-12-03): suggestions, links, Last.fm and previews

Borrowed from [ilovethattrack.app](https://ilovethattrack.app), checked 2026-12-03:

- **Suggestions while typing:** the [iTunes Search API](https://performance-partners.apple.com/search-api). Free, no
  key, about 20 requests a minute per user. It allows pages on other sites to call it, so each visitor's browser asks
  Apple directly and our server's limit isn't shared by everyone.
- **30-second previews of well-known songs:** the same API's `previewUrl`, played in the page. Apple allows previews
  to promote the music, shown next to a link to the song on Apple Music; that link sits beside every preview. They
  are only played to people, never fed to our model (the earlier finding above still stands).
- **Pasted links:** Spotify's and YouTube's public oEmbed link previews (no key), and for Apple Music links the
  iTunes lookup. Only the song's name is read. The server builds the request to those services itself and never
  fetches the pasted address, so a link can't make our server visit other sites. Spotify's preview has only the
  title, so the page then offers the iTunes suggestions for it.
- **Last.fm similar tracks** (`track.getSimilar`): free API key, non-commercial use only
  ([terms](https://www.last.fm/api/tos)). The key lives in `MLT_LASTFM_KEY`, outside git.
