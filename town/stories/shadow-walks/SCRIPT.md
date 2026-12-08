# In This Town: Stay Up Past Bedtime and Your Shadow Walks Away

Format: "In This Town" short (original fiction, ~55-58 s, vertical 1080x1920, one-word captions, a cut every 1.5-3 s).
Status: daily morning short, 2026-12-08 (scheduled run). Script only: Blender's MCP server (localhost:9876) was not
running, so voice and render are on hold (voice not generated, no credits spent).
Earlier rules: lies shrink you (size), complaints bring a rain cloud (weather), no thank-you grows your hair (growth),
interrupting changes your colour (colour), "I'm bored" brings an animal home (animals), stuff on the floor walks away
(objects alive). This one is a light/shadow rule: the kid's shadow comes alive, causes chaos around town, and finally
breaks the town's giant sundial at the noon festival.

## Script (~225 words)
In this town, if you stay up past bedtime, your shadow gets grumpy and walks away. So everybody here goes to bed on time. Except Theo.

On Monday, Theo read comics under his blanket until midnight. In the morning, his shadow was gone. Just... gone.

At breakfast, Mom frowned. "Theo, where's your shadow?" Theo shrugged. "Sleeping in?"

It wasn't. It was at school. Sitting at Theo's desk. Answering every question. Wrong.

At lunch, the shadow stole three puddings. Everybody blamed Theo.

On the street, it tripped the mailman, spooked a dog, and drew a moustache on the mayor's poster.

Then came the big Sundial Festival. At noon, the whole town watches the giant sundial. When its shadow hits twelve, the party starts.

But Theo's shadow climbed right on top of it. Now the sundial's shadow pointed the wrong way. Nobody knew what time it was. The band stopped. The balloons drifted off. The cake just sat there.

Theo marched up. "Okay. It's my fault. I'll go to bed on time. Every night. Promise."

The shadow looked at him. Then it yawned. And slid back under his feet.

That night, Theo was in bed at eight o'clock sharp. Lights out. Eyes shut.

But his little sister Mia was still awake. And her shadow was already climbing out the window.

## Beats -> sets
| Beat | Lines | Set | Notes |
|---|---|---|---|
| Rule | "In this town... Except Theo." | street (houses, trees) at dusk -> bedroom | town windows going dark one by one; Theo (scale 0.78, spiky hair, blue hoodie) |
| Night | Monday, comics till midnight | bedroom (exists), night | blanket tent with a torch glow; clock at 12 |
| Gone | "In the morning... gone." | bedroom, day | sun beam on floor, Theo has no shadow (shadow-catcher off for him); the flat-black shadow figure slips out the door |
| Breakfast | Mom, "Sleeping in?" | kitchen (new set: kitchen with table, window) | Mom (sweater, bun) points at the empty floor |
| School | desk, wrong answers | classroom (exists) | shadow figure in Theo's seat, hand up; teacher facepalm |
| Lunch | three puddings | cafeteria (new: long tables, pudding cups) | shadow sneaks puddings; kids glare at Theo |
| Street | mailman, dog, moustache | street + poster wall | mailman (cap, jacket) trips; dog jumps; poster of a fictional mayor gets a scribbled moustache |
| Festival | Sundial Festival, noon | town square (new: giant sundial, bunting, band of 3, balloons, cake table) | wide establishing with crowd; haze only on the wide |
| Chaos | shadow on the sundial | town square | the dial's shadow swings the wrong way; band freezes, balloons float up, cake close-up |
| Own up | "It's my fault... Promise." | town square, close-ups | Theo steps forward; set_expr sorry -> determined |
| Return | yawn, slides back | town square | shadow figure yawns, sinks flat and re-attaches under Theo's feet |
| Twist | 8 o'clock, Mia's shadow | bedroom night -> Mia's window | Theo asleep; cut to Mia (smaller kid, long hair, pyjama tee) with a torch; her shadow climbs out the window (close-up, lens 34) |

New pieces needed in town/engine/sets.py: kitchen, cafeteria, town_square with a giant sundial (gnomon + dial ring),
balloons, cake table. Shadow figure = character(...) with a flat-black matte material, scaled thin on Y (0.15) so it
reads as a cut-out shadow; animate it walking upright when detached and lying flat on the ground when attached.
