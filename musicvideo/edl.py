"""Edit decision list for "It Was Only a Dream" (La La La - Naughty Boy ft. Sam Smith).

Each shot: (song_time, clip, src_in, speed, grade, opts)
  song_time  where the shot starts in the song, in seconds (snapped to the nearest beat,
             or half-beat when opts has "h")
  clip       source filename in the raw folder, or "BLACK" / "WHITE"
  src_in     in-point in the source clip, seconds
  speed      1 = real time, 0.5 = half-speed slow motion
  grade      warm | dream | cool | cold | flash | none
  opts       stab (stabilize), interp (motion-interpolated slow-mo), shake, push (slow zoom-in),
             fin/fout = (color, seconds) fade in/out, cy = vertical crop centre for portrait clips
A shot ends where the next one starts. END is the song length.

Song map: intro 0-29 | verse 1 29-60 | chorus 1 60.5-77 | post-chorus 77-95 | verse 2 95-124 |
chorus 2 124-139 | "block it" 139-163 | bridge 163-169 | final chorus 169-200 | outro 200-223
"""

END = 222.746

SHOTS = [
    # --- 1. REUNION (intro): a dreamy sky, then friends arriving one by one --------------------
    (0.0, "IMG_2488.MOV", 0.0, 1, "dream", {"push": 0.08, "fin": ("black", 2.0)}),
    (6.0, "IMG_2496.MOV", 10.0, 1, "warm", {}),
    (10.0, "IMG_2497.MOV", 12.0, 1, "warm", {}),
    (13.0, "IMG_2495.MOV", 10.5, 1, "warm", {}),
    # beat drops
    (16.0, "IMG_2494.MOV", 33.5, 1, "warm", {}),
    (18.0, "IMG_2498.MOV", 5.5, 1, "warm", {}),
    (20.0, "IMG_2499.MOV", 9.8, 1, "warm", {}),
    (22.0, "IMG_2481.MOV", 0.5, 1, "warm", {"stab": 1}),
    (24.0, "IMG_2499.MOV", 11.8, 1, "warm", {}),
    (26.0, "IMG_2508.MOV", 5.0, 1, "warm", {}),
    # --- verse 1: the hangout, purple bottles --------------------------------------------------
    (29.0, "IMG_2502.MOV", 0.0, 1, "warm", {}),
    (33.0, "IMG_2501.MOV", 3.0, 1, "warm", {}),
    (37.0, "IMG_2504.MOV", 0.0, 1, "warm", {}),
    (39.0, "IMG_2506.MOV", 3.6, 1, "warm", {"cy": 0.45}),
    (41.0, "IMG_2507.MOV", 1.8, 1, "warm", {"cy": 0.5}),
    (44.0, "IMG_2509.MOV", 0.0, 1, "warm", {}),
    (47.0, "IMG_2510.MOV", 2.5, 1, "warm", {}),
    (51.0, "IMG_2503.MOV", 4.0, 1, "warm", {}),
    (55.0, "IMG_2501.MOV", 12.0, 1, "warm", {}),
    (58.0, "IMG_2501.MOV", 16.0, 1, "warm", {}),
    # --- chorus 1 ------------------------------------------------------------------------------
    (60.5, "IMG_2492.MOV", 1.5, 1, "warm", {}),
    (64.4, "IMG_2505.MOV", 18.4, 1, "warm", {}),
    (66.4, "IMG_2501.MOV", 22.0, 1, "warm", {}),
    (68.8, "IMG_2509.MOV", 3.8, 1, "warm", {}),
    (72.1, "IMG_2503.MOV", 0.0, 1, "warm", {}),
    (75.0, "IMG_2501.MOV", 6.0, 1, "warm", {}),
    # --- 2. DRIFTING OFF (post-chorus): he goes quiet, looks up, eyes close ----------------------
    (77.4, "IMG_2493.MOV", 0.0, 1, "warm", {}),
    (81.3, "IMG_2492.MOV", 22.5, 0.6, "warm", {"interp": 1}),
    (85.2, "IMG_2488.MOV", 7.0, 1, "dream", {"push": 0.10, "fout": ("black", 2.5)}),
    # --- 3. CARPOOL (the dream begins; warm at first, cooling as he tires) ----------------------
    (91.0, "IMG_2514.MOV", 0.0, 1, "dream", {"fin": ("black", 1.5)}),
    (95.3, "IMG_2514.MOV", 6.0, 1, "dream", {}),
    (99.2, "17CDC7D6.mov", 0.0, 1, "dream", {}),
    (103.1, "IMG_2514.MOV", 48.0, 1, "dream", {}),
    (107.0, "3EBC2BC2.mov", 2.0, 1, "dream", {}),
    (110.9, "IMG_2514.MOV", 54.0, 1, "dream", {}),
    (114.8, "D96BC01B.mov", 10.0, 1, "cool", {}),
    (118.7, "IMG_2514.MOV", 27.0, 1, "cool", {}),
    (121.6, "17CDC7D6.mov", 54.0, 1, "cool", {"push": 0.12}),
    # chorus 2: tension builds, cuts get faster
    (124.4, "IMG_2514.MOV", 33.0, 1, "cool", {}),
    (126.4, "17CDC7D6.mov", 90.0, 1, "cool", {}),
    (128.3, "IMG_2514.MOV", 60.0, 1, "cool", {}),
    (130.3, "D96BC01B.mov", 2.0, 1, "cool", {}),
    (131.3, "IMG_2514.MOV", 15.0, 1, "cool", {}),
    (132.3, "17CDC7D6.mov", 96.0, 1, "cool", {"shake": 1}),
    (133.3, "3EBC2BC2.mov", 14.0, 1, "cool", {"shake": 1, "h": 1}),
    (133.8, "IMG_2514.MOV", 66.0, 1, "cool", {"shake": 1, "h": 1}),
    # --- 4. ACCIDENT: headlight flashes, shake, rapid cuts, hard cut to black --------------------
    (134.3, "WHITE", 0, 1, "none", {"fout": ("white", 0.4), "h": 1}),
    (134.8, "17CDC7D6.mov", 102.0, 1, "cold", {"shake": 2, "h": 1}),
    (135.3, "IMG_2514.MOV", 63.0, 1, "cold", {"shake": 2, "h": 1}),
    (135.8, "WHITE", 0, 1, "none", {"h": 1}),
    (136.0, "IMG_2484.MOV", 4.7, 1, "cold", {"shake": 2, "h": 1}),
    (136.8, "WHITE", 0, 1, "none", {"fout": ("white", 0.2), "h": 1}),
    (137.1, "IMG_2484.MOV", 5.6, 1, "cold", {"shake": 2, "h": 1}),
    (137.9, "BLACK", 0, 1, "none", {}),
    # --- 5. HOSPITAL (cold blue): the empty shoe, waking alone, flashbacks ----------------------
    (141.8, "IMG_2489.MOV", 0.5, 0.8, "cold", {"fin": ("black", 1.5)}),
    (145.7, "IMG_2491.MOV", 0.0, 0.8, "cold", {}),
    (149.6, "IMG_7540.MOV", 2.0, 1, "cold", {}),
    (153.5, "IMG_7539.MOV", 0.0, 1, "cold", {"push": 0.06}),
    (157.4, "IMG_2501.MOV", 9.0, 1, "flash", {}),
    (159.4, "IMG_7540.MOV", 28.0, 1, "cold", {}),
    (162.4, "IMG_2512.MOV", 2.0, 1, "flash", {}),
    (163.4, "IMG_7539.MOV", 21.0, 1, "cold", {}),
    (165.4, "IMG_2499.MOV", 11.2, 1, "flash", {}),
    (166.4, "IMG_7539.MOV", 15.5, 0.6, "cold", {"fout": ("white", 0.35)}),
    # --- 6. PLOT TWIST: friends wave him awake in the forest, back to warm ----------------------
    (167.6, "IMG_2499.MOV", 6.6, 1, "warm", {"fin": ("white", 0.5)}),
    # final chorus
    (169.5, "IMG_2492.MOV", 10.5, 1, "warm", {}),
    (173.4, "IMG_2501.MOV", 1.5, 1, "warm", {}),
    (176.9, "IMG_2509.MOV", 0.0, 1, "warm", {}),
    (180.2, "IMG_2510.MOV", 0.0, 1, "warm", {}),
    (182.7, "IMG_2502.MOV", 8.0, 1, "warm", {}),
    # --- 7. ENDING: all five walk out together --------------------------------------------------
    (184.8, "IMG_2482.MOV", 0.0, 1, "warm", {"stab": 1}),
    (188.2, "IMG_2512.MOV", 0.0, 0.5, "warm", {"stab": 1, "interp": 1}),
    (192.2, "IMG_2511.MOV", 0.0, 1, "warm", {"stab": 1}),
    (195.3, "IMG_2483.MOV", 0.0, 1, "warm", {"stab": 1}),
    (197.9, "IMG_2480.MOV", 2.0, 1, "warm", {"stab": 1}),
    (200.3, "IMG_2512.MOV", 2.0, 0.33, "warm", {"stab": 1, "interp": 1}),
    (206.9, "IMG_2479.MOV", 5.0, 0.4, "warm", {"stab": 1, "interp": 1, "fout": ("black", 3.0)}),
    (214.7, "BLACK", 0, 1, "none", {}),
]

# On-screen text: (start, end, text, font, size, y)
TEXT = [
    (1.8, 6.4, "IT WAS ONLY A DREAM", "title", 84, "(h-text_h)/2"),
    (215.5, 222.0, "IT WAS ONLY A DREAM", "title", 72, "h/2-90"),
    (216.5, 222.0, "Music: “La La La” — Naughty Boy ft. Sam Smith", "small", 40, "h/2+15"),
]

# Muffled-hearing window after the crash (song seconds): silence, then music returns muffled
CRASH = 137.9
