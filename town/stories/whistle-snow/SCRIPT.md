# In This Town: Whistle Indoors and It Starts to Snow

Format: "In This Town" short (original fiction, ~55-58 s, vertical 1080x1920, one-word captions, a cut every 1.5-3 s).
Status: daily afternoon short, 2026-12-08 (scheduled run). Script only: Blender's MCP server (localhost:9876) was not
running, so voice and render are on hold (voice not generated, no credits spent).
Earlier rules: lies shrink you, complaints bring a rain cloud, no thank-you grows your hair, interrupting changes your
colour, "I'm bored" brings an animal, stuff on the floor walks away, staying up late sets your shadow loose.
This one is a weather-indoors rule: whistling inside makes it snow *inside*, and the snow grows with every tune until
it buries the town's Summer Fair.

## Script (~220 words)
In this town, if you whistle indoors, it starts to snow. Inside. So nobody whistles indoors. Except Juno.

Juno just learned to whistle. And Juno could not stop.

At breakfast, she whistled one tiny note. A snowflake landed in her cereal. Then ten. Then a hundred. Dad's coffee froze solid.

"Juno," said Dad. "Were you whistling?" Juno shook her head. And whistled.

At school, she whistled during the spelling test. Snow piled on every desk. The teacher made a snowman. By accident.

In the library, she whistled one more song. A real blizzard. Books flapped like birds. The librarian wore mittens.

Then came the big Summer Fair, in the town hall. The hottest day of the year. Lemonade. Ice pops. A giant sunflower contest.

Juno was so excited, she whistled the whole way in.

The sky inside the hall turned grey. Snow buried the sunflowers. The lemonade turned into slush. The mayor slid across the floor on his belly.

Everybody turned to Juno.

She took a deep breath. "It was me. I whistled. I'm really sorry."

Then she pushed open the big doors, stepped outside into the sunshine, and whistled the loudest, happiest song of her life.

Nothing happened. The snow inside melted.

Everybody cheered.

Then, behind her, her baby brother puckered his lips. And went, "Fwee."

## Beats -> sets
| Beat | Lines | Set | Notes |
|---|---|---|---|
| Rule | "In this town... Except Juno." | street (houses, trees), sunny | wide, then push in on Juno's house window |
| Learns | "Juno just learned to whistle" | bedroom (exists) | Juno (scale 0.78, curly hair, yellow tee) puckered lips (set_expr whistle = small "o" mouth) |
| Breakfast | cereal, coffee freezes | kitchen (new: table, window, fridge) | snow particles from ceiling; Dad (sweater, short fringe) with mug, frost material swap |
| Denial | "Were you whistling?" | kitchen close-ups | shake head, then whistle; snow burst |
| School | spelling test, snowman | classroom (exists) | white drifts (flattened spheres) on desks; teacher next to a snowman |
| Library | blizzard, flapping books | library (new: shelves, reading table) | books as flapping box props; librarian with mittens; haze only on the wide |
| Fair | Summer Fair intro | town hall (new: room with ceiling, bunting, lemonade stand, sunflowers) | warm light; establishing wide |
| Whistles in | "whistled the whole way in" | town hall entrance | Juno walking, music-note particles |
| Chaos | grey sky, slush, mayor slides | town hall | light shifts cold; snow over sunflowers; fictional mayor (top hat, jacket) sliding, posed flat |
| Own up | "It was me... sorry." | town hall close-ups | set_expr sorry; crowd stares |
| Outside | whistles in the sunshine | town hall doors -> street | doors open to bright sun; big whistle, nothing falls |
| Melt | snow melts, cheer | town hall | drifts shrink; crowd arms up |
| Twist | baby brother "Fwee" | town hall doorway | toddler (scale 0.55, cap) behind Juno, close-up lens 34, a single snowflake falls on his nose |

New pieces needed in town/engine/sets.py: kitchen, library, town_hall (room() with ceiling), snow emitter / drift props,
sunflowers, lemonade stand, snowman. Snow = small white spheres animated falling with seeded positions in _state(f).
