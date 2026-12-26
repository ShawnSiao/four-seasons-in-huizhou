# Four Seasons in Huizhou · Sources

Created by @Mach_Narration. The production combines generated scenery, custom Python and GLSL animation, six live-action inserts and an original programmed score.

## Live action

The six original MP4 files are excluded. These [Pexels](https://www.pexels.com/license/) links are the source references saved for the edit. The author field was unavailable for the two aerials, which are identified by asset number. Locations and filming dates have not been independently established for each clip.

| Edit position | Subject and source | Recorded credit | Local filename | Start (s) | Source frames per output frame |
| --- | --- | --- | --- | ---: | ---: |
| 05 | [Tea](https://www.pexels.com/video/close-up-of-green-tea-leaves-being-placed-in-a-ceramic-cup-8507746/) | Ivan S | `8507746.mp4` | 9.32 | 1 |
| 08 | [Lotus](https://www.pexels.com/video/serene-pink-lotus-blooming-in-natural-light-35777905/) | NGUYỄN THÀNH NHƠN | `35777905.mp4` | 4.40 | 1 |
| 10 | [Rain rings](https://www.pexels.com/video/raindrops-on-the-surface-of-a-body-of-water-27830872/) | teyi 徐 | `27830872.mp4` | 3.83 | 1 |
| 12 | [River valley](https://www.pexels.com/video/39886352/) | Pexels 39886352 | `39886352.mp4` | 16.11 | 2 |
| 14 | [Rice](https://www.pexels.com/video/close-up-of-rice-plants-in-a-field-37887074/) | Hữu Thịnh 79 | `37887074.mp4` | 1.20 | 1 |
| 23 | [Night roofs](https://www.pexels.com/video/39886351/) | Pexels 39886351 | `39886351.mp4` | 27.50 | 2 |

The two aerials use weighted pairs of source frames. Match the SHA-256 values in [shots.json](shots.json) to reproduce the source selections.

## Art and typography

The project includes all 18 generated PNGs and their computed depth maps. [plates.json](plates.json) contains the per-image prompts. The fish silhouette, its movement and the seasonal effects are defined in code.

Chinese titles use [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) and the English title uses [Cormorant Garamond](https://github.com/CatharsisFonts/Cormorant). Both fonts ship with their respective SIL Open Font License 1.1 notices in `assets/fonts/`.

## Music and natural sounds

The lossless stereo mix of 山有回音 (An Echo in the Mountains) includes synthesis, orchestral samples, programmed percussion and environmental sounds. The score code and [sample manifest](score/sources.json) identify inputs, URLs and checksums.

- Instrument samples come from [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE). See [CC0 notice](score/VSCO-LICENSE.txt).
- Bird and wind recordings come from [Park Ambiences by Thimras](https://opengameart.org/content/park-ambiences). Water comes from [Sea and River Wave Sounds by RandomMind](https://opengameart.org/content/sea-and-river-wave-sounds). The production manifest records these as CC0.

Third-party licenses apply to their respective inputs. No stock video, sample libraries or model weights are bundled.
