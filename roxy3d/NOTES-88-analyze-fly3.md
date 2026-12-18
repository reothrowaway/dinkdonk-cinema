# Flight 3 review · 18 Dec 2026

**Keep the east approach.** I would fix the fir, the open side of the auditorium and the marquee snow first. All three are visible in both directions. The camera clears the doors. A guest has a separate problem at Screen 1.

## Findings, worst first

Times are elapsed in `flight-candidate-3.mp4`. In goes from the lobby to the hall. Back returns to the lobby. The ranges identify where to look, and each picture marks specific frames.

| Picture | Camera rows | In | Back | What shows up | Suggested fix |
|---|---|---|---|---|---|
| [01 · Fir](three/p88/01-tree.jpg) | 585–739 | 0:25.30–0:30.43 | 1:21.07–1:26.20 | From the street the tree looks bent sideways. A black wedge of needles grows across its right side before the fade starts at 716. | Give the flight a full, upright tree with lit branches on the reverse side. Fade only the branches near the lens. |
| [02 · Open aisle](three/p88/02-aisle.jpg) | 1330–1430 | 0:50.13–0:53.47 | 0:58.03–1:01.37 | At eye level the aisle ends in black space. The audience sits against the same void for most of the turn. | Extend the auditorium wall and ceiling lining across the open side during the turn, then hide it for the wide view. |
| [03 · Snow](three/p88/03-snow.jpg) | 338–465 | 0:17.07–0:21.30 | 1:30.20–1:34.43 | The snow looks like a thin sheet hovering above the marquee. Background lights show through the east end and along the front. | Close the underside of the snow roll and seat its lower rim inside the canopy. |
| [04 · Closed door](three/p88/04-door.jpg) | 1015 → 1005 | — | 1:11.87–1:12.20 | A guest walks through closed Screen 1 doors. The center seam slices the face in half. The flight track holds the leaves at zero while the guest continues walking. | Hold arriving guests at the jamb while the flight controls the doors, then release them when the opening is clear. |
| [05 · Partition](three/p88/05-partition.jpg) | 835–955 | 0:33.63–0:37.63 | 1:13.87–1:17.87 | Above the ticket booth and short poster wall, the tiled restroom and the bare top of its partition are visible from the lobby. | Add a matching upper panel behind the poster and ticket counter during the low pass. Keep the existing garland fix. |
| [06 · Walkers](three/p88/06-crowd.jpg) | 560–712 | 0:24.47–0:29.53 | 1:21.97–1:27.03 | At the entrance large pixelated faces rise from below the frame, often without their names. On return they overlap the queue ropes and one another. | Fade a nearby walker, hat and label together as the projected face leaves the frame. |
| [07 · Speech](three/p88/07-speech.jpg) | 401 and 457 | 0:19.17 | 1:30.47 | One bubble covers the seating line. On the way back several messages overlap until the text is unreadable. | Reserve the projected sign rectangle during the approach and queue bubbles that have no clear space. |
| [08 · Dark crossing](three/p88/08-dark.jpg) | 1062–1119 | 0:41.20–0:43.10 | 1:08.40–1:10.30 | The deliberate blackout conceals the cut, but nearly two seconds pass with very little to see. Both passes have 58 consecutive frames with mean grayscale below 8/255. | Keep the cut dark. Carry the last red edge farther into the crossing and bring the corridor sconces up sooner. |
| [09 · Turnaround](three/p88/09-reversal.jpg) | 1476 → 1498 → 1476 | 0:55.00–0:55.73 | 0:55.77–0:56.50 | The recording reverses mid-pullback while the room is still tilted. The turn peaks at about 67°/s at 1484. The clip misses the settled view. | For the comparison, wait for the parked auditorium at 1600 before reversing. Keep the path unchanged for this check. |
| [10 · Brief hitch](three/p88/10-hitch.jpg) | Around 1281–1283 | 0:48.50–0:48.53 | 1:02.93–1:02.97 | The step light and seats barely move for one frame each way. The source camera advances evenly here. The recording alone cannot establish the cause. | Check for repeated or skipped row numbers at the tunnel exit before changing the curve. |
| [11 · Ribbon](three/p88/11-ribbon.jpg) | 481 and 506 | 0:21.83 | 1:28.83 | The red bow projects into the lower line of marquee text. | Lower the center bow or turn its upper loop toward the garland. |

## What works well

- The descent keeps the marquee in view. I saw no exposed road or snow-bank end, gray strip, bus strike or canopy cut. The fixed poster-wall garland stays on its rail.
- The street opening is clear at row 695. There are no swinging street leaves in this build. Screen 1 is open about 88° by 1064, before the camera crosses at 1089. The padded hall doors are open about 88° by 1177, before the crossing at 1205. They close behind the returning camera.
- No visible lens pop at 1–2 or at the blend ending at 1080. The turn through the usher’s gap slows and changes direction smoothly. The room switch at 1100–1101 stays hidden.

## Coverage

I decoded all 3,178 frames at 30 fps, compared brightness and frame changes, reviewed both trips in half-second steps and inspected individual frames around the findings. I compared the camera matrices and door tracks with 54 off-screen Edge stills at 1920×1080 using real chat on 18785/18786. The page received 13 chat messages with no console or page errors. The test processes are stopped.

The MP4 has no row counter. Matching stills gave zero-based video frame ≈ row + 174 going in and ≈ 3171 − row coming back, with about a frame of uncertainty around the hitch. Rows 1499–1600 were assessed from the camera data and selected stills, including both sides of the 1570–1571 lens switch. The recording does not show motion through that last stretch. No scene changes, performance tests or new OBS runs.
