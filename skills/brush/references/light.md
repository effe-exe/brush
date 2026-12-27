# Light
**Light first.** One warm source, one cold rim, one ruling colour. If everything is lit, nothing is painted. Before adding a third lamp, turn one off and look.

The look is more light than brush. Four habits:

- **One warm lamp, one cold.** They come from different sides and meet on the subject. Two of the same warmth cancel out.
- **The strongest light is behind.** A rim that draws the outline separates the subject from the dark. No rim, no shape.
- **Dark is a colour.** Violet, deep teal, wine. `P.ambient()` gives the colour of everything the lamps miss: keep it under .6.
- **Two thirds stay quiet.** Bright and detailed only where people must look.

`P.light(name, at)`: `lantern` (warm, teal, magenta), `stage` (from above), `dawn` (low and orange), `storm` (cold, one ember side), `forge` (fire from below). They scale with `P.UNIT`.

**A lamp needs more power the further it is:** twice the distance, four times the power. For giants
start from 10,000 to 60,000; for a hand-sized thing from 20 to 200.

**Giants against small people:** light them separately. The people get their own small lamp and a rim, so they read against the dark legs of the giant. Behind the giant's head put a glow: `P.puff(..., solid=True)`.

Light painted by hand (`hand_light` in `P.mat`) sits on the object and stays when lamps move. Raise it to .8 on faces and big backs, lower it to .2 on polished metal.
