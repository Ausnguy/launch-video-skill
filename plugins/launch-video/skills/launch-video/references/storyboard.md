# Storyboard and beat map (gate G2)

The music decides the edit. Run `python scripts/audio_analyze.py <track> work/` first and read `music.json`. Then
check one downbeat by ear, or against a visible hit in the track's waveform. The estimate can be off by half or
double time, and by about 10-20 ms at the end of a 20 s track. Pin `bpm` and `first_downbeat_s` in `timeline.js`.

## Story spine (20-25 s at 100-130 BPM is about 9-11 bars)
| Bar | Job | Rule |
|---|---|---|
| 0 (pre-roll) | Hook frame = thumbnail | The headline asks the viewer's question. The song starts here, muffled. |
| 1 | The inciting moment, on the first downbeat | The biggest visual event of the opening (news slam, error, crash). The music opens here. |
| 2 | "What do you do?" plus what the product is | One line of plain value prop under the question (what it is, what it costs, that it is real data) |
| 3-5 | The user acts | A visible touch, typing, a confirmation; real UI states, real numbers |
| 5-7 | Stakes, or a rival | A comparison (bot, market, old way) with its own identity, colour, counter, sound and a dry joke |
| 7 | Break | Dim, one sentence of thesis, a building sound |
| 8 | Drop / payoff | The result climbs and lands; bars and stats arrive on beats |
| 9 | End card | Name, a dare ("Can you beat +40.3%?"), options or variants, QR plus link |
| 10 | Loop back | Glide back to the hook frame; hold the headline about 1 s |

Shot length defaults to 1 bar. Never split a bar into shots that are under 0.8 s each, unless it's a deliberate whip.
Leave a shot only on a downbeat or with a motivated whip.

## Board template (fill one row per bar; this is what the user approves)
| Bar | Time | Shot (camera move) | Screen state (real data) | On-screen words | Sound | Why this shot exists |
|---|---|---|---|---|---|---|
| 0 | 0.0-1.9 | hero, slow push | final result | "Could you have ...?" | song intro, muffled; ticks | hook |

## Copy rules for the type layer
- One idea on screen at a time, 2-7 words, 80-100 px at 1080 wide. A supporting line can be 36-40 px and grey.
- Readable time: words ÷ 4 + 0.5 s. If a beat can't hold that long, cut words rather than speeding up.
- The headline is a real question or a specific claim. Never "Introducing ...", "Revolutionize ...", "Unlock ...".
- Numbers carry the persuasion. Show them big, in mono, with sign and colour (green up, red down), and land them on a beat.
- One dry joke at most, placed right after a stat that sets it up ("It's not going great." under a losing bot).

## Key stills to render for G2 (use `npm run still -- --frame=N` and `video_qa.py sheet`)
Hook frame (= thumbnail) · inciting moment · the user's action · the rival · the payoff · end card. Show them as one
contact sheet with the board. Ask: "Story, words and look OK? Anything you would cut?"
