"""Turning MusicBrainz genres ("dream pop", "grunge") into AST's AudioSet tags.

A song found by name has no audio here, only the genres people gave it on
MusicBrainz. To find catalog songs like it, those genres are translated into the
AudioSet genre tags that AST can hear in every catalog song.

MusicBrainz has ~2,000 genres and AudioSet ~50 music genres, so most genres map
to a broader tag ("shoegaze" -> rock music). The rules are plain keywords, read
top to bottom, so every mapping can be checked by eye. (Matching the names with
CLAP's text model was tried first: it put "grunge" next to electronic music and
"bebop" next to ambient, so it was dropped.)
"""

import re

# (keywords, AudioSet tags). A genre collects the tags of every rule it matches.
_RULES = [
    (r"hip hop|hip-hop|rap|trap|drill|grime|boom bap|crunk|phonk", ["Hip hop music"]),
    (r"metal|metalcore|grindcore|deathcore|djent", ["Heavy metal"]),
    (r"grunge", ["Grunge"]),
    (r"punk|hardcore|emo|screamo", ["Punk rock"]),
    (r"progressive rock|prog rock|prog", ["Progressive rock"]),
    (r"psychedelic|psych|acid rock|stoner rock", ["Psychedelic rock"]),
    (r"rock and roll|rock & roll|rock 'n' roll|rockabilly|doo-wop", ["Rock and roll"]),
    (r"rock|shoegaze|slowcore|britpop|new wave|grunge|emo|post-punk", ["Rock music"]),
    (r"indie|alternative|lo-fi|bedroom pop|dream pop|jangle pop|twee", ["Independent music"]),
    (r"r&b|rhythm and blues|rnb|new jack swing", ["Rhythm and blues"]),
    (r"soul|motown", ["Soul music"]),
    (r"funk", ["Funk"]),
    (r"disco", ["Disco"]),
    (r"reggae|dancehall|dub|rocksteady", ["Reggae"]),
    (r"ska", ["Ska"]),
    (r"bluegrass", ["Bluegrass"]),
    (r"country|americana|honky tonk|outlaw|western swing|alt-country", ["Country"]),
    (r"blues", ["Blues"]),
    (r"swing|big band", ["Swing music"]),
    (r"jazz|bop|bebop|ragtime|dixieland", ["Jazz"]),
    (r"folk|singer-songwriter", ["Folk music"]),
    (r"gospel", ["Gospel music"]),
    (r"christian|worship|ccm", ["Christian music"]),
    (r"opera|operetta", ["Opera"]),
    (r"classical|baroque|symphony|symphonic|chamber music|orchestral|choral|renaissance|medieval|minimalism",
     ["Classical music"]),
    (r"house", ["House music"]),
    (r"techno", ["Techno"]),
    (r"dubstep|brostep|riddim", ["Dubstep"]),
    (r"drum and bass|drum & bass|drum n bass|jungle|liquid funk|neurofunk", ["Drum and bass"]),
    (r"\w*trance", ["Trance music"]),
    (r"ambient|drone", ["Ambient music"]),
    (r"new age", ["New-age music"]),
    (r"edm|electro\w*|synth\w*|idm|glitch|breakbeat|chiptune|vaporwave|downtempo|"
     r"trip hop|big beat|uk garage|bass music|footwork|hardstyle|eurodance|industrial", ["Electronic music"]),
    (r"dance|club", ["Dance music"]),
    (r"\w*pop", ["Pop music"]),
    (r"latin|salsa|bossa nova|samba|tango|reggaeton|cumbia|bachata|merengue|mpb|forró", ["Music of Latin America"]),
    (r"salsa", ["Salsa music"]),
    (r"flamenco", ["Flamenco"]),
    (r"afro\w*|african|highlife|soukous|mbalax|amapiano|gqom|kwaito", ["Music of Africa"]),
    (r"afrobeat", ["Afrobeat"]),
    (r"arabic|middle eastern|turkish|persian|klezmer|raï|dabke", ["Middle Eastern music"]),
    (r"bollywood|filmi|bhangra", ["Music of Bollywood"]),
    (r"carnatic", ["Carnatic music"]),
    (r"hindustani|indian|j-pop|k-pop|c-pop|mandopop|cantopop|enka|city pop|gamelan|anime", ["Music of Asia"]),
    (r"soundtrack|film score|cinematic", ["Soundtrack music"]),
    (r"video game|chiptune|vgm", ["Video game music"]),
    (r"christmas", ["Christmas music"]),
    (r"children's|nursery", ["Music for children"]),
    (r"a cappella|a capella|barbershop", ["A capella"]),
    (r"traditional|celtic|irish folk|scottish folk|nordic folk|sea shanty", ["Traditional music"]),
]
# Keywords match whole words: "rap" matches "pop rap" and "post-rap" but not "trap" (which has its own entry).
_COMPILED = [(re.compile(rf"(?<![a-z])(?:{words})(?![a-z])"), tags) for words, tags in _RULES]

# Every AudioSet tag the rules can produce (checked against AST's labels in the tests).
AUDIOSET_GENRES = sorted({t for _, tags in _RULES for t in tags})


def to_audioset(genre: str) -> list[str]:
    """AudioSet tags for one MusicBrainz genre, e.g. "dream pop" -> ["Independent music", "Pop music"]."""
    name = genre.lower().strip()
    out: list[str] = []
    for pattern, tags in _COMPILED:
        if pattern.search(name):
            out += [t for t in tags if t not in out]
    return out


def tag_weights(genres: list[tuple[str, float]]) -> dict[str, float]:
    """Weighted genres [(name, weight)] -> AudioSet tag weights that add up to 1.

    Each genre shares its weight among the tags it maps to, so a genre that maps to
    two tags doesn't count twice. Genres no rule knows are skipped.
    """
    weights: dict[str, float] = {}
    for genre, weight in genres:
        tags = to_audioset(genre)
        for tag in tags:
            weights[tag] = weights.get(tag, 0.0) + weight / len(tags)
    total = sum(weights.values())
    return {t: w / total for t, w in weights.items()} if total else {}
