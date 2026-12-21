# In This Town: Everything You Draw Comes to Life

Format: "In This Town" short (original fiction, target ~80-90 s at 1.35x, vertical 1080x1920, one-word captions, a cut every 1.5-3 s).
Hero: Leo from town/engine/blocky.py (red hoodie, brown fringe, blue jeans), told in FIRST PERSON (no HERO_READY.md yet).
Status: script written 2026-12-15 (that run stopped: C: was full); produced as the 2026-12-20 morning short (the run started late, 19:57).
Voice: one Adam take (909 credits), tightened 0.35 s, 1.35x with pitch: 83.0 s. The narration as recorded is in script.txt. 68 cuts, 24 fps, 720x1280 upscaled.
Props are in drawings_props.py (dragon, eraser, crayons, papers, Scribbles, toothy cat, runaway mustache).
Earlier rules: lies shrink, complaints rain, no thank-you hair, interrupt colour, bored animals, stuff walks, whistle snow,
shadow walks, hum plants, brag head, door gravity, five-more-minutes freeze, not-me copies, scared white hair.
This one is "objects coming alive": every finished drawing pops off the paper. Not on the big channels' list
(lie-shrink, age swap, strings, steps, planets, magnets, alphabet).

Loophole: drawings never go away... unless something erases them. The only crayon left is WHITE, the colour of an eraser,
so Leo draws a giant eraser and it rubs the dragon out.

## Script (~360 words)

In this town, everything you draw comes to life.

You see, the second you finish a drawing, it pops right off the paper. Poof! And it never, ever goes away.

So nobody here draws much. Kids colour with their eyes shut, so nothing ever gets finished. The art teacher only lets us draw rocks. And my grandpa once doodled a mustache on a poster. It's still following him around.

But me? I loved drawing. When I was little, I drew a dog. Poof! That's Scribbles. He has five legs, because I couldn't count yet.

Then, on my tenth birthday, my little sister Mia found my crayons.

She was three. First, she drew a cloud. Poof! A purple cloud, raining grape juice all over the kitchen.

Then she drew a cat. Poof! It had twelve teeth. And it bit the toaster.

Then she drew the biggest thing she knew.

A dragon.

Poof!

It was as tall as our house. Orange. Wobbly. And very, very hungry.

It ate the mailbox. Crunch. It ate the fence. Crunch, crunch. Then it looked down... at Mia.

I grabbed the crayon box. Red, broken. Blue, broken. Green, broken. Only one crayon left.

White.

White doesn't even show up on paper! I drew a sword. Nothing. A shield. Nothing.

The dragon opened its mouth. Mia was right under it.

Five. Four. Three.

And that's when I saw it. The rule says drawings never go away. Unless something rubs them out. And you know what colour an eraser is?

White.

I drew the biggest eraser in the world. Poof!

It hopped off the paper. Squeak. Squeak. Squeak.

The dragon's tail? Gone. Its wings? Gone. Its big hungry mouth? Gone.

Then it rubbed out the grape cloud. And the twelve-tooth cat. And it gave the toaster back.

Mia hugged me so hard, my crayon snapped in half.

Now every kid in town keeps a white crayon in their pocket. Just in case.

And Mia? She only draws erasers now.

Scribbles hides under the bed every time she picks one up.

## Beats -> sets

| beat | time (approx) | set | cast / props / on-screen |
|---|---|---|---|
| 1 rule | 0-3 s | town street | Leo holds up a drawing; a paper sheet; doodle bird pops out (Poof! burst) |
| 2 how / cost | 3-8 s | street | "TOWN LAW: NO UNFINISHED DOODLES... OR FINISHED ONES" sign; doodle bird stays forever |
| 3a eyes shut | 8-11 s | classroom | kids at desks with eyes closed (set_expr closed), crayons |
| 3b rocks | 11-14 s | classroom | teacher points at board with grey blocks "DRAW: ROCKS ONLY" |
| 3c mustache | 14-18 s | street | Grandpa walking, a floating black mustache prop trailing him |
| 4 Scribbles | 18-25 s | bedroom | Leo + five-legged doodle dog (dog() with extra leg, crayon-flat colours) |
| 4 birthday | 25-29 s | kitchen | party hat on Leo, cake, crayon box on table, Mia (small kid, pigtails/bun) |
| 5 cloud | 29-34 s | kitchen | raincloud() tinted purple over the table |
| 5 cat | 34-38 s | kitchen | cat() with a row of white teeth, toaster prop |
| 5 dragon reveal | 38-45 s | backyard / street | big orange blocky dragon, low-angle wide, house behind it |
| 5 eats | 45-50 s | street | mailbox and fence chunks vanish, "Crunch" |
| 5 looks at Mia | 50-53 s | street | over-the-shoulder from dragon down to Mia (worried) |
| 5 crayons | 53-59 s | close-up table | crayon box, broken red/blue/green crayons, one white |
| 5 white fails | 59-64 s | close-up | blank paper, Leo frustrated |
| 5 countdown | 64-68 s | street | dragon mouth open over Mia, big "5 4 3" on screen |
| 6 loophole | 68-74 s | close-up | Leo realises (shock->grin), the white crayon held up |
| 6 eraser | 74-82 s | street | giant pink-and-white block eraser hops, dragon parts scale to 0 in order: tail, wings, head |
| 6 cleanup | 82-86 s | kitchen | purple cloud and cat scale away, toaster returns |
| 7 hug | 86-89 s | street | Mia hugs Leo, crayon snaps |
| 7 ending | 89-95 s | schoolyard | kids pull white crayons from pockets |
| 7 tag | 95-100 s | bedroom | Mia drawing; Scribbles peeks from under the bed (end) |

New props needed in town/engine/sets.py: paper_sheet, crayon (colour, broken flag), crayon_box, doodle_dog (5 legs),
dragon (big, orange, blocky, wing + tail parts separately named so they can be erased), eraser (giant hopping block),
mustache, mailbox, picket fence, town-law sign, poof burst. Reuse: classroom, bedroom, kitchen, raincloud (purple), cat, big_cake, party_hat.
