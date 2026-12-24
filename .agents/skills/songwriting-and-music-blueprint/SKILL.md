---
name: songwriting-and-music-blueprint
description: >-
  Transform raw prose, stories, briefs, or themes into singable Thai/English/bilingual
  lyrics (6-9 syllables/line Thai prosody, Universal Metatags), 4/4 bar timing Energy Maps,
  and ACE-Step ready tags/lyrics payloads while enforcing copyright safety.
---

# Songwriting & Music Blueprint Skill

Synthesized and upgraded from `vibe-music-producer`: `thai-prose-songwriter`, `universal-lyricist`, and `lyrics-to-song-blueprint`, tailored for `workflows/aud_acestep_song.json` and beat-synced video editing in `vibe-multimedia-maker`.

---

## 1. 4-Step Thai Prose-to-Song Workflow

```mermaid
flowchart LR
    W1["<b>1. Content Analysis</b><br/>Core Message + Mood<br/>Suggested Genre & BPM"] --> W2["<b>2. Structural Mapping</b><br/>Assign facts to sections<br/>Intro/Verse/Pre/Chorus/Bridge"]
    W2 --> W3["<b>3. Lyric Generation</b><br/>Title + Genre + BPM<br/>6-9 syllables/line + Rhymes"]
    W3 --> W4["<b>4. Verification</b><br/>Meaning Preservation Table<br/>Source vs Lyric Line"]
```

1. **Content Analysis**: Extract the non-negotiable **Core Message**, emotional tone, and target genre/BPM (auto-select genre matching mood if unspecified).
2. **Structural Mapping**: Assign every key idea from the user's prose to `[Intro]`, `[Verse 1]`, `[Pre-Chorus]`, `[Chorus]`, `[Verse 2]`, `[Bridge]`, `[Outro]` so nothing important is lost.
3. **Lyric Generation**:
   - Control Thai prosody to **6-9 syllables per line** (matching paired lines within `+/- 1-2` syllables) so singing locks naturally onto 4/4 or 6/8 bars.
   - Use **vowel rhymes** across line endings and **consonant/internal rhymes** inside lines for flow.
   - **1 line = 1 vocal breath phrase**; favor natural spoken Thai over stiff literary connectors.
4. **Meaning Preservation Verification**: Close with a concise table proving every key point from the source text appears in a specific lyric section:

| Key Idea from Source | Section | Reflecting Lyric Line |
| :--- | :--- | :--- |
| `<Core point 1>` | `[Verse 1]` | `<lyric phrase>` |
| `<Main Core Message>` | `[Chorus]` | `<hook phrase>` |
| `<Resolution / takeaway>` | `[Bridge]` / `[Outro]` | `<closing phrase>` |

---

## 2. Universal Metatags & Vocal Direction (ACE-Step Ready)

Map directly into `workflows/aud_acestep_song.json` (`6.inputs.tags` and `6.inputs.lyrics`):
- **`6.inputs.tags`**: Comma-separated genre, mood, key instruments, vocal timbre (describe recording technique, NEVER real artist names), and BPM. Example: `"warm thai indie pop, acoustic guitar, soft Rhodes piano, intimate breathy female vocal, 92 bpm"`.
- **`6.inputs.lyrics`**: Use bracketed section headers `[Intro]`, `[Verse]`, `[Pre-Chorus]`, `[Chorus]`, `[Bridge]`, `[Outro]` (or `[inst]` for pure instrumental), and parentheses `(ad-lib / echo)` for backing vocals.

| Tag | Role | BPM Pacing Guidance |
| :--- | :--- | :--- |
| `[Intro]` | Establish sonic hook & mood | Slow (`60-85 BPM`): long open vowels, breathing space |
| `[Verse]` | Set scene & narrative | Mid (`90-118 BPM`): crisp conversational phrasing |
| `[Pre-Chorus]` | Build harmonic tension | Fast (`>122 BPM` / Rap): short tight syllables |
| `[Chorus]` | Peak emotional & melodic hook | Keep line syllable counts symmetrical |
| `[Bridge]` | Contrast chord/perspective | Half-time drop or stripped arrangement cue |
| `[Outro]` | Resolve motif / loop-ready ending | Clean ring-out or gentle fade |

---

## 3. Genre-Adaptive Lyric Rules

| Genre | Lyric & Rhyme Emphasis |
| :--- | :--- |
| **T-Pop / K-Pop / Modern Pop** | Catchy outer vowel rhymes, playful consonant hooks, light bilingual hook phrases |
| **Thai Indie / Dream Pop** | Conversational imagery, open elongated vowels (`-า`, `-ี`, `-อย`, `-าว`) |
| **Lo-fi / R&B / Neo-Soul** | Short intimate lines, internal rhymes, soft melodic repetition |
| **Hip-Hop / Trap** | Multisyllabic rhymes, pocket cadence, leave rhythmic space for 808s |
| **Rock / Punk** | Crisp closing consonants (`กบ`/`กด`/`กก`) in verses; wide open vowels in `[Chorus]` |
| **Luk Thung / Mor Lam** | Traditional *klon* structure with vowel space for vocal vibrato/ornaments |
| **Jazz / Acoustic Folk** | Warm narrative storytelling, swung phrasing, gentle imagery |

---

## 4. Bar Timing Formula & Energy Map (For Beat-Synced Video)

Calculate exact 4/4 bar duration to align `Phase 3B` video shots cleanly with musical phrasing:

$$T_{\text{bar}} = \frac{240}{\text{BPM}} \text{ seconds}$$

Example: At `120 BPM`, `1 bar = 2.0s` (`8 bars = 16.0s`).

| Time Window | Section | Energy (`1-5`) | Key Instruments | Visual Cut Role |
| :--- | :--- | :--- | :--- | :--- |
| `0:00 - 0:12` | `[Intro]` | `2/5` | Pad, rain foley, soft motif | Establishing wide frame |
| `0:12 - 0:28` | `[Verse 1]` | `3/5` | Groove, bass, lead vocal | Medium narrative shots |
| `0:28 - 0:36` | `[Pre-Chorus]` | `4/5` | Riser, snare build | Faster crossfades / push-in |
| `0:36 - 0:52` | `[Chorus]` | `5/5` | Full arrangement, wide harmonies | Peak hero motion shots |
| `0:52 - 1:00` | `[Outro]` | `2/5` -> `1/5` | Acoustic ring-out / fade | Pull-back closing frame |

---

## 5. Copyright & Integrity Guard
- NEVER copy copyrighted lyrics or melodies.
- NEVER include real artist/band names in `tags` or `lyrics`.
- NEVER claim generated tracks are `"100% copyright-free"` or `"guaranteed monetizable"`.
