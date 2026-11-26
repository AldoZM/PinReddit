```text
ASSET      CH_Rubi (Rubi, mascot of PinDungeon Daily)
CATEGORY   character, biped, stylised chibi
VIEWS      ref/front_t.png: front orthographic, T-pose, az 0 el 0 lens 0, subject fills 0.965 of the height (y 20 to 1100 of 1120), ground line at y 1100 (ground-frac 0.018), centre line x 527.
           ref/front_a.png: front orthographic, A-pose, same scale and ground line (y 22 to 1100); silhouette check only.
           Both cropped 1:1 from Rubi/ilustraciones/rubi_pose_t_y_a.webp (2240x1120). Pixel-art styled illustration, not true pixel art.
SCALE      1.0 m from the ground to the tip of the highest hair spike (inferred: chibi mascot, lives only in the game). 1 px = 0.000925 m in both views.
PROPORTIONS measured in front_t (z from the ground):
           1  hair spike top z 1.000, widest hair mass 0.51 m at z 0.78 to 0.83 (wider than the arms' shoulder width)
           2  skull top under the hair z 0.84 (inferred from the face), chin z 0.657 -> head height 0.185 m (about 4.5 heads to the skull top)
           3  face skin width 0.20 m at z 0.69; eye line z 0.73
           4  shoulder line z 0.648, arm centre line z 0.615, arm thickness 0.065 m, arm span 0.962 m (fingertip to fingertip)
           5  hand length 0.14 m (big chibi hands)
           6  chest width 0.188 m at z 0.555; jacket hem z 0.453, jacket width 0.231 m
           7  midriff (skin) z 0.47 to 0.52
           8  shorts z 0.375 to 0.444, hip width 0.21 m (without the bag)
           9  leg width 0.095 m, leg centres x +-0.061 m; knee z 0.278 (inferred from the stripes)
           10 boot top z 0.19, boot width 0.158 m, boot centres x +-0.081 m, platform sole 0.037 m
PARTS      body (skin: head, neck, arms, hands, midriff, thighs) - deforming - root
           face patch (flat card in front of the face, swappable texture) - rigid - head
           hair (12 to 16 low poly spikes plus side locks to the chin) - rigid - head
           hair clip (gold keyhole disc, right side of the hair) - rigid - head
           top (red, key motif, painted on the body) - deforming - chest
           jacket (open red jacket, raised collar, sleeves to the wrists) - deforming - chest and arms
           shorts with key belt (painted on the body) - deforming - hips
           thigh-high socks, blue and black stripes (painted on the legs) - deforming - legs
           boots (black platforms with gold buckle) - rigid - foot
           padlock bag (gold, on the left hip of the image = her right hip) - rigid - hips
SILHOUETTE huge pink spiky hair mass wider than the shoulders; big platform boots; open jacket with raised collar; big hands; short legs
MATERIALS  unlit, painted pixel-art colours from Rubi/pixel/rubi_caras_paleta.gpl: hair pink (3 tones), skin, jacket red (3 tones), shorts and boots black, socks blue and black, gold for clip, bag, buckles, keys and choker
ARTICULATION humanoid simple rig (about 20 bones: root, hips, spine, chest, neck, head, shoulder/upper_arm/forearm/hand/thigh/shin/foot .L/.R); animations reposo (loop), risa, enojo
INFERRED   side view, back view and every depth (no reference); skull top under the hair; knee and ankle height; back of the hair and of the jacket; soles
TARGET     three.js 0.187 GLB, low poly 2000 to 4000 triangles, body texture 256x256, front camera az 0 el 0 lens 50; on screen about 60 px tall as a bust on phones and about 200 px full body on desktop
```
