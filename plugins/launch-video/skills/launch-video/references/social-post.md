# The social post

The video gets the stop; the post gets the click. Ask three things first:
- the voice (polished, nonchalant or dry, or a mix: a dry top and a sincere thank-you is common)
- whether it should feel like a product or a project
- who to thank, and for what specifically

## Structure (LinkedIn shows about 2 lines before "see more")
1. **Hook, 2 lines.** A tiny story with an open loop and one hard number. Real examples that worked:
   - "we gave a trading bot $100k and sent it back to 2008 / by new year's it had made 150 trades and lost $38,481"
   - "we sent a trading bot back to 2008 with $100k. / 150 trades later it was down 38%. / i made 8. up 40%."
2. **The payoff,** in one short line.
3. **What it is,** in one or two plain sentences, written like a product ("that's <product>. pick a real crash, trade it blind,
   see if you'd have made it."). Then what's included, as a sentence, not a bulleted feature dump.
4. **Credit,** short and equal. Name everyone in one line. Glaze the group, not one person over the others, and add a dry
   self-own if the voice allows ("i mostly made this post").
5. **A personal thank-you** with one specific reason ("for the <specific help> and for <one wry, true detail>").
6. **A two-to-five-word close** plus the link ("pick your favorite financial disaster.").

## Voice rules
- **Nonchalant / X-poster:** lowercase, short lines, no exclamation marks, dry sarcasm, and confidence by understatement.
  Names stay capitalised so @-tags work.
- **What made the user say "this sounds like AI":**
  - polished parallel lists of each person's role
  - "I'm grateful for every one of them" / "On a real note"
  - "Here's", "Turns out" used twice
  - stat dumps (pages, lines of code, test counts)
  - "for an MIS class" bragging
  - movie references the audience may not know
  - em dashes
  - "drop your score in the comments" engagement bait
- **What read as "trying too hard":** feature bullet lists, metrics walls, two jokes in a row.
- **Every fact verifiable:** dates, returns, counts. Round the way a person would (38 %, 40 %).

## Formatting that survives the paste
LinkedIn strips blank lines on paste. Put an invisible U+2800 character on each blank line and use CRLF line endings,
then copy to the clipboard (PowerShell):
```powershell
$t = Get-Content -Raw -Encoding UTF8 post.txt; $b = [string][char]0x2800
$l = ($t.TrimEnd() -split "`r?`n") | % { if ($_.Trim() -eq "") { $b } else { $_ } }; Set-Clipboard -Value ($l -join "`r`n")
```
On macOS, do the same with Python and `pbcopy`. Save `post.txt` next to the video, and tell the user to type @ before each
name so the tags link.
