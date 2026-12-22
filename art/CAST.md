# The cast: models and what is rendered from them

`art/cast.py` builds every figure from simple solids in Blender and photographs it from five sides. The other three sides are mirrored on the watch. The figures are small on the screen (a grown-up is about 100 pixels tall), so shape and colour do the work, not detail.

## Look

Chunky toy people: big round heads, small bodies, mitten hands, dots for eyes. They are kin to Pip in monkeyjump's `demos/tilewind/art/pip.py` (its `limb`, `lathe` and `ball` helpers are the way to build them), and they are the same people as the portraits described in [images/BRIEF.md](images/BRIEF.md): use the same clothes and colours. Everybody has to be recognisable as a black silhouette: a coif, a wig, a tall hat, a crystal headlamp, a goose under the arm.

Heights: grown-ups 1.25 m, Mother Oan 1.05 m and bent, children 0.85 m, Sael 1.0 m. Heads are a third of that.

## Files

`out/cast/MODEL/V-PP.exr`: view V (0 from behind, then turned 45 degrees at a time, 4 from the front) and pose PP. View 0 is what the camera behind the hero sees: the figure looks away from us. This is the order of `tilewind-3d/art/hero.py`.

Each EXR is a multi-layer file with `Diffuse Color`, `Combined` with alpha, and one `Combined_GROUP` for each light group:

| Group | Light |
| --- | --- |
| `sky` | Even white light from all round, for the shade |
| `key` | A white sun from the upper left, a little in front of the figure |
| `rim` | A white light from behind on the right, for an edge of light |
| `fire` | A white light from low in front, a little to the left, as from a fire on the ground |

Lights keep their place relative to the camera while the figure turns. All of them are white: the watch gives them their colours for each hour.

Cells are 128 x 128 pixels, rendered three times as large (384 x 384). The camera is the game's: focal length 320 pixels for a 466-pixel view, 2.1 m up and 3.7 m behind, looking level. The feet stand on row 116 of the cell, in its middle.

## Models and poses

| Models | Poses |
| --- | --- |
| **Heroes**: `sael`, `senbi`, `nan`, `wren` | 00-05 a run, 06 standing, 07 leaping, 08-09 flying, arms out, body tilted forward: the ten poses of `hero.py`. 10 kneeling, putting something down |
| **People**: `oan`, `dovic`, `pim`, `athren`, `iput`, `hori`, `meret`, `setna`, `wat`, `tamsin`, `pell`, `crale`, `teague` | 00 standing, 01 the same with the weight shifted, 02 talking with a hand up. Each has a gesture of its own: Oan washes her hands, Dovic points down, Wat counts on his fingers, Pell wrings his hat, Teague sits on a low stool |
| **The burners**, besides those three: `athren`, `setna`, `crale` | 03-06 a slow walk with a torch in the right hand, 07 the torch held out at arm's length, face turned away |
| `cat` | 00 sitting, 01 sitting with the tail flicked, 02-03 a trot, 04 looking straight up. 0.45 m tall sitting. Its left ear is white |
| `goose` | 00 standing, 01 neck down, 02 honking with its wings out |
| `sheep` | 00 standing, 01 head down, 02 surprised |

## Props

`out/cast/props/NAME-KK.exr`, same camera and lights, centred in the cell.

| Name | Frames |
| --- | --- |
| `shell`, `whistle`, `bell`, `tag` | 8 of a half turn. 0.5 m across, so that they read. The tag has a string and no words |
| `echo` | 8: a small paper lantern shaped like a moth, wings opening and closing. It glows: put its light in all groups evenly |
| `fire` | 8 of a loop: a campfire's flames as stylised solid tongues, 1.0 m wide and 1.5 m tall, bright yellow core to deep orange edge, all emission. No smoke |
| `lamp` | 2: a small clay lamp on a post 0.9 m tall, unlit and lit |
