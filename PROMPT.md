# Four Seasons in Huizhou · Production prompt

*Consolidated reproduction prompt adapted from the production process. Scene instructions and technical decisions are grouped for reuse.*

Create a 60-second film about the historical region of Huizhou in southern Anhui, China. Give the viewer a path from an entire valley to the paper skin of one fish lantern. Tell the year through changes in the way water catches light. Start with a river of cloud, move through spring tea and summer rain, find dew on a rice ear, and finish on snow lit from a doorway.

Deliver 1,440 frames at 24 fps, 16:9, with a 3840 × 2160 master and stereo sound. Keep four equal chapters. Each has six cuts. Use the following times as shot starts in seconds. An asterisk marks a live-action insert to be licensed separately.

| Season | Shot starts and subjects |
| --- | --- |
| Spring | 0.000 village above morning cloud · 3.750 peach branch against a stepped gable · 5.625 paths through rapeseed · 8.125 curved rows of tea · 10.000 loose tea falling into a ceramic cup* · 11.875 a single boat on a river bend |
| Summer | 15.000 arched stone bridge and its reflection · 18.750 pink lotus* · 20.625 drops gathering on tiled eaves · 22.500 expanding rings on water* · 24.375 sunlight through bamboo · 26.875 aerial river valley after rain* |
| Autumn | 30.000 maple canopy and chalk-white walls · 33.750 rice heads in motion* · 35.000 dragonfly at a drooping ear of rice · 36.875 woven trays of squash and chilies on timber racks · 39.375 persimmons on a bare bough · 41.250 last amber light on the ridges |
| Winter | 45.000 the bridge under fresh snow · 48.750 red plum blossom · 50.625 blue alley with one warm threshold · 52.500 a translucent carp lantern · 54.875 aerial view of illuminated roofs* · 56.250 quiet village, amber windows, final title |

## Photography and movement

Generate the 18 stills individually. Use the image prompts in [plates.json](plates.json) where available. Fill the frame with low, inhabited buildings, weathered limewash, charcoal roof tiles, stone and timber. Keep the softly rounded hills and plausible eastern Chinese vegetation. Reserve monumental scale for the valley. Keep writing, seals and branding out of the generated images.

Estimate inverse depth for each still. Project it onto a dense grid in a perspective camera. Anchor skylines and roofs. Restrain parallax around the edges of petals and rice. Let the foreground drift a little faster than distant mountains. Use restrained lateral movement through foliage and a small upward roll beneath the bamboo. Carry the curve of the spring river into the arch of the summer bridge. Match a drop at the eaves to a live-action ripple. At 45 seconds, move through a cloud whose amber light cools to pearl blue.

For the fish, cut the silhouette away from its background. Bow the paper over the ribs and keep its pole grounded outside the bottom of the frame. Give its tail a slight delay as the frame sways. Place it in front of the preceding alley with falling snow at several distances. Let its internal glow suggest the warm roofs in the next cut. End in quiet snow.

## Type, sound and delivery

Set a small vermilion season seal beside each brushed Chinese chapter title. Use 春 with 云起徽州, 夏 with 青绿徽州, 秋 with 人间徽州 and 冬 with 梦回徽州. Set 四季徽州 over HUIZHOU · CHINA in the final shot. Composite the letters after camera motion blur. Keep the rest free of captions and narration.

Compose four eight-bar phrases in 6/8 at dotted quarter = 64. Use a small recurring melody across flute, plucked notes and bowed strings. Let birds, breeze, water and rain lead the eye into the next shot. Leave space behind the lantern. Fade the last note and the last image together.

Build a deterministic Python and GLSL renderer, a shot manifest with credits, a contact sheet, a standalone lantern preview and the full film. Inspect the 15, 30 and 45 second transitions at normal speed. Check roof stability, particle motion, subtitle legibility and audio sync. Credit generated imagery and licensed footage distinctly and describe this work as a poetic interpretation of the region.
