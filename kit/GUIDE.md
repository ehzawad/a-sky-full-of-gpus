# Illustrator's guide: "A Sky Full of GPUs"

A picture book that explains 120 real AI papers to someone who has never studied computing. Each picture sits across the full width at the top of a page, above the text. It must do two jobs: **stop the reader** (bold, colourful, beautifully composed) and **explain one idea** (after a 10-second look plus the caption, a 12-year-old gets the paper's main trick).

## Files
- Write the drawing script to `/home/user/sky-book/art/src/KEY.py`, output to `/home/user/sky-book/art/KEY.svg`.
- Start every script with: `import sys; sys.path.insert(0,'/home/user/sky-book/kit')` then `from kit import *`
- `s = Scene('KEY', 'PALETTE', title='short title', desc='one-sentence description for blind readers')` canvas is 1600 x 1000. Finish with `s.save('/home/user/sky-book/art/KEY.svg')`.
- Render and lint: `python3 /home/user/sky-book/kit/render.py /home/user/sky-book/art/KEY.svg` prints a lint report and writes a PNG to `/tmp/sky-book/renders/KEY.png`. **Open that PNG with Read and look at it.** Fix, re-render, look again. At least two looks per picture; keep going until you would put it in a printed book.
- Read `/home/user/sky-book/kit/kit.py` once: every method has a docstring. Prop names: `grep -i WORD /home/user/sky-book/kit/props_index.txt` (3,168 flat vector props: animals, food, tools, vehicles, people by job and skin tone, buildings, weather, science).

## Kit at a glance
Backgrounds: `sky(*cols) ground(col) rays hills mountains sun moon cloud tree water confetti dots road split(left,right) room window stage underwater space planet table`
Objects: `chip gpu rack doc screen tile book board shelf conveyor podium building gear magnifier burst funnel pipe seesaw prop`
Diagrams: `net tokens grid bars lines arrow` Text: `label tag speech ribbon`
Free drawing: `rect circle ellipse path poly line raw`, groups with `with s.at(x,y,scale,rotate,flip):`, fills with `s.grad(c1,c2,angle=90)` and `s.rgrad(...)`. Colours: `s.c.a s.c.b s.c.d` (accents) `s.c.sky[0..2] s.c.land1..3 s.c.ink s.c.paper`; helpers `mix lighten darken ink_on`.

## Composition
1. **One big idea, one big thing.** A main object or action fills 40 to 60% of the frame. No rows of small icons on an empty ground, no slide-like boxes and arrows.
2. **Fill the frame.** Foreground, middle, background. Things may be cropped by the edge. No dead area larger than about a fifth of the picture; an empty sky needs something happening in it.
3. **A scene, not a diagram.** Turn the mechanism into a place or an action: a kitchen, relay race, workshop, theatre, detective's desk, harbour, orchestra, garden, cutaway building, board game, airport, museum, coral reef, space, market, sports field, giant machine. Your two pictures must use clearly different settings.
4. **Big sizes.** Main props 220 to 520 units, not 80. Chip 180 to 420.
5. **Depth and light.** Light comes from the top left. Overlap things. Put flat shadows under objects standing on ground (`shadow=True`, or an ellipse).
6. **Draw what the kit lacks.** The central object of the metaphor should usually be drawn by you from paths, with a base colour, a darker right/bottom plane and a light edge, so that the picture is not an assembly of stock props.

## Colour
Saturated, joyful, full-bleed. Use the palette you are given, at least four clearly different hues, strong light/dark contrast between the main subject and what is behind it. Never a white or pale grey background. You may add natural colours (skin, wood, leaves, metal).

## Words in the picture
At most 6 labels and 35 words. Size 32 to 64 (never under 30). Plain words a child knows. No paper jargon unless it is the one new word the page teaches. No sentences: the caption does that. Text must sit on a calm area with strong contrast (use `tag`, `speech`, or `halo=`). Keep text 30+ units from every edge and off the main objects. The font lacks arrows and signs such as →, ≈, ≤; draw arrows with `arrow`.

## Truth
- The picture must show what the paper really does. If the metaphor would teach something false, change the metaphor.
- Numbers only if they are in the page text you were given, copied exactly. No invented charts, axes or percentages.
- Never draw or name the real professors or any real person. No logos, brand names, flags, religious symbols or weapons. People are props from the library or simple shapes, varied in skin tone and gender.

## Chip
Chip is the book's guide: a small GPU with a face and six memory blocks. Chip appears in most pictures **doing something in the story** (pushing, reading, cooking, measuring), not just waving at the reader. Vary pose, mood, hat, size and place. Chip's body colour can be any accent that stands out from the background. `flip=True` mirrors Chip. To put a real object in Chip's hands, ask the kit where they are: `L, R = s.hands(x, y, size, pose, flip)`, draw the object there, then `s.glove(*L, size)` and `s.glove(*R, size)` on top. For a gesture that no pose offers (writing, steering, hugging, chin on hand) use `arms=False` and draw both arms with `s.arm(...)` and `s.glove(...)`. `look=(5,3)` makes Chip look at something. Never leave Chip's hands empty next to an object Chip is supposed to hold.

## Hard rules (the linter checks some)
Vector only: no `<image>`, `<filter>`, blur, `<style>`, `<foreignObject>`, no xlink. File under 400 KB. No text overlaps, none off the edge, contrast 4.5 or better.

## Practical notes from the first illustrators
- Chip's soles are at about y + 0.825*size, so to stand Chip on a line at Y use y = Y - 0.825*size. `mood='focus'` can look angry; use 'think' or `look=` for calm concentration.
- The caption band directly under the picture is a very dark version of the palette's `land3`. Do not end the picture in that same dark color, or the two melt together.
- Crowds and repeated objects: define the shape once with `<g id="...">` in `s.defs` and place copies with `<use href="#...">`. Give the id a prefix from the KEY. Prefer solid mixed colors (`mix`) to many transparent shapes, and filled shapes to hairlines, which print badly.
- People in the prop library are busts seen from the front. For full figures or people from behind, draw simple ones (see `back()` and `side()` in /home/user/sky-book/art/src/primer-four.py).
- If a picture shows GPU types, use their fixed colors `GPU_COL` (H100 white, H200 yellow, GH200 mint, B200 pink, B300 orange-red).
- `s.grad` cannot fade to transparent; write such a gradient by hand into `s.defs` with `stop-opacity`.

## Before you finish, look at the final PNG and ask
Would a reader know what is going on within ten seconds? Is anything floating, colliding, cut off by accident, or upside down? Do hands meet the things they hold? Is there a boring empty area? Is any text sitting on a busy edge? Is it as good as the best page in a printed children's science book? If not, fix it.
