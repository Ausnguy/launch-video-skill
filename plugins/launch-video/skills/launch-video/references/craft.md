# Craft: what reads as premium, what reads as slop

## Picture
**Premium:**
- one hero object, black space, light that moves across metal, real UI with real numbers
- big type with negative tracking (-0.035 to -0.045 em), one idea at a time
- mono numerals for data
- colour used as meaning (green = up/you, red = down/rival, the brand colour for actions)

**Slop:**
- particle fields, lens flares, glowing grids, neon outlines, random floating icons
- stock "tech" gradients behind everything
- text that types itself letter by letter
- three-word slogans stacked over everything
- confetti, emoji, fake UI with lorem numbers
- logos that spin in 3D

**Hierarchy:** the eye goes to one thing per frame. If the screen UI and the type compete, move the device off-centre
(`sx` in the shot) and put the type in the empty half.

**Readability at feed size:** check stills at 540 px wide. Screen text under ~14 px there won't read. Put the key number in
the type layer too (as with the "150 trades vs 8" stat beside the phone).

**Give a rival or a comparison an identity:**
- a colour role
- a small icon or tag riding its line
- a live counter
- its own sound
- one dry line of copy

Without these it reads as "just another line on a chart".

**Real logos:** use the real company logos in the product UI where the product shows them (tickers, integrations). Never
put a real brand's device or trade dress in the 3D (use a generic slab phone).

## Motion
- Ease-out landings (bezier 0.16, 1, 0.3, 1), blur-in type (6 px → 0), and 10-14 px rises. Nothing bounces.
- Every beat change is motivated by the music: cuts and type hits on downbeats or beats, counters stepping on 8ths or 16ths.
- Never a dead stop, a black gap or a one-frame flash (see [rendering](rendering.md)).
- **The payoff:** let the number climb (≈14 frames), cross zero (red → green), pop 7 %, then bring in the comparisons
  one beat apart. Hold the close-up until the stats land, then pull back.

## Words (video and post)
**Banned:**
- "Introducing", "Revolutionize", "Unlock", "Elevate", "Seamless", "Game-changer", "In today's fast-paced world"
- "It's not X, it's Y"
- rhetorical-question hooks that answer themselves
- triads for rhythm
- em dashes in posts, 🚀 ✨ emoji
- "Here's what nobody tells you"

**Use:**
- specifics: real dates, real numbers, a named event
- short declaratives
- one dry joke placed after a fact
- the reader's own question ("Could you have made money in 2008?")
- a dare at the end ("Can you beat +40.3%?")

**Proof beats adjectives.** "150 trades, -38.5%" beats "the bot struggled".

## Truth checks before every render that shows data
List every number on screen, where it comes from (file, line, run), and its rounding. If the user's story needs a
better number than the data gives, say so and change the beat. Don't fake it.
