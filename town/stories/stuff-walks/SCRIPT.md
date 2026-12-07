# In This Town: Leave Your Stuff on the Floor and It Walks Away

Format: "In This Town" short (original fiction, ~55-58 s, vertical 1080x1920, one-word captions, a cut every 1.5-3 s).
Status: daily afternoon short, 2026-12-07 (scheduled run). Script only: Blender's MCP server (localhost:9876) was not
running, so voice and render are on hold (voice not generated, no credits spent).
Earlier rules: lies shrink you (size), complaints bring a rain cloud (weather), no thank-you grows your hair (growth),
interrupting changes your colour (colour), "I'm bored" brings an animal home (animals). This one is an objects-come-alive
rule: the kid's stuff grows legs and the crowd of walking things grows every day until it joins the town parade.

## Script (~225 words)
In this town, anything you leave on the floor grows little legs and walks away. So everybody here is super tidy. Except Zoe.

On Monday, Zoe kicked off her sneakers by the door. Tap, tap, tap. They tiptoed down the hall and hopped out the window.

On Tuesday, she dropped her backpack in the classroom. It stood up, stretched, and marched right out of school. Her homework went with it.

By Thursday, her bedroom floor was covered. Socks. Books. A teddy bear. A whole box of crayons. That night, they all got up. Together.

On Saturday, it was the big town parade. The mayor waved. The band played. And right behind the band marched Zoe's stuff. Sneakers in front. Then the backpack. Then forty-two crayons, in a perfect line. The teddy bear was carrying a flag.

Everybody pointed. "Whose stuff is that?" Zoe's face went red. She stepped forward. "Mine. It's all mine."

She chased the sneakers. She grabbed the backpack. She scooped up every single crayon. Then she carried it all home and put it away. Shelves. Drawers. Hooks. Done.

Zoe flopped onto her bed, proud. Her room was spotless. Then her little brother walked in, munching a cracker, and dropped one crumb on the floor. The crumb stood up. And waved.

## Beats -> sets
| Beat | Lines | Set | Notes |
|---|---|---|---|
| Rule | "In this town... Except Zoe." | street (houses, trees) + bedroom | wide town street, a shoe walking past tidy neighbours; Zoe (scale 0.78, ponytail = hair_style long, yellow hoodie) |
| Sneakers | Monday | house hallway / front door (new set: hallway) | sneakers sprout stubby legs, tiptoe, hop out window |
| Backpack | Tuesday | classroom (exists) | backpack stands, stretches, marches past desks |
| Floor pile | Thursday | bedroom (exists) | socks, books, teddy, crayons on floor; night lighting, everything stands up |
| Parade | Saturday | parade street (new: main_street with bunting, band of 3 adults) | mayor (jacket + hat), band, then the stuff parade: sneakers, backpack, crayon line, teddy with flag |
| Own up | "Whose stuff is that?" "Mine." | parade street, close-ups | crowd pointing, Zoe red face (set_expr), steps forward |
| Fix it | chase, grab, scoop, put away | street -> bedroom | quick cuts: shelves, drawers, hooks |
| Twist | brother, crumb | bedroom | tidy room, brother (smaller kid, cap) drops crumb; crumb with legs stands up and waves (close-up, lens 34) |

New props needed in town/engine/sets.py: hallway, main_street/parade (bunting, band instruments), walking-object rig
(small cube legs that bob on a step cycle) for sneaker, backpack, sock, book, teddy, crayon, crumb.
