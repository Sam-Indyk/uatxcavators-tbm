# Job list for the Shamir V2 build app. Run: python3 tools/jobs.py > data/jobs.json
# Rebuilt Dec 21, 2026 to match Rev I (no-lathe spindle, laser-ring bearing seats, trapped-nut cutter mount,
# open-top thrust ring, bolt-together LF-200 launch frame). Keep job ids stable: ticks are stored by id.
# An X job whose date is a guess says "assumed date" in its flag; an X job with no eta has no date yet.
import json, sys

PHASES = [
 ("S", "0. Lab setup and safety", "Everything that has to be true before the first arc."),
 ("K", "1. Front ring SH-107 (sharp face)", "5 laser-cut rings stacked and welded into the cutting edge. All 5 are on site, so this can start now. It goes on the machine when the shell is closed."),
 ("F", "2. Fixtures", "Build these while waiting for parts. They hold each weldment square: there is no lathe and no job shop, so parts are used as welded."),
 ("R", "3. Receiving and metal prep", "Count, mark, measure, degrease and grind every part before it goes near the weld table."),
 ("U", "4. Sub-welds (stubs)", "Small welds that must be done before the stubs go through the bulkhead box."),
 ("B", "5. Bulkhead box", "The box that holds the bearings. The bearing seats are laser-cut rings, so nothing is bored."),
 ("G", "6. Centre wedge CH-110", "Hard steel blade on a laminated base. The blade is in the SendCutSend cart, not ordered yet."),
 ("T", "7. Thrust box", "Rear box of the shell with the socket ring the first jacking pipe seats in."),
 ("C", "8. Cutterhead (Daniel's arms and cutter mount)", "Laminated bar, hub ring stack, paddles, gussets, and two bolt-on cutter plates with trapped nuts."),
 ("J", "9. Spindle rod", "140 mm chrome rod: drill and tap both ends on the drill press. No lathe, no welding on it."),
 ("M", "10. Shell frame", "Thrust box and bulkhead box joined by 8 tubes and 2 ring plates on fixture F4."),
 ("A", "11. Spindle and cutterhead assembly", "Bearings slipped on with Loctite, bolt-on seat rings, seal, cutterhead, wedge and cutters."),
 ("D", "12. Drive bay (motor side paused)", "Motor mount, coupling, motor, hoses. Must be done before the skin closes the shell."),
 ("Z", "13. Close the shell", "Fit the finished front ring, then the skin and runners. Skin goes on LAST."),
 ("L", "14. Launch frame LF-200", "Bolt-together frame for the 5 degree pit launch. Steel not bought (BOM-417 to 432 wait for approval). Plate cutting files are ready; no shop drawings yet."),
 ("N", "15. Thrust ring", "Open-top ring the cylinders push on. It pushes the last pipe."),
 ("X", "16. Dry tests", "Spin, thrust, torque reaction, conditioning flow, E-stop, proof load."),
 ("P", "17. Jacking pipes", "Pin blocks into the 14 pipes. Not needed for the dry tests."),
]

J = []
def job(id, ph, lane, title, hrs=1.0, ppl=1, dep=(), steps=(), check="", parts="", tools="", weld=(), flag="", safety="", eta="", hold=False, optional=False, cancel=""):
    J.append(dict(id=id, ph=ph, lane=lane, t=title, hrs=hrs, ppl=ppl, dep=list(dep), steps=list(steps), check=check,
                  parts=parts, tools=tools, weld=[dict(j=w[0], s=w[1], n=w[2]) for w in weld], flag=flag,
                  safety=safety, eta=eta, hold=hold, opt=optional))
    if cancel: J[-1]["cancel"] = cancel   # shown as cancelled, counts as satisfied for the jobs after it

GRIND = "Flap disc (60-80 grit) to bright metal 1 in back from every weld line, both sides. Mill scale, laser oxide, paint and oil all cause porosity."
ACET = "Wipe the ground area with acetone on a clean rag just before fit-up. Wear clean gloves after this: skin oil causes porosity too."
TACK = "Tacks: 3/4 to 1 in long, same wire and settings as the final weld, ground at the ends (feather) so the final pass blends over them."
CLOCK = ("Tube lines (machine clock, seen from the front, clockwise from 12 o'clock = breather): line 1 = 22.5 deg, 2 = 67.5, 3 = 112.5, "
         "4 = 157.5, 5 = 202.5, 6 = 247.5, 7 = 292.5, 8 = 337.5. Tube centre radius R 8.864 in. Opposite pairs: 1-5, 3-7, 2-6, 4-8.")
COOL = "Let the joint cool to hand-warm before the next weld in the sequence."

# ---------------- S: setup and safety ----------------
job("S01","S","X","Miller Multimatic 255 welder delivered (FedEx 386897441742)", eta="2026-12-18",
    steps=["Sign for it. Check the box for damage before signing.","Contents should include the MDX-250 gun, stick holder, work clamp, .035/.045 drive rolls and the Ar/CO2 flowgauge regulator (no gas cylinder, no plug on the cord)."])
job("S02","S","X","Shielding gas and wire on hand (BOM-338)", eta="2026-12-18",
    steps=["1 x C25 (75% Ar / 25% CO2) cylinder, CGA-580 valve.","1 x 33 lb spool ER70S-6, 0.035 in.","0.035 contact tips (a box of 10+). Harbor Freight order 133369299 also has tips and wire.","Spare nozzle and anti-spatter (gel or spray)."])
job("S03","S","X","Electrician fits a plug for the lab's 480 V single-phase receptacle", eta="2026-12-18",
    steps=["The Multimatic 255 (907728) is the Auto-Line model, rated 208 to 575 V single-phase (Miller spec sheet DC12.9), so it runs on the lab's 480 V. Its cord comes with no plug.","Confirm the weld receptacle at grid 10, row J is SINGLE-phase 480 V (not three-phase) and within cable reach of the weld table.","Electrician fits the matching plug to the welder cord.","Included with the welder: flowgauge regulator, MDX-250 gun, stick holder, work clamp."])
job("S04","S","X","Extinguishers, first aid and eyewash on site (BOM-204)", eta="2026-12-18",
    steps=["2 more ABC extinguishers (1 is on order), a first aid kit, the eyewash station.","One extinguisher within 10 ft of the weld table, one by the grinder bench."])
job("S05","S","X","Grinding and cut-off consumables on hand", eta="2026-12-18",
    steps=["2 or more 4-1/2 in angle grinders with guards.","Flap discs 60 and 80 grit (at least 20), cut-off wheels 0.045 in (10+), knotted wire cup brush, hard grinding wheels for tack prep.","Carbide burr set and a set of files (flat, half-round) for deburring."])
job("S06","S","X","Measuring and shimming kit on hand", eta="2026-12-18",
    steps=["Feeler gauge set 0.0015 to 0.025 in (on the buy list).","Steel shim stock 0.001 to 0.010 in (BOM-240).","Calipers 0-6 and 0-12 in, 24 in pi tape (BOM-183), 12 and 24 in squares, 4 ft straightedge, dial indicator with mag base.","Fillet weld gauge set (1/8 to 1/2 in) to check every weld size.","Temperature sticks (Tempilstik 150, 200, 300, 400 F) or an IR thermometer, for preheat.","The bearing seats are checked with the real bearing, so no bore gauge is needed."])
job("S07","S","X","Prep and assembly consumables on hand", eta="2026-12-18",
    steps=["Acetone and lint-free rags, paint markers (white and yellow), soapstone, centre punch, scribe.","Bearing grease (BOM-027, bought).","Anti-seize, blue threadlocker (Loctite 243), PTFE pipe-thread paste, light machine oil, cutting/tapping oil.","Closed-cell EPDM gasket tape 1/8 x 1 in (skin lap seam), sealant for the skin-to-front-ring butt joint."],
    flag="The skin sealant has not been chosen in the design records.")
job("S08","S","X","Torque wrench picked up from the Union in Austin (Abolox AB126999)", eta="2026-12-21",
    steps=["It was delivered to the Union on W 24th St on Dec 17 instead of the Bastrop lab. Someone has to collect it.","Also check the lab has a 3/8 in drive wrench for the small bolts (5 to 30 ft-lb)."])
job("S09","S","X","Taps, drills and cutters on hand", eta="2026-12-18",
    steps=["Taps (plug and bottoming) + tap wrenches: 1/4-20, 3/8-16, 1/2-13. Matching drills: #7 (0.201), 5/16, 27/64. Clearance drills: 0.266 (H), 0.413 (Z) for the M10 holes, 17/32.","82 deg countersink for the runners and the wedge.","Annular cutter about 1-5/16 in for the mag drill (socket-ring pin blocks, and later the pipe front blocks). Check the exact size against the SH-117 pin hole.","The M10 tap for the rod is separate: J12.","For the water jets (R33, U05): 3/8-18 NPT pipe tap, 37/64 in drill (tap BOM-370, due Jan 4; drill BOM-433, not bought), 5/16 in drill, 11/64 in drill, centre drill."])
job("S10","S","X","Plasma table (Langmuir) set up and cutting", eta="2026-12-21",
    steps=["Needed for the 6 o'clock notch in intermediate ring 1, the pipe jig, and the wedge blade if it is cut from plate.","Test-cut 1/2 in scrap and check kerf and bevel."])
job("S11","S","X","Hoist on site (Global 29524293)", eta="2026-12-22",
    steps=["3 ton hand chain hoist, due Dec 22. It needs something to hang from: until the gantry crane comes (S13) use the forklift forks. 3-4 people for anything over 50 lb."])
job("S13","S","X","Gantry crane on site (Global 29524293)", eta="2027-01-11",
    steps=["6,000 lb steel gantry, due Jan 11 by truck freight. Check that a liftgate and a call ahead are on the order."])
job("S20","S","H","Set up the hot-work zone and fire watch", hrs=1.5, ppl=2,
    steps=["Put up the welding screens between the hot-work zone (NE corner) and the classroom wall.","Clear or cover everything that burns within 35 ft (cardboard, rags, wood, solvents). Store acetone outside the zone.","Name one fire watch per shift. They stay 30 minutes after the last weld.","Mark the floor lane to exit 009 and keep it clear."],
    dep=["S04"], safety="No hot work until this is done and an extinguisher is in reach.")
job("S21","S","H","Ventilation: roll-up door open and fans pulling fumes out", hrs=0.5, ppl=1,
    steps=["BOM-211 fume extractor is on hold, so open the roll-up door and set 2 fans to pull air across the weld table toward the door, not past the welder's face.","Check: smoke from a test bead drifts away from the welder."])
job("S22","S","H","Everyone who welds or grinds reads and signs the SOPs", hrs=0.5, ppl=1,
    steps=["Welding and grinding SOPs are in the Safety Documentation folder.","PPE per person: auto-darkening helmet, leather gloves, FR jacket or cotton (no synthetics), safety glasses under the helmet, hearing protection for grinding, face shield for the grinder."])
job("S23","S","H","Set up the welder", hrs=1.0, ppl=1, dep=["S01","S02","S03"],
    steps=["Chain the gas cylinder upright to a wall or cart. Crack the valve briefly to blow dust out before fitting the flowgauge.","Fit the flowgauge, set 25 to 30 CFH.","Load the 0.035 ER70S-6 spool, 0.035 V-groove drive rolls, 0.035 tip, set tension so the wire slips if you pinch it at the tip.","Polarity DCEP (electrode positive) for solid wire.","Work clamp on the weld table, clean bare metal under it."],
    safety="Gas cylinder chained at all times.")
job("S24","W","S","",)  # placeholder removed below
J.pop()
job("S25","S","W","Test welds and settings on scrap", hrs=2.0, ppl=1, dep=["S23","S20","S21","S22","S04","S05"],
    steps=["On 1/2 in scrap tee joints, run horizontal fillets at 3/16, 1/4 and 5/16 in (5/16 is the largest single pass).","Run a 1/8 in seal weld of 1/2 NPS pipe scrap through a hole in 1/2 in plate (that is what the stubs will be).","Break test one 1/4 in fillet: hammer the upright plate over and look at the root. It must be fused into the corner, no unfused root.","Write the volts and wire speed that worked for each size on a card taped to the welder."],
    check="Fillet gauge confirms each size; break test shows root fusion.")

# ---------------- K: front ring (all parts on site, first real weld) ----------------
job("Z02","K","H","Front ring SH-107: prep and stack the 5 laser-cut rings", hrs=2, ppl=2, dep=["R02","S05"],
    steps=["Find the 5 rings from laser batch 1. All are 19.88 in outside. Front to rear: two 1/4 in rings with a 19.01 in hole, then 1/2 in rings with 18.26, 17.51 and 16.76 in holes. Stacked they are 2.00 in thick.",
           "Deburr just these 5 pieces (no need to wait for the rest of batch 1). Leave the outside edges square: the skin sits on them.",
           "On the two 1/4 in rings, grind a 1/8 in bevel at 45 deg on the hole edge where they touch each other. The two bevels make a V for the weld, because these two holes are the same size and leave no step.",
           "Flap-disc the hole edges and the 3/8 in steps to bright metal where the stitches go, then wipe with acetone. The plate comes oiled.",
           "Stack on the flat table with the 16.76 in ring at the BOTTOM and the two 1/4 in rings on top. The steps then face up, so the welds are easy to reach. The 1/4 in end is the cutting face and points forward on the machine.",
           "Line up the outsides with a square all round. Clamp with at least 6 C-clamps evenly spaced."],
    check="5 pieces, 2.00 in thick. Outsides line up within 1/32 in all round (feel each seam with a fingernail). Stack sits flat on the table.")
job("Z10","K","W","Front ring SH-107: stitch-weld the 5 rings together", hrs=2, dep=["Z02","S25"],
    steps=["Weld only on the INSIDE. Do NOT weld the outside: the skin sits on it.",
           "First the V between the two 1/4 in rings: 8 stitches, 1 in long, evenly spaced. Keep the heat low, because these rings are only 0.435 in wide.",
           "Then the 3 step corners: 8 stitches, 1 in long, per seam. Stagger each seam's stitches from the seam before it.",
           "Weld opposite pairs around the ring to keep it flat. Move the clamps as you go.",
           COOL+" Unclamp, check flat on the table, wire-brush. Grind the V stitches flush. Lightly break the sharp front inside edge with a flap disc."],
    weld=[("The two 1/4 in front rings to each other, at the hole edge","1/8 in V groove stitches, 1 in long, ground flush","8 stitches"),
          ("SH-107 step corners, inside (3 seams)","3/16 in fillet stitches, 1 in long","24 stitches")],
    check="Ring flat on the table within 1/16 in. Outside clean, with no weld or spatter where the skin goes.")

# ---------------- F: fixtures ----------------
job("F01","F","H","F1 weld table datum: check and fix flatness", hrs=2, ppl=2,
    steps=["Lay the 4 ft straightedge across the table in 6 directions over the work area (about 24 x 24 in).","Feeler under it. Grind high spots or shim low spots until a 1/32 in (0.031) blade does not pass anywhere.","Mark the centre of the work area and scribe two lines at 90 deg through it. Mark 8 lines at 22.5 + k x 45 deg (the tube lines) so plates can be clocked."],
    check="No gap over 1/32 in under the straightedge.")
job("F02","F","H","F2 box clamp set", hrs=1, ppl=1,
    steps=["4 deep-throat C-clamps (5 in or more throat), or 4 lengths of all-thread with nuts and big washers that pass through the plate bores.","Pad the jaws with scrap so they don't mark the plates."])
job("F03","F","H","F3 centring discs (bearing seat and socket ring)", hrs=3, ppl=1, dep=["R29"],
    steps=["Disc A (bearing seat in the bulkhead box): plywood or MDF, two steps, cut with a router circle jig. Lower step a slip fit in the BX-T2 bore (150 mm), upper step a slip fit in the front bore of the shop-made pipe SH-131 (9.855 in), tall enough to line up the pipe and the front plate. Sand it to the real pipe when it comes.","Disc B (socket ring on SH-117): lower step a slip fit in the SH-117 bore (13.48 in), upper step a slip fit in the 20 in pipe ID (about 19.25 in; make it slightly big and sand it to the real ring).","Mark the 12 o'clock on each disc."],
    check="Each step slides in with no visible play.")
job("F04","F","H","F4 vertical frame stand and ring-plate spacers", hrs=3, ppl=2,
    steps=["Uses F1 as the base: thrust box face down, bulkhead box on top later.","Make 8 spacer blocks (wood or steel) that hold intermediate ring plate SH-105 #1 and #2 at their stations along the tubes: CAD Z 18.128 and Z 24.939 in, which is 6.561 and 13.372 in behind the rear face of the bulkhead rear plate (Z 11.567).","Check in the CAD whether those Z values are the ring plate's front or rear face before cutting the spacers.","Plumb line or a laser line down the bore centre to check the two boxes are concentric."],
    flag="Ring plate station Z values come from the CAD; confirm which face they refer to before cutting spacers.")
job("F05","F","H","F5 cutterhead squaring fixture", hrs=2, ppl=1,
    steps=["Angle plate or a big machinist square clamped to F1 so the paddle plates stand square (within 1/2 deg) to the bar.","Only if the hub rings (C06) won't stay lined up without a core: a wooden plug, Ø140 mm (5.51 in) and 5 in long. Stacked plywood discs on a bolt work."])
job("F06","F","H","F6 mount-block stack clamp", hrs=1, ppl=1,
    steps=["The CH-116 gap blocks set the gaps in each 4-slice stack. A thick flat backing bar under the CH-115 plate keeps it from bowing.","A bar clamp plus an angle block. Best fixture: bolt a real cutter on the 27 deg seat so the slices line up to it."])
job("F07","F","H","F7 skin roll template R 10.0 in", hrs=1, ppl=1,
    steps=["Plywood arc, R 10.0 in on the inside, about 24 in long, to check the rolled skin panels along their length."])

# ---------------- R: receiving and metal prep ----------------
job("R01","R","X","Laser batch 1 delivered (SendCutSend SG477173, FedEx Freight PRO 300477002540)", eta="2026-12-18",
    steps=["1 pallet, 370 lb, NO liftgate booked: have the forklift ready or 3 people to hand-unload. Someone must sign."])
job("R02","R","H","Receive laser batch 1: count and check every part", hrs=2, ppl=3, dep=["R01"],
    steps=["Count against the BOM-233 DXF list (19 lines): SH-103, SH-112, SH-104, SH-117, SH-105 x2, SH-116 x16, SH-114 x8, SH-106 x4, SH-120 x2, SH-108 skin blanks x2, CH-103 slices x16, CH-110 base layers, CH-112 pilot ring (no longer used), and the 5 SH-107 front-ring pieces (two at 1/4 in and three at 1/2 in).","Caliper the thickness of each part type. Check plate flatness with the straightedge (1/32 in).","Check hole positions on the big plates with the 1/8 in drill templates.","Photograph the parts, log the date received in the Master BOM."],
    check="Every line counted; anything missing or wrong reported to Sam the same day.")
job("R03","R","H","Mark every laser part with its part number and orientation", hrs=1, ppl=2, dep=["R02"],
    steps=["Paint-marker the part number on every part. SH-103, SH-112, SH-104 and both SH-105 are all Ø19.88 in and look alike; SH-117 is Ø20.00. Mark them before anything else.","On every plate mark FRONT FACE and 12 o'clock (breather side on the bulkhead plates).","Bag and label the CH-103 slices (16) and CH-110 layers so they don't get lost. Mark CH-112 'NOT USED'."])
job("R25","R","X","Speedy Metals delivery: tubes, flat bar, square blocks (order S1157802)", eta="2026-12-30",
    steps=["Arrived Wed Dec 30 (Sam). The pieces still have to be counted: R04. PRO 455443630.","BOM-001 square tubes, BOM-230 blocks (58 pieces, already sawn to 2.5 in cubes), BOM-225 flat bar 1/4 x 1/2 (bought for the dropped grate bars: spare)."])
job("R04","R","H","Receive and count the Speedy Metals steel", hrs=1, ppl=1, dep=["R25"],
    steps=["BOM-001: 8 tubes at 20.50 in, 8 struts at 4.65 in, 8 struts at 3.10 in (HSS 2x2x1/4, a square steel tube).","BOM-230: 58 cubes, 2.5 in: 2 for the socket ring, 56 for the 14 pipes.","Find the mill cert: the tubes should be A500 Gr C (most stock is dual B/C). Tell Sam if it says Gr B only."])
job("R05","R","H","Receive and tag the pipe", hrs=0.5, ppl=1,
    steps=["BOM-005 3 NPS Sch 40 (one long length, not cut; the outtake stub is cut from it in R32), BOM-007 10 NPS XH x 5 in (on site Dec 17), BOM-006 1/2 NPS, BOM-008 2 NPS, BOM-227 1/2 NPT half coupling (spare: the breather flush port was dropped Dec 22).","Tag each piece with its BOM number and part use. The 8 NPS pipe (BOM-236) was for the old rear cover: mark it spare."])
job("R06","R","H","Measure our 10 in pipe before it goes to the shop (BOM-007)", hrs=0.5, ppl=1, dep=["R05"], hold=True,
    steps=["The shop makes the bulkhead pipe SH-131 out of this piece (Sam, Jan 1), so it has to be thick and round enough first.","Pick the better end and mark it FRONT. Measure the inside there in 4 directions (12-6, 3-9 and the two diagonals) and write down the BIGGEST reading.","Measure the wall at 4 places at that end, and the length at 4 places. Write down the smallest of each. Look for deep pits inside and out.","At the other end, check that the inside is over 9.70 in everywhere, so the thrust disc BX-T1 can pass.","Send Sam the numbers before the pipe leaves the lab."],
    check="Biggest inside reading 9.79 in or less, wall at least 0.48 in, length at least 4.78 in.",
    flag="9.79 to 9.84 in inside: ask Sam first. Over 9.84 in: this pipe can't be used, because the bearing bore (9.855 in) would not clean up all round.")
job("R08","R","H","Number, square-check and dress all 24 HSS pieces", hrs=3, ppl=2, dep=["R04","S05"],
    steps=["Number the frame tubes 1-8, bulkhead struts B1-B8, thrust-box struts S1-S8. Mark which end is UP.","Stand a machinist square on 2 adjacent side faces at each end and look under the blade. If a 0.004 in blade passes at one corner, dress only that high corner with a flap disc and re-check.","Knock off the saw burrs inside and out so each end sits on its face, not on a lip."],
    check="0.004 in blade does not pass under the square at any end.")
job("R09","R","H","Measure every HSS piece and record", hrs=1, ppl=1, dep=["R08"],
    steps=["All 16 struts were measured on Dec 31 (Google Sheet 'Strut Lengths (measured)', Drive, Mechanical folder). Still to do: the 8 frame tubes, and two struts again after filing them square: thrust box struts 6 and 7. Also file bulkhead strut B4 square (its corners differ by 0.62 mm).","Caliper each piece at all 4 corners. Write the readings on the piece. Struts go in that sheet, frame tubes in the shim record sheet (Frame shim and tack procedure doc).","The longest thrust box strut sets the thrust box gap. In the bulkhead box the shop-made pipe sets it (4.720 in, R37), so every bulkhead strut must be shorter than that. The longest reads 4.710 in (119.63 mm, strut B4)."])
job("R12","R","H","Grind weld zones on all 24 HSS pieces", hrs=3, ppl=2, dep=["R08","S05"],
    steps=[GRIND+" On HSS: 1 in back from both ends, all 4 faces.","Do not grind the end faces themselves (they are the bearing faces)."])
job("R13","R","H","Check the batch 1 laser parts for leftover burrs", hrs=0.5, ppl=2, dep=["R02","S05"],
    steps=["SendCutSend parts arrive already deburred (Sam, Dec 22), so this is only a check.","With gloves on, look and feel along the edges and holes on BOTH faces of each part. File off any burr you find. Do not round the plate ODs that the skin sits on.","The 5 front ring pieces are handled in Z02."])
job("R14","R","H","Degrease the batch 1 laser parts (pickled and oiled steel)", hrs=1, ppl=2, dep=["R13"],
    steps=["SendCutSend HRPO plate comes oiled. Wipe both faces of every part with acetone.","Keep the cleaned parts off the floor, covered."])
job("R15","R","H","Tap the 12 front seat holes in SH-103 (3/8-16)", hrs=2, ppl=1, dep=["R14","S09"],
    steps=["These 12 holes on the Ø280 mm circle now hold the front bearing seat rings (FR and FS).","First measure one hole. If it is 5/16 in (0.3125, the tap drill) tap it. If it is bigger or missing, STOP and tell Sam.","Put SH-103 flat on the drill press table. Use the press as a tap guide: tap in the chuck, chuck loose, turn by hand with tapping oil so every thread is square to the face.","Blow out chips. Thread a bolt into each to check."],
    check="All 12 accept a 3/8-16 bolt by hand.")
job("R29","R","H","Receive and prep the bearing seat rings (SH-121)", hrs=2, ppl=2, dep=["C24","S05"],
    steps=["15 pieces from the FedEx box: FR x1, FS x3, BX-A x6 (spare since Jan 1, not used), BX-T1 x1, BX-T2 x1, RC2 x1, RC x1, BR x1. The 7 RS rings come later in a UPS box and are checked in R27. Paint-marker the code on each.","BX-T1: grind a 3/16 in x 45 deg corner off ONE outer edge, all the way round, and mark that face REAR. It has to clear the weld inside the bulkhead pipe.","They arrive deburred: check both faces and the bores, and file off only what is left. Do not enlarge the 250.15 mm bores: they are the bearing seats. Wipe with acetone.","Stack each set and caliper the height at 4 places: FS x3 (nominal 1.500 in). Write the real height down: it sets the end-play shim.","Try a 23228 bearing outer ring in FS."],
    check="The bearing outer ring slides into every seat ring by hand. A ring that is tight gets its laser burr filed, nothing more.")
job("R31","R","H","Drill and tap 6 cover screw holes in the front retainer FR", hrs=0.7, ppl=1, dep=["R29","S09","A25"],
    steps=["Lay the new seal cover on the FRONT face of FR, centred on the bore, with no cover hole at 6 o'clock (the outtake notch). Transfer-punch the 6 holes: they sit on a 9.70 in circle, 60 deg apart, first one at 3 o'clock.","Drill #7 (0.201 in) right through, tap 1/4-20 right through.","Cut six 1/4-20 button head screws (BOM-037, on hand) down to 3/8 in under the head and dress the thread."],
    check="With cover and washer on, no screw end sticks out of the back of FR: the front bearing's outer ring sits right against it.")
job("R27","R","H","Bevel the 7 rear seat rings (RS)", hrs=3, ppl=2, dep=["R29","C01","S05","S09","R38"],
    steps=["On hold until Sam picks the rings (R38).","The RS rings come in a UPS box (C01). Paint-marker them, caliper the 7-ring stack height at 4 places (nominal 3.500 in) and try a 23228 outer ring in each.","Stack the 7 RS rings with the notches lined up and number them 1 to 7. Ring 1 goes against the rear plate.","Seam 1 (between rings 1 and 2): grind a 30 deg bevel 1/4 in deep on both outside edges. Beside the bolt hole nearest the notch, which is only 0.246 in from the edge, go 3/16 in deep instead so the bevel does not cut into it. Seams 2 to 6: the same bevel, 3/16 in deep all round. Two bevels together make a V. No bevel in the pipe notch, and none on the bottom edge of ring 1 or the top edge of ring 7.","Do not touch the 250.15 mm bores.","Do NOT drill any holes in the rear plate SH-112: the rings are welded on, not bolted (Sam, Dec 21)."],
    check="With the rings stacked, every seam shows an even V all round.")
job("R40","R","H","Open the 8 holes in the rear seal cap RC and lip ring RC2 to 17/32 in", hrs=0.7, ppl=1, dep=["R29","S09"],
    steps=["These two rings hold the rear seal. Their 8 holes were cut at 0.406 in for the old 3/8 in screws; the 1/2-13 screws used now don't fit.","Clamp RC and RC2 flat on the drill press table, one on the other with the holes lined up. Drill all 8 holes to 17/32 in, slowly, with cutting oil.","Deburr both faces of each. Keep chips off the seal bore in RC."],
    check="A 1/2-13 screw drops through all 8 holes of the two rings together.",
    flag="Needed whichever rear bearing rings Sam picks (R38).")
job("R36","R","X","Find the missing bearing rings: 2 rear (RS) and 1 front (FS)", eta="2027-01-04",
    steps=["Counted Dec 31: 5 of 7 rear rings (one flat edge, 8 holes) and 2 of 3 front rings (no flat edge, 12 holes). All are 1/2 in thick, about 12 in outside, with a 9.85 in hole.","Look in the FedEx box (front rings) and the 4 UPS boxes (rear rings), under the paper and stuck to other rings.","If they are not there, tell Sam: SendCutSend has to send new ones.","Tick this when all 7 rear and all 3 front rings are here."],
    flag="Jan 4 is an assumed date: it only holds if the rings turn up in the lab. The rear stack can't be welded with 5 rings.")
job("R17","R","H","Protect the tapped holes from spatter", hrs=0.3, ppl=1, dep=["R15"],
    steps=["Thread a scrap bolt into each tapped hole (or plug with high-temp tape) before the plates go on the weld table. Chase the threads after welding."])
job("R28","R","X","1/4 in pipe for the pressure port (BOM-226)", eta="2026-12-29",
    steps=["1/4 NPS Sch 40 black steel, 12 in long, not galvanized. Bought Dec 14 on McMaster 2186881: check the lab."], flag="Arrival not confirmed. Dec 29 is an assumed date.")
job("R32","R","H","Cut the 3 in outtake pipe from the long length", hrs=1, ppl=2, dep=["R05","S05"],
    steps=["Measure the pipe before cutting. It must be 3 NPS Sch 40: 3.50 in outside, wall about 0.216 in. If it is not, stop and tell Sam.","Hold it down and support it on both sides of the cut, so the cut doesn't pinch the blade and the piece can't drop. A full 21 ft length weighs about 160 lb: two people.","Use one end of the pipe as the FRONT end of the stub. If it isn't square, cut a thin slice off first.","Wrap a band clamp or a strip of paper round the pipe as a guide and mark 10-1/4 in from the front end. Cut with the handheld band saw, or a cut-off wheel if the saw doesn't open far enough. Turn the pipe as you go so the cut stays square.","Mark the piece SH-109 and its FRONT end. Leave it long: B16 trims it to the final 10.07 in. Tag the rest of the pipe BOM-005 and keep it.","Deburr inside and out. "+GRIND+" On the stub, grind a band where it passes through each plate."],
    check="3.50 in outside, at least 10-1/8 in long, front end square within 1/32 in.",
    flag="The delivery paperwork lists a 10-1/8 in piece already cut, but Sam doesn't think it is here (Dec 22). If it turns up and measures right, use it and skip the cut.")
job("R18","R","H","Cut and prep the small stubs", hrs=2, ppl=1, dep=["R05","S05"],
    steps=["Saw the breather SH-122 from 2 NPS at 10.10 in (skip it if it came cut). The 4 nozzle stubs and the intake-jet lateral are no longer cut from the 1/2 NPS pipe: they come from thick-wall nipples (R33, U05).","The pressure-port stub SH-124 (1/4 NPS, 7.10 in) is cut the same way when its pipe arrives (R28). It is only needed at B16.","The outtake SH-109 has its own job (R32).","Deburr ID and OD. "+GRIND+" On each stub grind a band where it passes through each plate."])
job("R34","R","X","Water-jet stub and plug parts: nipples, hex plugs, tap, drill (BOM-368, 369, 370)", eta="2027-01-06",
    steps=["6 black steel nipples, 1/2 NPT x 8 in, Schedule 80 (thick wall: 0.840 in outside, 0.546 in bore): 4 stubs, 1 intake-jet lateral, 1 spare. Schedule 40 will NOT do: its bore is bigger than the 3/8 NPT tap drill, so there is nothing to cut threads in.","4 solid steel hex head pipe plugs, 3/8 NPT, class 3000 (2 are spares).","3/8-18 NPT tap and 37/64 in drill."],
    check="Bore of each nipple is under 37/64 in (0.578).",
    flag="Nipples and plugs are here (Dec 31): count 6 and 4. Tap due Mon Jan 4. The 37/64 drill is not at the lab and not ordered (BOM-433): Jan 6 is an assumed date.")
job("R35","R","X","2 fan spray tips, Spraying Systems H3/8U-5040 (BOM-144, 1 spare)", eta="2027-01-05",
    steps=["3/8 NPT male, brass, 11/16 in hex, 0.153 in opening. They throw a flat fan of water, 4 gpm at 40 psi."],
    flag="Not bought, waiting on Sam's OK. Jan 5 is an assumed date.")
job("R33","R","H","Tap the 4 nozzle stubs and drill the 2 sweep plugs", hrs=3, ppl=1, dep=["R34","S05","S09"],
    steps=["Stubs SH-113: cut one threaded end off 4 of the nipples, leaving 7-1/4 in. Square the cut. This is the FRONT end. The other end keeps its 1/2 NPT thread for the hose.","Front end: drill 37/64 in, 3/4 in deep, then tap 3/8-18 NPT with cutting oil. NPT is tapered, so stop when a real plug goes in 3 to 4 turns by hand. Hold the pipe in a V-block or soft jaws, straight up in the drill press.","Clean the chips out and grind the outside bright where it passes each plate.","Sweep plugs (make 2): drill 5/16 in up the middle from the threaded end, 47/64 in deep. Do not go through the head. Then drill 11/64 in square through ONE hex flat, 5/32 in below the top of the head, until it meets the 5/16 hole.","Paint a dot on the flat with the hole, and on the top of the head pointing the same way.","Blow through each plug: air comes out of the side hole only."],
    check="A plug goes 3 to 4 turns by hand into all 4 stubs. Each stub 7-1/4 in long.",
    flag="3 h is an estimate.")
job("R20","R","H","Grind weld zones on the bulkhead box plates and ribs", hrs=2, ppl=2, dep=["R14","S05"],
    steps=[GRIND,"SH-103 and SH-112: 8 strut footprints, 16 rib lines, a 1 in band around the bulkhead pipe position (10.75 in outside), the SH-112 bore edge (for BX-T2), and around each stub hole.","SH-116 ribs x16: the 3 edges that get welded (laser oxide on the edges must come off).","Ribs: cut a 3/8 in x 45 deg corner off the inner REAR corner of each one, so it clears the pipe weld (B25). Mark that end REAR.","Caliper the height of one rib, plate edge to plate edge, and write it down. The drawing says 4.567 in. It decides the weld size at the front plate (B15)."])
job("R26","R","H","Cut the box sleeve to length", hrs=2, ppl=2, dep=["R06","R09","R29"], cancel="Replaced Jan 1, 2027: an outside shop makes the whole pipe to size (SH-131, job R37). Don't cut the 10 in pipe: the shop needs all of it.")
job("R21","R","H","Bevel the sleeve and grind the weld edges on the BX-A rings", hrs=1.5, ppl=1, dep=["R26","S05"], cancel="Replaced Jan 1, 2027: an outside shop makes the whole pipe to size (SH-131, job R37). It comes already bevelled, and the 6 thin BX-A rings are not used.")
job("R37","R","X","Bulkhead pipe SH-131 machined by an outside shop from our 10 in pipe", eta="2027-01-21", dep=["R06"],
    steps=["One steel pipe that replaces the lab-cut sleeve and the 6 thin BX-A rings. It sits between the two bulkhead plates, holds the front bearing and sets the distance between the plates.","We supply the steel: our own 10 in pipe (BOM-007), measured first (R06). It has no mill certificate.","The shop faces it to 4.720 in long (+/-0.005), bores the front 1.520 in to 9.855 in (+/-0.002) for the bearing, and cuts a 45 deg bevel on the rear end. The outside and the rest of the inside stay as they are.","The shop writes the measured bore and length on the packing slip.","Quotes were asked from 3 shops on Jan 1, with replies due Wed Jan 6. Nothing is ordered yet."],
    flag="Jan 21 is an assumed date: pipe at the shop about Thu Jan 7, then 2 weeks. No shop has given a price or a delivery time yet. Each week more or less moves the box by about a week.")
job("R38","R","X","Sam picks the bearing rings: one-piece from the shop, or our laser-cut rings", eta="2027-01-07",
    steps=["The shops also quote two optional rings: SH-132 (one 3.500 in thick rear ring instead of the 7 RS rings, with the 8 bolt holes already tapped) and SH-133 (one 1.500 in front ring instead of the 3 FS rings).","Until Sam picks, do NOT bevel, clamp or weld the 7 rear rings.","Laser-cut rings picked: R27, B27, B28 and B29 go ahead as written.","One-piece rear ring picked: R27, B27, B28 and the drilling in B29 are not needed."],
    flag="Jan 7 is an assumed date: the day after the quotes are due.")
job("R39","R","H","Check the shop-made pipe SH-131", hrs=0.5, ppl=1, dep=["R37","S06"], hold=True,
    steps=["Compare the packing slip with the drawing: bore 9.853 to 9.857 in, length 4.715 to 4.725 in.","Caliper the length at 4 places and write the biggest and smallest on the pipe.","Slide a clean 23228 outer ring into the front bore. It should drop in by hand with a little play: the bore is made slightly big because welding shrinks it.","Wipe it clean. Keep grit and spatter off the bore."],
    check="Longer than the longest bulkhead strut (4.710 in on Dec 31) at all 4 places. Bearing ring goes in by hand.",
    flag="If a strut is longer than the pipe, file that strut down. Do not shim the pipe.")
job("R22","R","H","Lay out the strut and rib positions on both bulkhead plates", hrs=1.5, ppl=2, dep=["R20"],
    steps=[CLOCK,"Use the breather hole (12 o'clock) and outtake hole (6 o'clock) as the clock reference on each plate.","Scribe each 2 x 2 in strut footprint centred on R 8.864 in on its tube line, and the paired rib lines either side of each tube line from R 5.43 to R 7.75 in. Centre-punch the corners.","Do the SAME layout on both plates and check the two match by laying one on the other (front faces out)."])
job("R23","R","H","Grind weld zones on the thrust box parts", hrs=2, ppl=2, dep=["R14","S05"],
    steps=[GRIND,"SH-117 and SH-104: 8 strut footprints, band lines, gusset lines, socket ring circle and the 2 pin-block spots on SH-117's rear face.","SH-114 bands x8 and SH-106 gussets x4: welded edges."])
job("R24","R","H","Lay out the thrust box strut, band and gusset positions", hrs=1, ppl=2, dep=["R23"],
    steps=[CLOCK,"Struts on SH-117 and SH-104 at R 8.864 on the 8 tube lines. Bands between struts with ends 0.083 in clear of the struts. Gussets from the ring-plate ID to the band face (positions from the CAD).","Pin holes on SH-117 are at 3 and 9 o'clock: they set the clock."])

# ---------------- U: sub-welds ----------------
job("U05","U","H","Intake-jet lateral: cope the pipe and drill the jet hole", hrs=1.5, ppl=1, dep=["R34","R32","S09"],
    steps=["Lateral: cut 3-1/2 in from one end of a 1/2 NPT x 8 Schedule 80 nipple (BOM-368), keeping that end's thread. The threaded end is the OUTER end and takes the 45 deg street elbow (BOM-145).","Cope the cut end to fit the 3.5 in stub OD at 45 deg (grinder, file or hand plasma). Its centreline meets the stub centreline 9.07 in from the front end (1.0 in from the rear end once trimmed to 10.07 in). The lateral leans toward the FRONT, so the jet fires toward the rear. Seen from either end, it sits 74 deg from the direction of the machine centre, toward the 3 o'clock side (changed from 60 deg on Dec 22, so its elbow clears the bearing rings and the frame tube).","Jet hole: 11/64 in (NOT the old 0.62 in port), through the stub wall at 45 deg, on the lateral's centreline. File a small flat and start with a centre drill so the bit can't skate. Stub in a V-block tilted 45 deg on the drill press.","Set the lateral over the hole and look down it: the hole must sit in the middle. Deburr the hole inside the stub."],
    check="11/64 in drill passes down the lateral and through the hole.",
    flag="The small hole IS the jet: there is no separate tip to buy. If it clogs, take the elbow off and push a rod through.")
job("U06","U","W","Seal-weld the intake-jet lateral to the outtake stub", hrs=0.5, dep=["U05","S25"],
    steps=["Tack 3 places, then weld all round. Keep spatter off the pipe thread (tape or a cap).","Run an 11/64 drill by hand through the jet hole afterwards to clear anything that dripped in."],
    weld=[("1/2 in Sch 80 lateral to SH-109 outtake stub","1/8 in fillet, all round, seal","1 joint")])
job("U08","U","X","45 deg elbow for the intake jet on hand (1 of the 5 in BOM-407)", eta="2026-12-30",
    flag="Ordered Dec 29, McMaster 2794776, due Dec 30.")
job("U07","U","H","Inspect the sub-weld, elbow on", hrs=0.5, ppl=1, dep=["U06","U08"], hold=True,
    steps=["Wire-brush, fillet-gauge the lateral weld, look for pinholes or cracks. Grind out and re-weld any pinhole (it is a water barrier).","Then screw a 45 deg elbow (BOM-407) onto the lateral with PTFE paste. It has to go on now: once the pipe is in the box, the rear plate leaves no room to turn it. Point its open end outward, away from the pipe, square to the pipe's length (up and to the right, 37 deg above level, seen from the rear). Plug the open end."])
job("D09","D","X","Water manifold, hoses, elbows, barbs and clamps on hand (BOM-146, 406 to 412)", eta="2027-01-05",
    steps=["Manifold: hex aluminum block, McMaster 3490N112, 3/4 NPT in, 5 x 1/2 NPT out.","5 iron elbows 45 deg 44605K123, 10 barbs 5350K82, 10 ft of 1/2 in rubber hose 7879N29, 1 inlet barb 5350K46, 50 ft of 1 in clear hose 5796K11, 10 small clamps, 2 clamps for the 1 in hose (BOM-138)."],
    flag="Manifold, elbows, barbs and 1/2 in hose ordered Dec 29, due Dec 30. The 1 in hose (BOM-146) and inlet barb (BOM-410) are not ordered. Jan 5 is an assumed date.")

job("R30","R","X","Shim ring for the thrust disc received (SendCutSend)", eta="2027-01-14",
    steps=["Steel ring, 8.75 in inside x 9.25 in outside, cold rolled sheet, 0.135 in thick. It sits between BX-T1 and the rear plate so the thrust goes straight into the plate.","The order is on hold until Sam orders the shop-made pipe (R37), because the pipe sets the space: 4.720 - 4.567 = 0.153 in. That is the 0.135 in ring plus about 0.018 in of steel shim stock (BOM-240).","Caliper the ring when it arrives."],
    flag="Not bought, order on hold. Jan 14 is an assumed date: ordered Jan 7, then about a week.")

# ---------------- B: bulkhead box ----------------
job("B21","B","X","Box weld sizes and the thrust plug check confirmed by Sam", eta="2026-12-21",
    steps=["Approved by Sam Dec 21, 2026. Numbers: Google Doc 'Bulkhead box welds and thrust plug check (B21)' in the Drive.","Plug to rear plate: 3/16 in deep groove, both faces, plug flush (B22, B23).","Bulkhead pipe (then called the sleeve) to rear plate: full penetration + 1/4 in fillet outside + 3/16 in inside, on the bench (B24, B25).","The BX-A seams (B26) are gone since Jan 1: the shop-made pipe is one piece. Pipe to the front plate: 1/4 in fillet on the outside (B15).","A shim ring under BX-T1 carries the thrust into the rear plate (R30, A20)."])
job("B22","B","H","Fit the thrust plug BX-T2 flush in the rear plate bore", hrs=1.5, ppl=1, dep=["R29","R20","F01"],
    steps=["Grind a 45 deg bevel 3/16 in deep on both edges of the plug and both edges of the SH-112 bore, so each face makes a V 3/16 in deep.","SH-112 flat on F1, REAR face down. BX-T2 (219.6 mm outside) drops into the 220 mm bore and sits FLUSH with the plate on both faces. It no longer stands 0.083 in proud.","Centre it with even gaps (about 0.008 in all round)."],
    check="Flush on both faces at 4 places. It must never stand proud on the front face.")
job("B23","B","W","Weld the thrust plug BX-T2 into the rear plate", hrs=1.5, dep=["B22","B21","S25"],
    steps=["Tack at 4 places. Check it is still flush.","Weld both faces in short, opposite runs so the plate stays flat. Grind both faces flush.",COOL],
    weld=[("BX-T2 plug to SH-112 bore","Groove weld 3/16 in deep, both faces, all round, ground flush","1 ring joint, both faces")],
    check="No weld or plug stands above the front face. Straightedge across the plate: no gap over 1/32 in.")
job("B24","B","H","Fit the bulkhead pipe on the rear plate (on the bench)", hrs=0.7, ppl=2, dep=["B23","F03","R39","R22"],
    steps=["SH-112 flat on F1, REAR face down, clocked to the table lines and clamped so it stays flat.","Stand the shop-made pipe SH-131 on it, bevelled REAR end down, bearing bore up, centred on the plate bore. No struts and no ribs yet: the weld has to be reached from outside and inside."],
    check="Pipe concentric with the plate bore within 1/32 in and square to the plate.")
job("B25","B","W","Weld the bulkhead pipe to the rear plate, outside and inside", hrs=2.5, dep=["B24","S25"],
    steps=["Preheat the joint to 200 F (temp stick) before every pass: this pipe has no mill certificate.","4 tacks at 12, 6, 3, 9 o'clock.","Fill the outside bevel in several passes, in opposite quarters (12-3, 6-9, 3-6, 9-12), then add a 1/4 in fillet on top.","From inside, grind the root until only clean, solid weld shows, then weld a 3/16 in fillet all round inside. Do not make it bigger: the disc BX-T1 has to clear it.",COOL],
    weld=[("Bulkhead pipe SH-131 to rear plate SH-112","Full penetration from the outside bevel + 1/4 in fillet outside + 3/16 in fillet inside, 200 F preheat","1 ring weld in 4 quarters, both sides")],
    check="BX-T1 on shims as thick as the shim ring (R30) drops in without touching the inside weld. Inside weld toe stays outside a 9.35 in circle (the shim ring is 9.25 in). Plate still flat within 1/32 in. The bearing outer ring still goes into the front bore by hand.",
    flag="This is the joint that carries the machine's push. No crack, no gap at the root. If the root won't clean up, STOP and tell Sam.")
job("B26","B","W","Stack the 6 BX-A rings on the sleeve and weld the seams", hrs=2, dep=["B25"], cancel="Replaced Jan 1, 2027: an outside shop makes the whole pipe to size (SH-131, job R37). The bearing bore is part of it, so there are no rings to stack or weld.")
job("B01","B","H","Fit-up: struts onto the rear plate", hrs=1, ppl=2, dep=["B25","R12","R17","R09"],
    steps=["SH-112 with the bulkhead pipe welded on, flat on F1, REAR face down, clocked to the table lines.","Stand the 8 struts B1-B8 on their footprints, numbered end up as marked."],
    check="No strut stands higher than the pipe. Straightedge across the pipe, over each strut.")
job("B02","B","H","Fit-up: front plate on top, clock and clamp", hrs=1, ppl=3, dep=["B01"],
    steps=["Lower SH-103 (FRONT face up) onto the bulkhead pipe. The pipe carries it; the struts are a little shorter.","Clock it to SH-112: slide the breather stub and the outtake stub through both plates as alignment pins.","Push disc A through the front plate bore into the pipe so the front seat lines up.","Clamp with F2 at 4 places, light pressure."],
    check="Plate gap measured at 8 places is within 0.005 in of each other.")
job("B03","B","H","Shim every strut to the bulkhead pipe", hrs=1.5, ppl=2, dep=["B02","S06"],
    steps=["First check the plate sits down on the pipe all round. The pipe sets the gap, so the pipe is never shimmed.","Feeler each strut top at all 4 sides. Every strut needs a shim: about 0.010 in on the longest, more on the others. Record it on the record sheet.","Stack full 2 x 2 in steel shims to that reading and slide them in. No strips or part pads.","Re-check: a 0.002 in blade must not enter at any strut."],
    check="0.002 in blade does not enter at any strut.",
    flag="0.002 in for the bulkhead struts is a recommendation (same reason as the thrust-box struts). The build plan only says plate gap within 0.005 in.")
job("B04","B","H","Gun-reach trial before any tack", hrs=0.3, ppl=1, dep=["B03"],
    steps=["With the welder's gun (no arc), try to reach every joint inside the 4.7 in slot between the plates: rib to pipe, rib to plate, pipe to front plate and the inner face of each strut.","Note which joints can't be reached with the box rear-down. Those are done after the box is flipped (B14). If a joint can't be reached in either position, STOP and tell Sam."])
job("B05","B","W","Tack the struts and the bulkhead pipe", hrs=1, dep=["B04","S25"],
    steps=[TACK,"Struts: 2 tacks per end on opposite flats, top and bottom, in opposite pairs 1-5, 3-7, 2-6, 4-8.","Bulkhead pipe: 4 tacks at the front plate, between the rib lines."],
    weld=[("Struts B1-B8 to SH-103 and SH-112","Tacks only","32 tacks"),("Bulkhead pipe to SH-103","Tacks only","4 tacks")])
job("B06","B","H","Re-feeler after tacking, try the bearing", hrs=0.5, ppl=1, dep=["B05"], hold=True,
    steps=["Feeler all 8 struts again. If any gap opened past 0.002 in: break that tack, re-shim, re-tack.","Slide disc A or a clean 23228 outer ring into the pipe's front bore. Take the bearing out again before any welding."],
    check="0.002 in blade does not enter anywhere. The seat bore still takes the bearing by hand.")
job("B07","B","H","Fit the 16 ribs", hrs=1, ppl=2, dep=["B06"],
    steps=["Slide the ribs in as pairs on each tube line, on the scribed lines, from the pipe to the strut. The trimmed corner goes to the REAR plate, over the pipe weld.","Push each rib tight against the REAR plate; any gap goes at the front. Expect about 0.15 in there, because the pipe is 4.720 in long and the ribs are 4.567 in. Measure it at 3 or 4 ribs and write it down for B15.","Check each rib touches the pipe and the rear plate; a gap over 1/16 in gets the gap added to the fillet leg."])
job("B08","B","W","Tack the 16 ribs", hrs=1, dep=["B07"],
    steps=[TACK,"2 tacks per rib: one at the pipe, one at a plate. Work in opposite pairs of lines."],
    weld=[("Ribs SH-116 to bulkhead pipe and plates","Tacks only","32 tacks")])
pairs = [("1","5"),("3","7"),("2","6"),("4","8")]
n=9
for a,b in pairs:
    job(f"B{n:02d}","B","W",f"Weld ribs on lines {a} and {b}: rib to bulkhead pipe", hrs=1.2, dep=[f"B{n-1:02d}"] if n>9 else ["B08"],
        steps=["Pipe area preheated to 200 F before each weld (temp stick).","Weld each rib to the pipe on both sides, full depth (4.57 in, vertical-up in the slot). Start at the rear plate end.",COOL,"Check the plate gap at 4 places after this step. If it closed more than 0.005 in anywhere, tell Sam before going on."],
        weld=[(f"Ribs on lines {a} and {b} (4 ribs) to bulkhead pipe","1/4 in fillet, both sides, full depth","8 welds x 4.57 in")])
    n+=1
job("B13","B","W","Rear plate joints with the box rear-down (all reachable)", hrs=3, dep=["B12"],
    steps=["Box still rear plate down. Weld every joint at the REAR plate that the gun reached in B04, in opposite pairs of lines (1-5, 3-7, 2-6, 4-8):","1) Ribs to SH-112, 1/4 in both sides, full 2.33 in.","2) Struts to SH-112, 3/16 in all round.",COOL+" Check the plate gap at 8 places after each pair of lines."],
    weld=[("16 ribs to rear plate SH-112","1/4 in fillet, both sides, full length (2.33 in)","32 welds"),
          ("8 struts to rear plate SH-112","3/16 in fillet, all round","8 x 8 in")])
job("B14","B","H","Flip the box front-plate down", hrs=0.5, ppl=4, dep=["B13"],
    steps=["Let it cool. Lift with 4 people or the hoist (about 150 lb). Set it on F1 front plate down on clean scrap strips so the front face is not marked.","Keep the clamps on."], safety="Lift with legs, gloves on, hot metal marked HOT.")
job("B15","B","W","Front plate joints with the box front-down", hrs=4.5, dep=["B14"],
    steps=["Same order at the FRONT plate, in opposite pairs of lines:","1) Ribs to SH-103, both sides, full 2.33 in. Weld leg = 1/4 in + the gap measured in B07: about 0.40 in with the expected 0.15 in gap. Two or more passes, brushed clean between them. If any gap is over 3/16 in, STOP and tell Sam.","2) Front end of the bulkhead pipe to SH-103, 1/4 in on the outside, between the ribs, 4 quarters. The 12 front bolt holes come through right beside this pipe: stop the weld 3/16 in each side of every hole so no thread gets welded.","3) Struts to SH-103, 3/16 in all round.","Also finish any rear-plate joints that could not be reached in B13 (flip back if needed).",COOL+" Check the gap at 8 places after each pair."],
    weld=[("16 ribs to front plate SH-103","Fillet, 1/4 in + the gap: about 0.40 in (provisional until B07 is measured), both sides, full length (2.33 in)","32 welds"),
          ("Bulkhead pipe to front plate SH-103","1/4 in fillet, outside, between the ribs, stopping 3/16 in each side of the 12 bolt holes","1 ring weld in 4 quarters"),
          ("8 struts to front plate SH-103","3/16 in fillet, all round","8 x 8 in")])
job("B27","B","H","Clamp the 7 rear seat rings into one stack", hrs=0.7, ppl=2, dep=["R27","R36","R38"],
    steps=["Only for the laser-cut rings (R38).","Work on the flat table, not on the box. All 7 rings must be here. Ring 1 at the bottom, notches and holes lined up.","Line up the bores: slide a clean 23228 bearing or disc A (F3) through all 7 and tap the rings with a rubber mallet until it slides freely.","Clamp hard with 4 or more C-clamps, or 3/8 threaded rod and nuts through the bolt holes.","Take the bearing OUT before any tack or weld: welding current and spatter ruin it."],
    check="A 0.002 in feeler does not go between any two rings. The bearing outer ring slides through by hand.")
job("B28","B","W","Weld the 6 seams of the rear seat stack", hrs=3, dep=["B27","S25"],
    steps=["Only for the laser-cut rings (R38).","Tack every seam at 4 places, then weld in short runs on opposite sides. Weld from notch edge to notch edge, not inside the pipe notch.","Seam 1: fill the 1/4 in V. Seams 2 and 3: fill the 3/16 in V. All of the way round.","Seams 4, 5 and 6: fill the 3/16 in V in 8 stitches, each 2 in long, evenly spaced. Two of them end at the notch edges.",COOL+" Welding shrinks the bore, so keep the heat low.","Leave no crown over 1/16 in."],
    weld=[("RS seam 1 (rings 1 to 2)","Groove weld 1/4 in deep, outside, all round except the notch","1 seam"),
          ("RS seams 2 and 3","Groove weld 3/16 in deep, outside, all round except the notch","2 seams"),
          ("RS seams 4, 5 and 6","Groove weld 3/16 in deep, outside, 8 stitches x 2 in","24 stitches")],
    check="No cracks, every V filled flush.")
job("B29","B","H","Dress the rear seat bore and tap the seal cap holes", hrs=2.5, ppl=2, dep=["B28","S09"],
    steps=["When the stack is cold, try a clean 23228 outer ring. The bore probably closed a few thousandths of an inch.","If it is tight, dress the high spots with a flap wheel, a little at a time, and try the bearing often. Never force the bearing.","Rear end (rings 7 and 6): drill the 8 holes to 27/64 in, 1-1/8 in deep, and tap 1/2-13 about 1 in deep.","Deburr and blow out every chip."],
    check="The bearing outer ring slides all the way through by hand, without rocking. 1/2-13 screws run in 1 in by hand.",
    flag="If the bearing is tight by more than about 0.010 in, STOP and tell Sam before grinding.")
job("B30","B","W","Weld the rear seat stack to the rear plate", hrs=1.5, dep=["B29","B15"],
    steps=["Box still front plate down. Set the stack on the rear plate, ring 1 down, with its notch over the outtake hole (6 o'clock).","Centre it: the distance from the stack's bore to the plug's bore (BX-T2) must be the same at 4 places, about 1.97 in. Clamp. Tack at 4 places and measure again.","Weld the outside of ring 1 to the plate: 1/2 in fillet for the first 3 in on each side of the notch, 3/8 in everywhere else. Several passes, opposite quarters.","Start and stop 1/4 in away from the outtake hole, so the pipe still drops in. Grind off anything that hangs over the hole.",COOL],
    weld=[("RS stack to rear plate SH-112","3/8 in fillet outside, all round except the notch; 1/2 in for 3 in on each side of the notch","1 ring weld in 4 quarters")],
    check="Bore centred within 1/32 in. The bearing outer ring still slides in by hand.",
    flag="This weld and seam 1 carry the rear bearing's sideways load (299 kN at full push). No undercut, no cracks.")
job("B16","B","H","Fit the stubs through both plates", hrs=1, ppl=2, dep=["B30","U07","R18","R28","R33"],
    steps=["Breather SH-122 at 12 o'clock (plain pipe: no hole, no fitting), outtake SH-109 at 6 o'clock (no grate bars; lateral where the CAD shows it), 4 nozzle stubs SH-113 at 270, 315, 45 and 90 deg, pressure-port stub SH-124 at 135 deg.","The breather, outtake and pressure port end FLUSH with the front face of SH-103 (Z 6.0). Set them with a straightedge.","The 4 nozzle stubs stick out 1/8 in in FRONT of that face, tapped end to the front, so the weld lands on the pipe and not in the thread. Set them with a 1/8 in spacer.","Hold one FS ring on the front face: its notch must clear the outtake pipe. At the rear, the pipe passes through the notch in the welded RS stack and the lateral passes the flat.","Mark and trim the drive-bay ends to the CAD length (outtake and breather to Z 16.07)."],
    check="Nozzle stubs 1/8 in proud (0.10 to 0.15 in), tapped end forward. The rest flush.")
job("B17","B","W","Seal-weld the stubs at both plates", hrs=2, dep=["B16"],
    steps=["Tack each stub, then weld all round at the front plate and at the rear plate.","Outtake at the rear plate: the RS rings cover the side of the pipe nearest the centre. Weld the part you can reach, about 3/4 of the way round. The all-round weld at the front plate is the water seal.","Grind the outtake's front-face weld flush (muck side) where the FS seat rings sit. Leave the 4 nozzle stub welds as they are: do NOT grind those.","Keep a steel plug (BOM-369) loosely in each nozzle stub while welding to keep spatter off the thread. After it cools, run the 3/8 NPT tap in by hand to clean the thread."],
    weld=[("Outtake stub SH-109 to SH-103 (front)","3/16 in fillet, all round, seal","1 joint"),
          ("Outtake stub SH-109 to SH-112 (rear)","3/16 in fillet, about 3/4 round, outside the RS rings","1 joint"),
          ("Breather stub SH-122 to both plates","1/8 in fillet, all round, seal","2 joints"),
          ("4 nozzle stubs SH-113 to both plates","1/8 in fillet, all round, seal","8 joints"),
          ("Pressure-port stub SH-124 to both plates","1/8 in fillet, all round, seal","2 joints")])
job("B18","B","H","Clean and inspect every bulkhead box weld", hrs=1.5, ppl=2, dep=["B17"], hold=True,
    steps=["Wire-brush off the glass (silicate) islands and spatter. Chase the 12 front tapped holes and the 8 in the rear seat stack.","Fillet-gauge every weld. Look for cracks, undercut, porosity, unfilled craters. Mark repairs in yellow and have the welder fix them.","Seal welds: no pinholes anywhere."],
    check="Every weld at or over its size; no cracks or pinholes.")
job("B19","B","H","W1 hold point: try the bearing seats, measure, photograph", hrs=1.5, ppl=2, dep=["B18","R30"], hold=True,
    steps=["No boring any more: the box has to work as welded. Slide a clean 23228 outer ring through the front plate and into the pipe's front bore. Welding shrinks the bore a few thousandths: if it is tight, dress the high spots with a flap wheel, a little at a time. If it is a little loose, that is fine: Loctite 660 fills it (A09).","Drop the shim ring and BX-T1 (REAR face down) through the pipe: BX-T1 must sit flat on the ring and touch neither the plug nor the inside weld.","Shim ring pack = measured plate gap minus 4.567 in, about 0.153 in (0.135 ring + 0.018 stock). Write it down for A02.","Try FS x3 on the front with 2 bolts. Slide the bearing outer ring into the welded rear seat, and try RC2 and RC on it with 2 screws.","Plate parallelism: gap at 8 places. Front face flatness with the straightedge in 4 directions. Record it, photograph the box and every weld group.","Wipe the seats with light oil and cover them."],
    check="Bearing goes in by hand, BX-T1 does not rock on the shim ring, all bolt holes line up. This is gate W1.")

# ---------------- G: wedge ----------------
job("G01","G","X","CH-110 wedge blade: laser-cut blank arrives (BOM-320)",
    steps=["The blade is the 1/2 in hard-steel point at the centre of the cutterhead (blank 7.5 x 2.285 in).","It is a laser-cut 1/2 in AR500 blank from SendCutSend, and the bevels are ground by hand (G02). Cut file: CH-110 Wedge Blade RevD in scs-batch2-combined-dec21/pending-card. Do not use RevC: it is 0.19 in too short.","When it arrives, measure it: 7.5 in wide, 2.285 in from the flat back edge to the point, 1/2 in thick."],
    flag="In the SendCutSend cart since Jan 1, not ordered yet, so it has no date. If ordered Jan 1, it arrives Jan 7 at the earliest.")
job("G02","G","H","Grind the bevels on the wedge blade", hrs=2.5, ppl=1, dep=["G01"],
    steps=["Grind a 45 degree bevel, 3/16 in, on both faces of the two V edges. This leaves a flat about 1/8 in wide along the edge. This steel is hard: use a hard grinding wheel, not a flap disc, and keep it cool.","Grind the weld edge bright."])
job("G03","G","H","Prep the wedge base layers and open the countersinks", hrs=1, ppl=1, dep=["R14","S09"],
    steps=["The 1/2 in and 1/4 in CH-110 base layers arrive deburred: file off any burr left, then grind the weld zones bright.","Open the 4 countersinks to Ø1.010 in, 82 deg, so the heads sit flush. Go slowly: only about 0.08 in of wall is left at the outer edge.","Stack the layers and clamp in line with bolts through the countersunk holes."],
    check="A 1/2-13 flat head screw sits flush in all 4 holes.")
job("G04","G","W","Weld the blade to the base", hrs=1.5, dep=["G02","G03","S25"],
    steps=["Preheat to about 300 F; check the plate maker's data sheet for the steel you actually got. Check with temp sticks.","Low-hydrogen practice: dry, clean wire; no moisture on the parts.","Weld both sides, full 7.5 in length, with end returns.","Let it cool SLOWLY (wrap in a welding blanket). Fast cooling cracks AR plate."],
    weld=[("CH-110 blade to base and strip","5/16 in fillet, both sides, full 7.5 in, end returns, preheated","2 welds + 4 returns")],
    check="No cracks at the toes after it cools (look with a light at a low angle).")
job("G07","G","X","Hardfacing wire or rod (BOM-029)", eta="2027-01-04", flag="Not bought. Jan 4 is an assumed date.")
job("G05","G","W","Hardface the bevelled edges of the wedge", hrs=1, dep=["G04","G07"],
    steps=["Thin passes along each bevelled edge.","Let cool slowly."])
job("G06","G","H","Inspect the wedge, clean the countersinks", hrs=0.3, ppl=1, dep=["G05"], hold=True,
    steps=["Countersinks still clean and a 1/2-13 FHCS sits flush. No cracks.","The CH-117 spacer (1/2 in, batch 2) goes under the wedge: check its holes line up."])

# ---------------- T: thrust box ----------------
job("T01","T","H","Drill and tap the 2 socket-ring pin blocks 1-1/4-7", hrs=1.5, ppl=1, dep=["R04","S09","P07"],
    steps=["Take 2 of the 2.5 in cubes (BOM-230, the same ones as the pipes). Leave them full size. Deburr, grind the weld edges bright, and mark one face PIPE SIDE.","Hole centre 1.23 in from the PIPE SIDE face (1.27 in from the inner face), midway across the width, so it lines up with the pin hole in SH-117.","Drill press: pilot about 1/2 in, then 1-1/8 in right through. Keep the block clamped and square.","Tap 1-1/4-7 right through. Start the tap straight in the drill press chuck, turned by hand, then finish with the long tap wrench. Cutting oil, back off every half turn.","Same job as the 28 rear pipe blocks (P03): these 2 are the practice pieces."],
    check="A 1-1/4-7 bolt runs in by hand right through the block.")
job("T16","T","X","1-1/4-7 nuts and 2 bolts on hand (BOM-345, BOM-232)", eta="2027-01-05", cancel="Dropped Jan 1, 2027 (Sam): the 2 pin blocks are threaded instead (T01), so no nuts go inside the thrust box. The 4 nuts are spares.")
job("T02","T","H","Fit the 2 heavy hex nuts over the SH-117 pin holes", hrs=0.5, ppl=1, dep=["R23","R03","T16"], cancel="Dropped Jan 1, 2027 (Sam): the 2 pin blocks are threaded instead (T01), so no nuts go inside the thrust box. They would also have hit the gussets at 3 and 9 o'clock, which sit right behind the pin holes.")
job("T03","T","W","Weld the 2 nuts inside SH-117 (do first: unreachable later)", hrs=0.5, dep=["T02","S25"], cancel="Dropped Jan 1, 2027 (Sam): the 2 pin blocks are threaded instead (T01), so no nuts go inside the thrust box. ")
job("T04","T","H","Fit-up: SH-117, struts and SH-104 on F1", hrs=1, ppl=2, dep=["R03","R24","R12","R09","F01","F02"],
    steps=["SH-117 down on F1, INSIDE face up. Nothing has to be welded inside first: no nuts.","Stand struts S1-S8 on their footprints, then lower SH-104 on top. Clamp lightly with F2."])
job("T05","T","H","Shim the thrust-box struts (0.002 in)", hrs=1.5, ppl=2, dep=["T04","S06"],
    steps=["Feeler each strut top at all 4 sides, record the biggest blade that enters.","Stack full 2 x 2 in shims to that reading. Re-check: 0.002 in must not enter anywhere. These are the most gap-sensitive struts in the machine."],
    check="0.002 in blade does not enter at any strut.")
job("T06","T","W","Tack the thrust-box struts", hrs=0.5, dep=["T05"],
    steps=[TACK,"2 tacks per end on opposite flats, opposite pairs S1-S5, S3-S7, S2-S6, S4-S8."],
    weld=[("Struts S1-S8 to SH-104 and SH-117","Tacks only","32 tacks")])
job("T07","T","H","Re-feeler the struts after tacking", hrs=0.3, ppl=1, dep=["T06"], hold=True,
    steps=["If any gap opened past 0.002 in: break the tack, re-shim, re-tack."])
job("T08","T","W","Weld the thrust-box struts", hrs=2.5, dep=["T07"],
    steps=["Opposite pairs S1-S5, S3-S7, S2-S6, S4-S8. Both ends of each strut, all round.","Joints you can't reach at the bottom: flip the box (2 people) and do them from the other side.",COOL],
    weld=[("8 struts SH-111 to SH-104 and SH-117","3/16 in fillet, all round","16 ends x 8 in")])
job("T09","T","H","Fit the 8 bands and 4 gussets", hrs=1.5, ppl=2, dep=["T08"],
    steps=["The bands (SH-114, 5.25 x 3.00 in) and gussets (SH-106, 2.28 x 3.00 in) were cut 3.00 in tall, but the plates sit about 3.145 in apart. So about 0.145 in is left over: split it evenly, about 0.07 in at each plate.","Stand each band and gusset on two 5/64 in drill bits laid flat on the lower plate. That makes the gap even top and bottom. Tack top and bottom, at least 1 in away from the bits, then pull the bits out.","Bands SH-114 between the struts, ends 0.083 in clear of the struts (a 5/64 drill bit also works as the feeler there). They are welded to the plates only, never to the struts.","Gussets SH-106 from the ring-plate ID to the band face, at 12, 3, 6 and 9 o'clock. The ones at 3 and 9 cross the pin holes in SH-117: that is right, the bolts stop inside the blocks. Skip the weld over the hole.","Measure the gap at both ends of every band with feelers and write down the biggest."],
    check="Gap 0.06 to 0.09 in at both plates, on every band and gusset. Over 0.09 in: STOP and tell Sam, because the weld has to grow.")
job("T10","T","W","Weld the bands and gussets", hrs=4, dep=["T09"],
    steps=["Weld size is 5/16 in everywhere at the plates: 3/16 in for strength plus the gap, rounded up. One pass each. Watch that the arc gets into the gap and melts both the band edge and the plate.","Weld in opposite pairs around the box. Each band: both plates, inside AND outside. The inside welds are reached through the 13.5 in hole. Don't skip them: with one side only, the weld is too weak at the overload case.","Outside, the plate sticks out only 0.07 to 0.13 in past the band's ends. Taper the weld there to what fits, fill the gap, and keep it inside the plate edge so the skin sits flat.","Gussets: both sides to both plates, 5/16 in. Gusset to band face 3/16 in (no gap there).","Flip the box so each joint is welded lying flat where you can.",COOL],
    weld=[("8 bands SH-114 to SH-104 and SH-117","5/16 in fillet, one pass, inside and outside (covers the gap of about 0.07 in)","32 welds x 5.25 in"),
          ("4 gussets SH-106 to SH-104 and SH-117","5/16 in fillet, both sides","16 welds x 2.28 in"),
          ("4 gussets SH-106 to the band face","3/16 in fillet, both sides","8 welds x 3 in")],
    flag="Hand check Jan 1: factor of safety about 2.1 at the 594 kN thrust cap and 1.5 at 800 kN. With the old 3/16 in size and this gap it would drop to 1.1 and 0.8.")
job("T11","T","X","Cierra pipe pieces delivered (BOM-031)", eta="2026-12-23",
    steps=["14 pipes at 18.00 in and 1 socket ring at 3.00 in, about 1,730 lb: forklift needed.","Delivered to the lab Wed Dec 23 (Sam). Count them and ask Cierra for the mill cert."])
job("T12","T","H","Prep the socket ring", hrs=1, ppl=1, dep=["T11","S05"],
    steps=["Check the 3.00 in ring: ends square within 1/32 in (it is used as cut). Deburr.",GRIND+" OD at the plate end; inside at the 2 pin-block spots (3 and 9 o'clock)."])
job("T13","T","H","Fit the socket ring and pin blocks on SH-117", hrs=1, ppl=2, dep=["T12","T10","T01","F03"],
    steps=["Flip the box so SH-117's REAR face is up. Disc B (F3) centres the ring on the SH-117 bore.","Set the 2 pin blocks inside the ring at 3 and 9 o'clock, PIPE SIDE face against the ring bore, flush on SH-117 over the pin holes. The full 2.5 in blocks reach 1/4 in further toward the middle than the old 2.25 in ones; the hole line stays at R 8.3125 in. Run a 1-1/4-7 bolt right through each threaded block until its end drops into the SH-117 pin hole: that lines it up.","Measure the gap between each block's flat face and the curved bore at the centre (about 0.08 in expected)."],
    check="Ring runout to the SH-117 OD within 1/32 in. Bolts run through both blocks by hand and reach into the pin holes.")
job("T14","T","W","Weld the socket ring and pin blocks", hrs=2.5, dep=["T13"],
    steps=["Tack the ring at 4 places, then weld its OD to SH-117 all round. Leave the INSIDE clear: it is the pipe spigot seat.","Pin blocks: weld to the ring bore (2 x 2.5 in sides + 2.5 in along the bore) and to the SH-117 face (both sides and the inner edge). These face welds now carry most of the bolt pull: don't skip any, and go round the corners without stopping. On the inner edge the plate sticks out only 0.30 in, so keep that one at 1/4 in. Where the block-to-bore gap at the centre is over 1/16 in, add the gap to the leg (so about 3/8 in there).","Keep the bolts in while welding so the holes stay lined up (anti-spatter on them). Back them out while warm, then run them in and out again by hand."],
    weld=[("Socket ring SH-118 OD to SH-117","1/4 in fillet, OD all round","1 ring weld"),
          ("2 pin blocks to the socket ring bore","5/16 in fillet (+ gap where over 1/16 in), both faces","2 blocks"),
          ("2 pin blocks to SH-117 face","5/16 in fillet on both sides, 1/4 in on the inner edge","2 blocks")],
    flag="Strength check Jan 1: at the full 50 bar pull-back (95 kN per bolt) the block welds have a factor of safety of 2.2, by hand calculation. Without the face welds it would be 0.5.")
job("T15","T","H","Clean and inspect the thrust box", hrs=1, ppl=2, dep=["T14"], hold=True,
    steps=["Wire-brush, fillet-gauge every weld, mark repairs.","A bolt still runs in by hand through both threaded pin blocks.","Record the box's end faces flatness (straightedge across SH-104)."])


# ---------------- C: cutterhead ----------------
job("C24","C","X","Laser batch 2, box 1 of 5 delivered (FedEx): seat rings except RS", eta="2026-12-23",
    steps=["FedEx 387257107583, delivered Dec 23, 2:08 PM.","In the box (matched by size on the SendCutSend tracker): BX-A x6 (spare since Jan 1), FS x3, BX-T1, BX-T2, BR, FR, RC, RC2. The 7 RS rear seat rings are NOT in it: they come with C01."])
job("C01","C","X","Laser batch 2, the 4 UPS boxes (SendCutSend SK637269)", eta="2026-12-28",
    steps=["4 UPS boxes, delivered Dec 28 (SendCutSend email). Count the parts against this list.",
           "1ZWK02050326995588: CH-101 lam1, lam2, lam3. 1ZWK02050332222212: CH-102 paddle x4, CH-114 gusset x4, CH-115 cutter mount plate x2, CH-117 wedge spacer.",
           "1ZX4832D0301794406: CH-113 hub ring x10 and the 12 spigot segments PJ-112. 1ZWK02050313687417: the 7 RS rear seat rings."])
job("C02","C","X","Cutterhead weld sizes confirmed by Sam", eta="2026-12-21",
    steps=["Approved by Sam Dec 21, 2026. The sizes are in C03 to C11, C26 and C27. Numbers: Google Doc 'Cutterhead and thrust ring welds (C02, N05, N06)' in the Drive.",
           "Bar layer seams: V groove 3/8 in deep, all round, but 1/8 in beside the nut pockets and bolt holes (Sam, Dec 30: changed from 5/16 in, see C25). Hub ring seams: V groove 3/16 in deep, flush. Hub to bar: 1/4 in groove at the hub outside, flush, plus 1/4 in fillet at the front.",
           "Paddle pairs: V groove 3/16 in deep. Paddles to bar and hub: 1/4 in grooves, flush, BEFORE the gussets go on. Gussets: 5/16 in flush groove at the bar, because a fillet there would hit the 7/16 nuts.",
           "Mount slices and gap blocks: 3/16 in, but in new places: the nut slots, bolt heads and plate ends block the old ones.",
           "The bar layer seams under the hub count on the 12 M10 bolts being at full torque."])
job("C18","C","X","Cutter mount hardware (BOM-358) and F436 washers (BOM-040)", eta="2027-01-04",
    steps=["8 heavy hex nuts 1/2-13; 8 socket screws 1/2-13 x 2; 8 hex bolts 7/16-14 x 2-1/2 Grade 8 with nuts; 4 flat head screws 1/2-13 x 2; F436 washers for the cutters.","The screws already bought (1/2-13 x 1-3/4 cutter, x 1-1/2 wedge) are too short for the new mount."],
    flag="The 1/2 in nuts are here (Dec 31); check the other bags. The 1/2 in washers are due Mon Jan 4.")
job("C20","C","X","Flat bar 1/2 x 3/4 for the gap blocks CH-116", eta="2027-01-04",
    steps=["About 12 in of 1/2 x 3/4 in A36 flat bar makes the 8 blocks with saw waste. SendCutSend can't cut this part."],
    flag="Zoro order (BOM-372): shipped, due Mon Jan 4.")
job("C03","C","H","Count and mark the cutterhead parts, bevel the hub rings", hrs=2, ppl=2, dep=["C01","S05","C02"],
    steps=["Count every part before grinding: CH-101 lam1, lam2, lam3; CH-113 hub ring x10; CH-102 paddle x4; CH-114 gusset x4; CH-115 mount plate x2; CH-117 spacer. Tell Sam the same day if one is missing.",
           "Mark them. lam1 is the FRONT layer (it has the 8 long nut pockets), lam2 the middle, lam3 the REAR (no small wedge holes).","The parts arrive deburred: file off any burr left, then wipe off the oil with acetone.",
           "Hub rings: grind 3/16 in x 45 deg on both outside edges of all 10. Pick the ring that will sit on the bar, make its bar-side edge 1/4 in and mark it BAR. On the ring at the other end, leave the outer (REAR) edge square and mark it REAR: the bearing sits against that face.","Grind the outside of each ring bright next to the bevels."],
    check="All 24 pieces here. 10 rings bevelled, BAR and REAR rings marked.")
job("C27","C","H","Bevel the bar layers, paddle plates and gussets", hrs=3, ppl=2, dep=["C03"],
    steps=["Bar layers, all round the outside: lam1 rear edge, lam2 both edges, lam3 front edge. Bevel at 30 deg from the plate's edge, so two layers together make a 60 deg V. Full depth is 3/8 in, measured in from the edge; that takes a little under 1/4 in off the thickness. lam2 is bevelled on both sides, so its edge comes down to about 1/16 in thick: stop there.",
           "STOP SHORT AT THE HOLES. The 8 nut pockets in lam1 are only 0.244 in from the edge, and the 8 bolt holes (15/32 in) in all 3 layers only 0.216 in. A 3/8 in bevel would cut into them. Before grinding, stack the layers and mark every pocket and hole on the edge of all 3.",
           "Next to each mark grind only 1/8 in deep: 1/2 in each side of a pocket's centre, 3/8 in each side of a hole's centre, no longer, because the length of these spots decides the strength. 3/8 in everywhere else. Do this on both layers of a seam. Too shallow can be ground deeper later; too deep can't be undone.",
           "Paddle plates: on the outer face, 1/4 in x 45 deg along the bar edge and the hub edge. On the inner face (where the two plates meet), 3/16 in x 45 deg along the top, the step and the tip.",
           "Gussets: 5/16 in x 45 deg on the outer face along the bar edge. Make 2 left and 2 right.","Grind every edge that gets welded bright, then wipe with acetone."],
    check="No bevel touches a nut pocket or a bolt hole. 2 left and 2 right gussets.")
job("C25","C","X","Bar seam depth beside the nut pockets and bolt holes decided by Sam", eta="2026-12-30",
    steps=["The first approved groove, 5/16 in all round, would have cut into the 8 nut pockets (0.244 in from the edge) and the 8 bolt holes (0.216 in). Found Dec 30 by measuring the ordered cut files.",
           "Decided by Sam, Dec 30: 3/8 in deep everywhere, 1/8 in beside each pocket and hole. By a hand estimate the lowest factor of safety is about 1.04 on the weld alone; the stress model was not run again."])
job("C04","C","H","Stack and clamp the 3 bar layers", hrs=1, ppl=2, dep=["C27","F01"],
    steps=["lam1 front, lam2, lam3 rear, on the flat table. Line up the 12 small holes (Ø10.5 mm) with 3 M10 bolts, and the 15/32 in holes with 2 of the 7/16 in bolts (or drill shanks that fit snugly). Clamp every 4 in with C-clamps so there is no gap between plates.","Feeler the seams: no gap over 0.010 in."],
    check="0.010 in blade does not enter either seam. Bolts still slide out by hand.")
job("C05","C","W","Weld the bar layer seams", hrs=5.5, dep=["C04","C02","C25","S25"],
    steps=["BEFORE THE REAL BAR: weld one 6 in V on scrap 1/2 in plate, same bevel and 3/8 in deep. Saw it across: the weld must reach the bottom of the V. Write the settings on the welder card (S25 only covered fillets).","Tack both seams every 4 in, 3/4 in long, moving the clamps as you go. Take the alignment bolts out before welding near them.","Fill both V grooves all the way round, including both ends of the bar. The ends matter: they nearly double the strength outside the paddles.","About 3 passes at full depth, 1 beside the pockets and holes. Wire-brush between passes. Runs of 3 in at most, swapping between the two seams and between opposite sides, so the bar stays flat. Go light beside the nut pockets and bolt holes, so the weld doesn't burn through into them.","Grind flush. No weld on the front or rear face.","Check flatness of the rear face with the straightedge between runs."],
    weld=[("CH-101 layer seams (2 seams, full perimeter)","V groove 3/8 in deep, 60 deg, continuous, ground flush; 1/8 in deep beside the 8 nut pockets and 8 bolt holes","2 seams, about 51 in each")],
    check="Bar flat: 0.004 in blade does not pass under a straightedge on the rear face inside the 12-hole circle. Every nut pocket and bolt hole is clear of weld.")
job("C06","C","H","Line up the 10 CH-113 hub rings on the shaft and clamp them", hrs=0.5, ppl=2, dep=["C03","J11"],
    steps=["Shaft for lining up only, no welding or tacking on it. Wipe the 140 mm chrome rod and the ring bores (140.5 mm) clean, then slide the 10 rings on: BAR ring at one end, REAR ring at the other.","Tap the rings with a rubber mallet until they are even all round and pushed tight together.","Clamp the stack from end to end on the ring walls with 3 or more C-clamps, clear of the hole.","Slide the shaft OUT and put it away from the welding. An arc strike or spatter pits the chrome, and the rings shrink as they cool and can lock onto it.","If the stack slips without the shaft, lay it in a length of angle iron or use a wooden plug instead."],
    check="No gap between rings. The shaft slid out by hand, and slides back in after clamping. Take it out again before the first tack.")
job("C26","C","W","Weld the 9 seams of the hub ring stack", hrs=2, dep=["C06","C02","S25"],
    steps=["Shaft out and well away first. With the stack clamped, tack each seam at 4 places, 1/2 in long.","If you used a wooden plug, pull it out before the full welds: it would burn and spoil the weld.",
           "Weld the 9 seams on the outside only: short runs on opposite sides, turning the stack so you weld on top. Go round all 9 seams, not one seam at a time. Keep the heat low, the wall is only 0.53 in.","Grind flush.",
           "Only when the stack is cold, check the bore with calipers at 4 depths. Welding can shrink it. File or flap-wheel high spots until it reads 140.2 mm or more everywhere.","File the outside of the last 1 in at the REAR end smooth, with no step or pinhole at the seam: the front seal V-ring sits there."],
    weld=[("CH-113 ring-to-ring seams (9)","V groove 3/16 in deep, ground flush","9 ring welds, about 21 in each")],
    check="Bore 140.2 mm or more at 4 depths. Rear end flat (it pushes on the front bearing). No weld on either end face.",
    flag="The bar is not needed for this weld, so it can be done first.")
job("C07","C","W","Weld the hub to the bar", hrs=1.5, ppl=2, dep=["C05","C26"],
    steps=["Set the stack on the bar's REAR face, BAR ring down. Centre it on the 12 bolt holes: from the edge of each hole to the hub's bore should be about 0.68 in. Measure at 4 opposite holes.","The hub is wider than the bar's middle, so it only sits on the bar along two arcs, about 4.3 in each. Clamp, tack each arc at 2 places, then measure the 4 holes again and check the hub is square to the bar.",
           "Outside: fill the 1/4 in groove along both arcs, swapping sides, and grind it flush. The paddles and gussets sit right against it.","Front side: 1/4 in fillet in the corner between the bar's round middle and the front face of the first ring, and along the short straight bar edges. Reach it from the front, top and bottom.","When cold, check the bore again at the bar end."],
    weld=[("CH-113 stack to bar, hub outside","1/4 in groove, ground flush","2 arcs x 4.3 in"),
          ("CH-113 first ring to the bar's round middle, front side","1/4 in fillet","2 places x 5.6 in")],
    check="Hub centred on the 12 holes within 1/32 in. Bore 140.2 mm or more. No weld inside the bore: the rod has to sit flat on the bar.",
    flag="The 1/32 in is a suggestion: the rod's holes are drilled through this bar later (J14), so they will match.")
job("C08","C","H","Fit the 4 paddle plates on F5", hrs=1, ppl=2, dep=["C07","C27"],
    steps=["2 paddle plates per arm side by side make each 1 in paddle, on the bar's rear face, from R 3.30 to 7.95 in. The 1/4 in bevels face out. Clamp the pair tight together.","Square to the bar within 1/2 deg with F5.","Keep the gussets off for now: they cover the paddle welds. Check that each one sits flat against its paddle, then set it aside."])
job("C09","C","W","Weld the paddles, then the gussets", hrs=5.5, ppl=2, dep=["C08"],
    steps=["Tack each paddle at both ends, check it is still square to the bar (1/2 deg), then weld. Turn the head so the groove you are filling faces up where you can.","Paddle pair: fill the V along the top, the step and the tip. Leave it flush.",
           "Paddles to bar and to hub: fill the 1/4 in grooves on both sides. Grind flush, because the gussets sit flat over them.",
           "Clamp the 4 gussets on (helper). The outer edge at the hub is up to 1/8 in open: that is normal, fill it.",
           "Nothing may stick out behind the paddles' rear edge (Z 3.75) near the hub, weld included: the front retainer's bolt heads pass 0.115 in behind it. Grind any crown flush.",
           "Gussets to bar: fill the 5/16 in groove on the outer edge. Keep it flush, 1/16 in crown at most. The 7/16 plate-bolt nuts sit 0.15 in away, so a fillet does not fit.",
           "Gussets to paddle: 1/4 in fillet along the slope and the short top edge.",
           "Gussets to hub: 1/2 in fillet, 3 passes, plus the gap. Close the paddle root up to Z 3.75.",
           "Paddle tip at R 7.95: 3/8 in fillet across the end (it is a hot spot).",
           "Alternate arms to balance heat."],
    weld=[("Paddle plate pairs: top, step and tip","V groove 3/16 in deep, flush","2 pairs x 10.6 in"),("Paddles to bar, both sides","1/4 in groove, flush, before the gussets","4 x 4.65 in"),
          ("Paddles to hub, both sides","1/4 in groove, flush, before the gussets","4 x 4.25 in"),("Gussets to bar, outer edge","5/16 in groove, flush (not a fillet: the nuts are in the way)","4 x 4.7 in"),
          ("Gussets to paddle, slope and top","1/4 in fillet","4 x 6.3 in"),("Gussets to hub, outer edge, and paddle root","1/2 in fillet + gap, fill to Z 3.75","4 x 4 in"),("Paddle tip to bar at R 7.95","3/8 in fillet","2 x 1 in")],
    check="Try a 7/16 nut at all 8 bolt holes on the rear face: it sits flat and clears the weld.")
job("C19","C","H","Cut and slot the 8 gap blocks CH-116", hrs=3, ppl=1, dep=["C20","S05","S09"],
    steps=["Saw 8 pieces of the 1/2 x 3/4 in flat bar, 1.03 in long, with the ends at 27 deg (CH-116 DXF printed 1:1 as the template).","Slot each one along the line of the cutter bolt so the bolt passes: drill a row of holes and file out. Check with a 1/2 in bolt.","Deburr, grind bright."],
    check="A 1/2 in bolt passes freely through every block at 27 deg.")
job("C10","C","H","Fit the CH-103 slices and gap blocks on the CH-115 plates in F6", hrs=2, ppl=2, dep=["C03","C19","R14","F06"],
    steps=["Two mount plates, one per arm. Each carries 2 mount blocks: 4 slices per block, 8 slices and 4 gap blocks per plate.","Clamp each plate flat on a thick backing bar so it doesn't bow while it is welded.","First grind 3/16 in x 45 deg on the bottom outside edge of the 2 end slices on each plate: they sit at the plate ends, so there is no room for a fillet.","The gap blocks set the 3/4 in gaps. The nut slots in the plate must line up with the gaps.","Gap blocks sit level with the roof or up to 0.010 in below it, never above, so the cutter rests on the slices. Roof flat across all 4 slices: check with a straightedge, or bolt a cutter on as the fixture."])
job("C11","C","W","Weld the slices and gap blocks to the CH-115 plates", hrs=3, dep=["C10","C02","S25"],
    steps=["Tack, then take the gap blocks out. They sit over the slice welds.",
           "In each gap, weld both slices to the plate: 1.1 in long, from the edge of the nut slot toward the bolt hole. Stop 1.05 in from the plate's centreline: the 7/16 bolt head goes right behind it.",
           "Plate ends: fill the 3/16 in groove along the end slices, full 4 in, flush.",
           "Slices that touch each other in pairs get no weld between them.",
           "Put the gap blocks back. Weld each one to both slices from the open side of the gap: 1/2 in down the inner end and 1/2 in along the underside.",
           "Short runs, alternate ends. Leave it clamped until it is cold.","Keep weld out of the nut slots and off the roof."],
    weld=[("CH-103 slices to CH-115, in the gaps","3/16 in fillet, 1.1 in, on the side away from the nut slot","16 welds"),("CH-103 end slices to CH-115 at the plate ends","3/16 in groove, flush, full 4 in","4 welds"),("CH-116 gap blocks to the slices","3/16 in fillet, 1 in each side","16 welds")],
    check="A 7/16 bolt head drops into every gap and sits flat.")
job("C21","C","H","Check the mount plates: flat, nuts and cutter bolts fit", hrs=1, ppl=1, dep=["C11","C18"], hold=True,
    steps=["Straightedge along the back of each plate.","Drop a heavy hex nut in each of the 8 slots and run a cutter bolt into it through the slices at 27 deg.","Trial-fit a cutter on each seat."],
    check="Plate back flat within 1/32 in, every cutter sits flat on its seat, every bolt starts by hand.", flag="The 1/32 in is a suggestion.")
job("C14","C","H","Clean, inspect and check the bar's rear face", hrs=1, ppl=1, dep=["C09"], hold=True,
    steps=["Wire-brush, fillet-gauge every weld.","Look at the bar face inside the hub: this is what seats on the end of the rod. Remove any spatter. Check it with a short straightedge and feelers."],
    check="0.004 in blade does not pass under the straightedge inside the hub.")
job("C16","C","H","Tap the 4 wedge holes (1/2-13)", hrs=0.7, ppl=1, dep=["C14","S09"],
    steps=["The 27/64 in tap-drill holes are already laser-cut in lam1 and lam2. Chase them with a 27/64 bit, then tap 1/2-13, about 1 in deep.","lam3 has no holes there, so they are blind: use a bottoming tap for the last threads."],
    check="A 1/2-13 screw runs in 3/4 in or more by hand in all 4.")
job("C22","C","H","Bolt the mount plates to the bar with the nuts inside", hrs=1.5, ppl=2, dep=["C21","C14","S08"],
    steps=["Put the 8 heavy hex nuts in the lam1 pockets, plate on top so the nuts are trapped.","8 bolts 7/16-14 x 2-1/2 Grade 8 through the plate and all 3 layers, nuts on the back. Start a cutter bolt in each nut before tightening so the nuts are lined up.","Torque, then grind each bolt tail flush with its nut: there is only 0.125 in to the front ring."],
    check="All 8 cutter bolts still run in by hand. No bolt tail sticks out past its nut.", flag="The 7/16 bolt torque is not in the records; confirm it.")
job("C23","C","X","Anti-stick coating picked and bought", eta="2027-01-04",
    steps=["Scott Wells' advice for the Bastrop clay. Sam picks the product."], flag="No product chosen. Jan 4 is an assumed date.")
job("C17","C","H","Coat the cutters with anti-stick coating", hrs=0.5, ppl=1, dep=["C23"],
    steps=["Scott Wells' advice for the Bastrop clay. Coat the 8 cutters (4 spares too) except the carbide tip and the seat face."])

# ---------------- J: spindle rod ----------------
job("J11","J","X","140 mm chrome rod delivered (CRC, 17 in, BOM-348)", eta="2026-12-30",
    steps=["Induction-hardened chrome rod, 140 mm, 17 in long, about 115 lb, by Old Dominion freight.","Old Dominion wrote on Dec 29 that delivery is set up for Wed Dec 30. Have 2 people there to unload, and check the crate and the chrome for damage before signing."])
job("J12","J","X","M10 tap set and 8.5 mm drill bits (BOM-354)", eta="2027-01-06",
    steps=["M10 x 1.5 plug and bottoming taps, 1/2-13 bottoming tap, and 2 x 8.5 mm bits."],
    flag="Taps due by Sat Jan 2. The 8.5 mm bits are not at the lab and not ordered (BOM-433): Jan 6 is an assumed date.")
job("J13","J","H","Receive and measure the rod", hrs=1, ppl=2, dep=["J11","S11"],
    steps=["OD with a micrometer at 6 places (140 mm). Look for dents in the chrome.","Check both sawn ends with a square. There is no lathe to face them, and the cutterhead bar seats on the front end: pick the squarer, flatter end as the FRONT.","The model shows 16.6 in; the rod is 17 in. The extra 0.4 in stays on at the REAR, so tell whoever does the motor mount."],
    check="Front end square within 0.005 in across the face. If not, file it flat with a straightedge and marking blue before drilling.",
    flag="The 0.005 in is a suggestion; no end-squareness limit is in the records.", safety="115 lb: hoist or forklift, soft slings on the chrome.")
job("J14","J","H","Drill the 12 head-bolt holes in the front of the rod (8.5 mm)", hrs=3, ppl=2, dep=["J13","J12","C14"],
    steps=["Stand the rod upright on the drill press base, front end up, strapped to a V-block.","Use the welded cutterhead as the drill guide: slide its hub over the rod until the bar sits on the end. The hub centres it and the 12 holes (3.75 in circle) are already in the bar. Mark the head and the rod so they always go back the same way.","Spot each hole with a 10.5 mm bit through the bar, lift the head off, then drill 8.5 mm, 1.1 in deep (22 mm of thread plus the drill point). Peck and use cutting oil. The core is soft; only the outside 0.05 in is hardened."],
    check="All 12 holes line up with the bar and are square to the face.")
job("J15","J","H","Tap the 12 front holes M10 x 1.5", hrs=2, ppl=1, dep=["J14"],
    steps=["Tap with the press as the guide, plug tap then bottoming tap, 22 mm of full thread. Back out often: a broken tap here ruins the rod.","Blow out every chip."],
    check="An M10 screw runs in 22 mm by hand in all 12.")
job("J16","J","H","Drill and tap the 8 rear holes 1/2-13 for the coupling hub", hrs=3, ppl=2, dep=["J15"],
    steps=["Turn the rod over. 8 holes on a 4.0 in circle, 27/64 in drill, tap 1/2-13.","Make a scrap-plate drill guide from the CAD pattern. Centre it on the rod.","This has to be done before the rod goes into the box."],
    flag="The coupling is not bought and the motor side is paused. If a different coupling is picked, this pattern changes: check with Sam before drilling. Thread depth is not in the records.")
job("J17","J","H","Clean the rod and dry-fit every ring and bearing", hrs=1.5, ppl=2, dep=["J16","R29","C07"], hold=True,
    steps=["Deburr the ends and put a small lead on the edges so the bearings start easily. Solvent-wipe.","Slide on, dry: both 23228 bearings, the 29328 thrust bearing, the BR backing ring, one CH-113 ring and then the finished hub.","Bolt the head on with 3 bolts and measure the gap between the hub's rear end and where the front bearing will sit."],
    check="Everything slides on by hand. The head seats on the rod end, not on the hub.")

# ---------------- M: shell frame ----------------
job("M01","M","H","Notch intermediate ring plate 1 at 6 o'clock (approved deviation)", hrs=1, ppl=1, dep=["R03","S10"],
    steps=["On SH-105 ring 1 (the one at Z 18.23, nearest the bulkhead): plasma a Ø3.75 in hole centred at (0, -6.92) in (straight below the centre), merged into the centre hole, out to about r 8.8 in. It clears the tubes by about 0.2 in. This lets the 3 in muck hose through.","Grind the cut edge smooth (the hose rubs on it)."],
    flag="Sam approved this notch Dec 17.")
job("M02","M","X","Ring 2 notch size decided", eta="2026-12-22",
    steps=["Same notch as ring 1: Ø3.75 in centred at (0, -6.92) in, merged into the centre hole, out to about r 8.8 in. Checked in Rev I Fusion Dec 22 with the real motor and the 3 in hose path."])
job("M03","M","H","Notch intermediate ring plate 2 (size from M02)", hrs=1, ppl=1, dep=["M02","S10"],
    steps=["Same notch as M01: Ø3.75 in centred at (0, -6.92) in, at 6 o'clock, merged into the centre hole.","The frame will probably be welded by then. Cut it in place with the hand plasma: shield the tubes, shaft and bearings with a steel plate, grind the edge smooth."])
job("M04","M","H","Prep the ring plates", hrs=1, ppl=1, dep=["M01","R14","S05"],
    steps=[GRIND+" At the 8 tube notches on both faces."])
job("M05","M","H","Frame fit-up on F4: thrust box down, tubes, ring plates", hrs=2, ppl=3, dep=["T15","B19","M04","F04","R12","R09"],
    steps=["Thrust box face down on F4 (SH-104 up). The socket ring and pin blocks stick out 3 in below SH-117, so set the box on 4 steel blocks under the SH-117 rim (all the same height, checked flat), not on the ring.","Stand tubes 1-8 on SH-104 at their clocks, UP ends up.","Set the 2 ring plates on the F4 spacers at their stations, tubes in the notches. Ring 1 (notched) is nearest the bulkhead box; both notches at 6 o'clock.","Lower the bulkhead box (rear plate down, onto the tubes) with the hoist or 4 people. The outtake (6 o'clock) lines up with the ring notches."],
    check="Box-to-box concentric within 1/32 in at 4 clocks (plumb line or laser). Tubes plumb.")
job("M06","M","H","Shim the frame tubes (0.006 in)", hrs=2, ppl=2, dep=["M05","S06"],
    steps=["Feeler each tube's top end at all 4 sides. Record.","Shim between each short tube and the bulkhead rear plate: full 2 x 2 in pads, a 16 ga skin offcut as the bulk layer for gaps over 0.060 in.","Re-check: a 0.006 in blade must not enter anywhere."],
    check="0.006 in blade does not enter at any tube end.")
job("M07","M","W","Tack the frame tubes", hrs=1, dep=["M06","S25"],
    steps=[TACK,"Top and bottom ends, 2 tacks on opposite flats per end, opposite pairs 1-5, 3-7, 2-6, 4-8."],
    weld=[("Tubes SH-101 to SH-104 and SH-112","Tacks only","32 tacks")])
job("M08","M","H","Re-feeler the tubes after tacking", hrs=0.5, ppl=1, dep=["M07"], hold=True,
    steps=["If any gap opened past 0.006 in: break the tack, re-shim, re-tack."])
n=9
for a,b in pairs:
    job(f"M{n:02d}","M","W",f"Weld tubes {a} and {b}, both ends", hrs=1.5, dep=[f"M{n-1:02d}"],
        steps=["All round at the top end and the bottom end of each tube, alternating top and bottom.","Where a shim stack leaves an edge gap over 1/16 in, add the gap to the fillet leg.",COOL,"Check concentricity at 4 clocks after this pair."],
        weld=[(f"Tubes {a} and {b} to SH-104 and SH-112","3/16 in fillet, all round","4 ends x 8 in")])
    n+=1
job("M13","M","W","Weld the 2 intermediate ring plates to the tubes", hrs=2.5, dep=["M12"],
    steps=["Each ring plate to each tube, both faces of the plate, in opposite pairs."],
    weld=[("Ring plates SH-105 x2 to 8 tubes","3/16 in fillet, both faces","32 joints")])
job("M14","M","H","Clean and inspect the frame welds", hrs=1.5, ppl=2, dep=["M13"], hold=True,
    steps=["Wire-brush, fillet-gauge every weld, mark repairs."])
job("M15","M","H","Hold point: re-check the bearing seats after frame welding", hrs=0.5, ppl=1, dep=["M14"], hold=True,
    steps=["Slide a clean 23228 outer ring into the front seat and the rear seat again, and check BX-T1 still sits flat on its shim ring."],
    check="Same result as B19. If it is tight, file the high spot. If it rocks or won't go in, tell Sam.")


# ---------------- A: spindle assembly ----------------
job("A18","A","X","Rear seal, Loctite and seat bolts (BOM-351, 352, 353)", eta="2027-01-11",
    steps=["Lip seal 140 x 170 x 15 mm.","Loctite 641 (holds the inner rings on the rod) and Loctite 660 (fills the gap around the outer rings).","Front seat: 12 socket screws 3/8-16 x 2-1/4 in. Seal cap: 8 socket screws 1/2-13 x 1-3/4 in with hardened washers. The 6 cutter screws already bought (BOM-239) are this size and are no longer used on the cutters."],
    flag="Zoro order: Loctite 641 is here (Dec 31); check the bags for the 3/8-16 screws. Seal due Mon Jan 4. Loctite 660 due by Jan 11.")
job("A25","A","X","Front seal parts: cover ring and V-ring (BOM-365, 366, 367)", eta="2027-01-04",
    steps=["Seal cover: 0.074 in (14 ga) steel, 10.20 in OD, 6.75 in bore, 6 holes. Check it is flat and has no burr on the bore.","2 rubber V-rings, type 170 VL (one is a spare).","1 tube of RTV silicone sealant."],
    flag="V-rings and sealant are here (Dec 31). The cover ring is NOT ordered yet. Jan 4 is an assumed date.")
job("A19","A","X","Breather duckbill valve (BOM-151)", eta="2027-01-04", flag="Not bought. Jan 4 is an assumed date.")
job("A01","A","H","Clean everything for the bearing assembly", hrs=1, ppl=1, dep=["J17","M15","S07"],
    steps=["All welding on the frame and box must be finished first. Never weld with the bearings in: the current goes through the rollers.","Do NOT wash the new Koyo bearings: their preservative is compatible with grease. Wipe only the bore and the outside, where the Loctite goes.","Clean the rod, the seat rings and the box with solvent and lint-free rags. Loctite only holds on bare, dry metal.","Work on a clean bench covered with paper. No grinding nearby while bearings are open."])
job("A02","A","H","Dry-stack the bearings and work out the end-play shim", hrs=2, ppl=2, dep=["A01","B19","R29","R30","R36"], hold=True,
    steps=["End play is how far the shaft can slide back and forth. The target is 0.004 to 0.008 in.","Dry, no Loctite: shim ring + shim stock (thickness from B19) flat on the rear plate, BX-T1 on it, thrust bearing, BR ring, front 23228, then FS x3 and FR on the front plate with 4 bolts.","Measure the gap between FR and the front bearing's outer ring with feelers. Shim under FR (between FS and FR) until the end play is 0.004 to 0.008 in.","Take it apart again, keeping the shims."],
    check="Both shim thicknesses written down; end play 0.004 to 0.008 in with a dial indicator.")
job("A20","A","H","Thrust disc and thrust bearing outer ring into the box", hrs=0.7, ppl=2, dep=["A02","A18"],
    steps=["Box and frame standing with the front up. Everything goes in from the FRONT.","Shim ring and its shim stock through the bulkhead pipe, flat on the REAR PLATE around the plug, centred. Then BX-T1 on it, ground corner to the rear.","The 29328 outer ring (240 mm) on BX-T1, raceway facing the FRONT."],
    check="0.0015 in feeler does not enter under BX-T1 (at the shim ring) or under the bearing ring. BX-T1 does not touch the plug.")
job("A21","A","H","Bench: front bearing, backing ring and thrust bearing onto the rod", hrs=1.5, ppl=2, dep=["A20","A18"],
    steps=["Slide on from the REAR end of the rod. No heat and no press: these are slip fits held with Loctite 641.","Loctite 641 on the rod and in the front 23228 bore. Its front face sits one hub length from the rod's front end: nominal 4.99 in, but use the length you measured on the real hub. Set it with a cut spacer tube.","Then the BR ring tight against it, then the 29328 inner ring with rollers, rollers facing the REAR, with 641 in the bore.","Clamp the three together lightly. Leave it overnight to cure before it carries load."],
    check="Front bearing at the measured hub length, the same at 4 places; no gap between the three parts.",
    flag="Only the Loctite stops the shaft from being pulled forward out of the bearings (for example when backing out of the ground).")
job("A22","A","H","Grease the front and thrust bearings", hrs=0.5, ppl=1, dep=["A21","S07"],
    steps=["Work grease (BOM-027) into the rollers from both sides and turn them. Keep grease off the outer ring OD where the 660 goes.","Fill the space around the thrust bearing in the bulkhead pipe about one third full."])
job("A09","A","H","Lower the rod assembly into the box from the front", hrs=1.5, ppl=3, dep=["A22","S11"],
    steps=["Lift with an eye bolt in one of the rod's front M10 holes only if it is rated for the load; a soft sling round the rod is safer. The assembly is well over 150 lb.","Loctite 660 in the front bore of the bulkhead pipe. Lower slowly: the rear of the rod goes through BX-T1, BX-T2 and the rear plate, the front bearing goes into the front plate and the pipe.","The rollers of the thrust bearing seat in its outer ring by themselves."], safety="Hoist or forklift with a hook. Nobody's hands under it.")
job("A23","A","H","Front seat rings and retainer: bolt down", hrs=1, ppl=2, dep=["A09","S08"],
    steps=["Slide FS x3 over the front bearing (660 in the bores), notches at 6 o'clock around the outtake.","Add the shims from A02, then FR.","12 x 3/8-16 x 2-1/4 screws, criss-cross in 3 stages.","No washers under these heads: they are only 0.115 in from the turning paddles."],
    flag="Torque is not in the records: about 30 ft-lb is typical for 3/8-16 in 1/2 in of steel thread; confirm.")
job("A12","A","H","Check end play and turning", hrs=1, ppl=2, dep=["A23"], hold=True,
    steps=["Dial indicator on the end of the rod. Push and pull hard. Turn by hand: it must turn smoothly with no tight spots.","Too tight or too loose: FR off, change the shims, repeat. Do this before the 660 cures."],
    check="End play 0.004 to 0.008 in, smooth rotation.")
job("A26","A","H","Front seal cover on, packed with grease", hrs=0.7, ppl=1, dep=["A12","A25","R31","S07"],
    steps=["Only after the end play is accepted (A12): the shims can't be changed with the cover on.","Pack the space in front of the bearing full of grease (BOM-027), level with the front of FR.","Thin bead of RTV round the back of the cover, outside the screw circle and round each hole. Keep it out of the bearing.","6 x 1/4-20 screws cut to 3/8 in, one washer each, blue threadlocker, snug. Wipe the cover's front face clean: the V-ring lip runs on it.","Measure from the cover's front face back to the front face of the bearing's inner ring (about 0.32 in) and write it down for A15."],
    check="Cover flat and centred: an even gap to the hub position all round (0.075 in nominal). Shaft still turns freely.",
    flag="The V-ring keeps dirt out but is not a pressure seal (10 psi at most; the chamber is designed for 14.5 psi). The packed grease is the backup.")
job("A24","A","H","Rear bearing and seal (from the drive bay)", hrs=2, ppl=2, dep=["A12","A18","B30","R40"],
    steps=["Work through the open sides of the frame and the 13.5 in ring-plate holes. Turn the frame so the rear of the box can be reached.","Grease the second 23228. Slide it over the rod (641 on the inner ring) into the welded RS stack. It is free to float about 0.035 in, so NO Loctite on its outer ring.","Press the 140 x 170 x 15 seal into RC with a flat plate (Loctite on its OD), lip facing the bearing. RC2 goes on first, then RC with the seal; tape the rod's edge and holes so they can't cut the lip.","8 x 1/2-13 x 1-3/4 screws with hardened washers through RC and RC2 into the RS stack, criss-cross in 3 stages to about 120 ft-lb, dry threads. Tight screws help stiffen the rings next to the pipe notch."],
    check="Shaft still turns freely. The rod sticks out behind the seal (about 0.1 in in the model, about 0.43 in with the 17 in rod and the 4.720 in pipe). Must be done BEFORE the motor mount and skin.",
    flag="The model leaves only 0.1 in of rod behind the seal, so the coupling hub sits very close to it. Check that when the motor side is designed. Lip direction is not in the records. 120 ft-lb is a calculated recommendation.")
job("A14","A","H","Duckbill valve into the breather stub", hrs=0.2, ppl=1, dep=["B19","A19"],
    steps=["From the drive bay. The BILL points FORWARD, toward the muck chamber: air flows from the drive bay into the chamber while the vacuum runs, and the valve shuts if slurry pushes back.","Cuff end 1.5 in inside the rear end of the pipe. Expand the stainless ring to lock it. The valve's flow arrow points toward the chamber."])
job("A27","A","H","Screw in the 4 water-jet tips", hrs=0.7, ppl=1, dep=["B18","R33","R35","S07"],
    steps=["Must be on before the cutterhead: the paddles cover them.","PTFE paste on the threads, but none on the first 2 threads so it can't block the jet. Hand tight, then 1 to 2 turns with a wrench until it points the right way. Don't back off to line it up: that leaks.","45 and 315 deg (upper left and upper right): the fan tips. Turn the slot so the flat fan runs ALONG the circle, not in and out. In and out, it hits the front ring.","90 and 270 deg (3 and 9 o'clock): the drilled plugs. The side hole points DOWN and slightly inward: 48 deg below a line to the machine centre.","Rear ends: 45 deg elbows and hose barbs go on at D07.","Blow air or water through each one and check where it goes. Keep water off the bearing if it is already in."],
    check="At least 3/8 in from the fan tips to the paddles' path (0.41 in in the model; the tips' front ends 0.97 in in front of the bulkhead face). Look down each jet: clear.")
job("A15","A","H","Cutterhead onto the rod", hrs=1.5, ppl=3, dep=["A27","A23","A12","A26","J17","C16","C22","S08"],
    steps=["FR and its bolts must already be on: the arms cover them. So must the seal cover (A26).","Stretch the V-ring (170 VL) onto the hub, lip facing the REAR. Set its front edge from the hub's rear end at the depth measured in A26 + 0.315 in (about 0.64 in), the same all round. Wipe a film of grease on the lip.","Hub over the rod until the bar seats on the rod's front end. The design has Loctite 641 in the hub bore too.","12 x M10 x 60 screws, class 12.9, blue threadlocker, star pattern in 3 stages."],
    check="The bar is tight on the rod end (0.0015 in feeler). The hub's rear end touches the front bearing's inner ring, not the outer ring or FR. Measure the gap from the paddles to the FR bolt heads before tightening (0.115 in nominal; stop and tell Sam if it is under 1/16 in). Turn the head once by hand: the V-ring lip touches the cover all round, and at least 1/16 in clear of the front ring and the outtake.",
    flag="With Loctite in the hub the head is hard to take off again: confirm with Sam first. No torque value in the records; a typical M10 12.9 value is about 60 ft-lb (80 N·m); confirm.")
job("A16","A","H","Bolt on the wedge spacer and centre wedge", hrs=0.3, ppl=1, dep=["A15","G06","C18"],
    steps=["CH-117 spacer first, then the wedge. 4 x 1/2-13 x 2 flat head screws with blue threadlocker. It covers the head bolts, so it always comes off FIRST."])
job("A17","A","H","Bolt on the 8 cutters", hrs=0.5, ppl=1, dep=["A15","C17","C18"],
    steps=["8 x 1/2-13 x 2 socket screws with F436 washers into the trapped nuts. Anti-seize: they come off for cutter changes.","Two cutters per block, one for each rotation direction."],
    check="This is gate W2. The wedge can follow later if its blade is late.")

# ---------------- D: drive bay ----------------
job("D01","D","X","8020 chain coupling delivered (Sam buys, MROSupply)", eta="2026-12-31",
    steps=["Motor: Chief BMK6-1000, straight onto the rod with no gearbox (Sam, Dec 21).","Coupling: 2 x Martin 8020 hubs with 1-1/2 in bore + 8020CHN double chain, $680.64 from MROSupply (BOM-053). Ordered Dec 29."],
    flag="Arrived (Sam, Dec 31). Check: 2 hubs and 1 chain.")
job("D02","D","X","Motor mount steel and bolts on hand (BOM-361)", dep=["D01"], eta="2026-12-23",
    steps=["Design done Dec 22 (Rev I Fusion, DR-000).","1/2 in A36 offcut for a 13.25 in plate; 11 in of 3 x 2 x 1/4 angle (3 in of it is the water manifold bracket).","8 x 1/2-13 x 2-3/4 SHCS Gr 8 (hub to rod), 4 x 1/2-13 x 2-1/4 hex bolts Gr 8 + nuts (motor to plate), 4 x 1/2-13 x 1-1/2 hex bolts Gr 8 + nuts (plate to brackets), 16 washers, 13/16 counterbore, Loctite 660 (BOM-352)."],
    flag="Assumed date: BOM-361 not bought yet; mostly offcuts and local hardware.")
job("D03","D","H","Make the mount plate, 4 brackets and drill the spindle hub", hrs=4, ppl=1, dep=["D02","S05"],
    steps=["Plate: plasma a 13.25 in disc from 1/2 in A36. Pilot hole Ø5.03 in at the centre (motor pilot is Ø5.00). 4 motor holes Ø0.56 on a 6.37 in circle at 45, 135, 225, 315 deg. Hose U-notch: Ø3.75 in circle centred 6.27 in straight below the centre (6 o'clock).","5 small notches in the same plate for the 1/2 in water hoses: each is a slot 1.4 in wide, open at the rim, with a round bottom. Slot-bottom centres, measured like the bracket holes: 40 deg at r 5.04 in, 97 deg at 6.03, 152 deg at 5.42, 320 deg at 5.27, 357.6 deg at 6.13. Round the edges well: rubber hose rubs on them.","Water manifold bracket: 3 in of the 3 x 2 x 1/4 angle. In the 3 in leg, 2 x Ø9/32 holes 2.23 in apart, 2.33 in from the outside corner. Check the spacing on the real manifold (BOM-406) first.","Plate bracket holes Ø11/16 (oversize for alignment) at r 5.6 in at 22.5, 112.5 and 202.5 deg; the 292.5 deg hole is moved 0.5 in sideways toward 300 deg, away from the hose. Grind all cut edges smooth.","Brackets: 4 pieces of 3 x 2 x 1/4 angle, 2 in long. One Ø9/16 hole in the 3 in leg, 5.6 in from the machine centre when fitted (drill to match the plate).","Spindle hub (one of the two 8020 1-1/2 hubs): on the drill press, 8 x Ø17/32 through on a 4.0 in circle at 22.5 deg + every 45 deg, matching the rod's tapped holes. Counterbore each Ø13/16 x 0.55 in deep from the sprocket face."],
    check="Hub holes line up with the rod's 8 tapped holes (test with a transfer punch or paper template).")
job("D04","D","W","Weld the motor-mount brackets to the frame tubes", hrs=1.5, dep=["D03","M15"],
    steps=["If the bearings are already in: put the ground clamp on the same tube you are welding, never on the box or the shaft, or the current goes through the bearings.","Bolt the mount plate to the brackets loosely, line the plate up to the rod with a dial indicator, then tack and weld the brackets.","Water manifold bracket: onto the REAR face of the second ring plate at 45 deg (upper right, seen from the rear). The 2 in leg lies flat on the ring plate and points outward, the 3 in leg points to the rear. The face the manifold bolts to is 5.50 in from the machine centre, facing it."],
    weld=[("Manifold bracket (2 in leg) to the second ring plate","3/16 fillet, outer edge and the two ends where they lie on the plate","1 bracket"),("4 angle brackets (2 in leg) to frame tube inner faces","3/16 fillet, both 2 in edges of the leg (hand calc ~16x at 1,860 N·m)","4 brackets, 8 x 2 in")])
job("D08","D","X","Cutterhead motor on site (Chief BMK6-1000, BOM-052)", eta="2027-01-29",
    steps=["Not here yet (Sam, Dec 30). About 75 lb."], flag="Sam expects much of the hydraulics in late January. Jan 29 is an assumed date. For a spin test by Jan 28 it has to be here by Jan 26.")
job("D10","D","X","Hydraulic power unit and valves on site (BOM-051, 054)", eta="2027-01-29",
    steps=["25 hp power unit, donated by the hydraulics sponsor, plus the directional and unloading valves (24 V coils)."],
    flag="Sam expects much of the hydraulics in late January. Jan 29 is an assumed date. For a spin test by Jan 28 it has to be here by Jan 26.")
job("D05","D","H","Coupling, mount plate and motor in", hrs=3, ppl=3, dep=["D04","A24","D08"],
    steps=["8020 hub on the rear end of the rod: 8 x 1/2-13 screws through oversize holes. Dial-indicate the hub until it runs true, then tighten.","Motor hub on the motor shaft: key + Loctite 660 in the bore (the 1.65 in key alone is near its limit at full torque). Set the hub so the 0.266 in gap to the spindle hub is even.","Motor in from the rear through the 13.5 in holes, ports up (12 o'clock), pilot into the plate, 4 bolts. Coupling chain on, chain grease."])
job("D06","D","X","Hydraulic hoses and fittings (BOM-055)",
    steps=["Motor hoses, motor case-drain hose and thrust cylinder hoses. Sizes and lengths come from Eitan. Proof-test each hose at 1.5 times its working pressure and tag it."],
    flag="No supplier and no order, so no date. If the sponsor sends them with the rest, expect late January. For a spin test by Jan 28 they have to be here by Jan 26.")
job("D07","D","H","Run the motor hoses, the water manifold and hoses, and the pressure line", hrs=4, ppl=2, dep=["D05","D06","D09","M03"],
    steps=["PTFE paste on NPT threads (not on JIC/ORB seal faces).","3 in muck hose through the ring notches to the outtake stub. No line on the breather: its rear end stays open to the drive bay. Pressure-port line onto its stub.","Elbows: one 45 deg elbow on the rear end of each of the 4 nozzle stubs, a barb in each. Turn them the way the 3D shows (seen from the rear: the 9 o'clock one points right and up, 10:30 right, 1:30 down, 3 o'clock down and left). The fifth is already on the intake-jet lateral.","Manifold on the bench: 5 small barbs, 1 in barb in the big inlet. Then bolt it under its bracket at 45 deg, inlet to the rear, 2 x 1/4-20 x 2-1/4 screws with lock nuts.","5 hoses, 1/2 in: 10:30 nozzle 15-1/2 in, 1:30 nozzle 13 in, 3 o'clock nozzle 24-1/2 in, 9 o'clock nozzle 24 in, intake jet 20-1/2 in. Cut 1 in long and trim to fit. Lay each one in its motor-plate notch, clamp both ends. No bend tighter than 3 in radius. Tie them away from the chain.","1 in water + ACP hose onto the manifold inlet, 2 clamps, out through the rear beside the motor.","Leak-check every fitting at pressure before the skin goes on."])

# ---------------- Z: close the shell ----------------
job("Z04","Z","X","Skin panels rolled to R 10 in (no roller found yet)",
    steps=["2 blanks, 16 gauge, 35.5 in long, on site since Dec 18.","Accept the short flat at the seam (Sam, Dec 16). Check each panel against the F7 template on return."],
    flag="No shop found, so no date. Every dry test waits on the skin.")
job("Z05","Z","H","Prep the sled runners SH-120", hrs=2, ppl=1, dep=["R13","S09"],
    steps=["Countersink the 7 holes in each runner by hand, 82 deg, so a 1/4-20 FHCS sits flush or just below.","Grind the 45 deg x 0.375 in lead chamfer at the FRONT end of the outer face to a scribed line."])
job("Z07","Z","H","Final drive-bay check before closing", hrs=0.5, ppl=1, dep=["A24","A14","D07"], hold=True,
    steps=["Rear seal cap bolts tight, duckbill in, motor and coupling done, every hose and line leak-free at pressure. Once the skin is on, the drive bay is only reachable through the 13.5 in hole."])
job("Z08","Z","H","Fit the skin, match-drill and tap", hrs=5, ppl=3, dep=["Z07","Z04","Z10","A15","F07"],
    steps=["Set the front ring in place at Z 0 to 2. Sealant bead around the ring OD: the skin panels run the full 35.5 in from Z 0 and lap over the ring.","1/4 in washers as spacers (drawn as SH-121 skin spacers) on the tube and strut faces, then the two rolled panels, plain 1 in lap at the seam with EPDM gasket tape on the lap, outer panel over the under panel.","Strap the panels down. Drill Ø0.201 (#7) through the skin into the tubes and struts at every screw station (46 places, 10 of them into the front ring at Z 1.75). Mark the stations from the real frame, not from older drawings: behind the front ring they sit further back than drawn, 0.035 in at the bulkhead box and 0.070 in behind it.","Take the skin off, open the skin holes to Ø0.266, tap 1/4-20 by hand into the tube and strut walls and the front ring with tapping oil, deburr.","Refit and screw down with 1/4-20 x 1/2 BHCS over the washers."],
    check="Panels match F7; every screw tight; lap gasket continuous.")
job("Z09","Z","H","Fit the sled runners over the skin", hrs=2, ppl=2, dep=["Z08","Z05"],
    steps=["Runners on the 2 invert tube lines (4 and 5: 157.5 and 202.5 deg), front chamfer forward.","Before drilling, check that every runner hole lands on solid tube or strut: behind the front ring the frame sits 0.035 to 0.070 in further back than the older drawings.","Clamp, drill Ø0.201 through each runner hole into the tubes, struts and front ring (at Z 1.75, into the rear laser layer). Tap 1/4-20.","1/4-20 x 1 FHCS with blue threadlocker."])


# ---------------- L: launch frame ----------------
job("X01","L","X","4 thrust cylinders on site (BOM-056)", eta="2027-01-08",
    flag="The BOM says received, but nobody has confirmed it at the lab. Tick this if they are there. Jan 8 is an assumed date.")
LF = "Hours are an estimate from the LF-200 model; there are no shop drawings yet."
job("L01","L","X","Launch frame beams, bars and bracket plates bought (BOM-417 to 426)",
    steps=["Beams: 4 W8x31, 93-1/2 in (BOM-417); 2 W6x15, 88 in (BOM-418). Kickers: 2 square tubes 3x3x1/4, 40 in (BOM-419).",
           "Rails: 2 round bars 1-1/2 in, 52 in (BOM-420). Cylinder cap pins: 1-1/2 in 4140 round, 36 in (BOM-421).",
           "Flat bar: straps 1/2 x 4, 4 at 31-5/8 in and 2 at 35-1/2 in (BOM-422); foot plate 1/2 x 8, 94-1/2 in (BOM-423); bearing skirt 1/2 x 3-1/2, 94-1/2 in (BOM-424); ears 3/4 x 4, 36 in (BOM-426).",
           "Bracket plates: 2 pieces of 1 in plate cut to 11 x 15-1/4 in (BOM-425).",
           "Pieces over 90 in need truck freight or a pickup from a local yard (BOM-432)."],
    flag="Not bought: the BOM lines wait for approval. No date.")
job("L10","L","X","1/2 in A36 plate, 48 x 96 in, for the plasma-cut launch frame parts (BOM-427)",
    steps=["One sheet, 653 lb, sheared into two 48 x 48 in pieces. The parts weigh 394 lb, so it also covers the test coupons."],
    flag="Not bought: the BOM line waits for approval. No date.")
job("L11","L","X","Launch frame bolts, jacks and pin keepers (BOM-428, 430, 431)",
    steps=["52 sets of 5/8-11 x 1-3/4 in Grade 8 bolts, heavy hex nuts and hardened washers (BOM-428).","2 leveling jack bolts 1-8 x 8 in with heavy hex nuts (BOM-430). 8 washers and 8 cotter pins for the cap pins (BOM-431).",
           "The 16 bracket bolts are already on hand (BOM-346, BOM-429): check that 16 of the 22 are at least 2-1/2 in long."],
    flag="Not bought: the BOM lines wait for approval. No date.")
job("L02","L","X","Launch frame weld sizes and shop drawings",
    steps=["Weld sizes set Dec 22 (Sam accepted the recommendations) and listed on L04 to L07. Checked at the 594 kN relief load (148.5 kN per cylinder): kicker ends 3/16 in all round FoS 4.3 top / 4.7 bottom, cylinder ears 5/16 in 65 MPa even if an ear is not seated (allowable 145 MPa, E70), end caps 9 MPa, skirt 60 N/mm.",
           "Sizes are at least the AWS D1.1 minimum fillet for the thinner part joined (3/16 in up to 1/2 in plate, 1/4 in up to 3/4 in).",
           "Nut welds only hold the nut in place: the bolt pulls the nut against the flange, so the weld carries no bolt load."],
    flag="Sizes are set. The L07 welds for the plasma-cut base (LF-200 v9, Dec 22) are new and wait for Sam's review. The plasma cutting files for every 1/2 in plate part are done (Dec 29). Shop drawings for the sawn and drilled parts are still not done. No date.")
job("L12","L","H","Plasma-cut the 1/2 in launch frame plates", hrs=6, ppl=2, dep=["L10","S10","S05","S09"],
    steps=["Cut the test coupon and the 2.0 in test tab first (TEST-COUPON DXFs). Try the tab in each closed slot, a 1/2 in plate edge in each open slot and a 1.5 in round bar in each seat. Columns left to right are 0.015 / 0.030 / 0.045 / 0.060 in per side. Take the tightest column that fits by hand, rerun tools/lf200_plasma_dxf.py --clr <value> if it is not 0.030, then cut the launch frame plates. Set the kerf compensation in the CAM: the DXF lines are the finished edge.",
           "Cut the parts. Files are in out/dxf/lf200_plasma: 5 cross plates LF-203-CP1 to CP5 (1 each), 2 slot side plates LF-205-SP, 4 slot strips LF-205-ST, 4 end gussets LF-205-GU, 8 beam end caps LF-201-EC, 4 foot ribs LF-203F-RB, 2 kicker top clips LF-208-TC, 2 kicker bottom clips LF-208-BC, 2 jack pads LF-209-PD.",
           "Grind the dross off, most of all inside the slots and seats. Mark each part with its number.",LF],
    check="33 parts. The tab goes into every slot by hand. The bolts drop through the end cap and clip holes.",
    flag="The kicker bottom clip holes are 0.75 in from the plate edge; the usual minimum for a 5/8 in bolt is 7/8 in.")
job("L03","L","H","Saw, drill and prep the launch frame beams and bars", hrs=10, ppl=2, dep=["L01","L02","S05","S09"],
    steps=["Saw: 2 kickers from the 3x3 tube, 36.7 in long with both ends mitred; 4 cap pins 8.75 in; 4 upper ears 4.32 in and 4 lower ears 4.0 in (lower ears trimmed to 3.5 in wide). The beams, foot plate and skirt arrive at length.",
           "Mag-drill the beams: 11/16 in for the 5/8 in strap and kicker bolts, 13/16 in for the 16 bracket bolts in beams 2 and 3. Match-drill the straps (8 holes in each front strap, 4 in each end strap) and the bracket plates (8 holes, 13/16 in) to their beams.",
           "Drill the ear pin holes 1.53 in on the drill press. Drill the cap pin ends for the 1/4 in cotter pins. Grind the weld zones.",LF], flag="Estimate, no drawings yet. The model shows the strap holes at 13/16 in, which is loose on a 5/8 in bolt: settle the size before drilling.")
job("L04","L","W","Weld the end caps and strap nuts on the 4 wall beams", hrs=4, dep=["L03","L11","L12","S25"],
    steps=["End caps on LF-201-1 to -4 (plasma-cut, 8 x 8 in, hole 2 in below the top edge). 5/8 in nuts welded inside the front flanges, bolted up while welding so they stay square.",LF],
    weld=[("1/2 in end caps to the 4 W8x31 beams (both flanges outside, web both sides)","3/16 in fillet, all round","8 caps"),
          ("5/8 in strap nuts inside the front flanges (bolt threaded in while welding)","1/8 in fillet on 2 opposite flats, none on the threads","32 nuts (8 per beam)"),
          ("5/8 in end-strap nuts behind the end caps","1/8 in fillet on 2 opposite flats","8 nuts (2 per beam)"),
          ("3/4 in bracket nuts inside the front flanges of beams 2 and 3","1/8 in fillet on 2 opposite flats","16 nuts (8 per beam)"),
          ("5/8 in kicker top-clip nuts inside the front flange","1/8 in fillet on 2 opposite flats","4 nuts (2 per kicker)")], flag="Estimate, no drawings yet.")
job("L05","L","W","Weld the wall foot (LF-203F)", hrs=2.5, dep=["L04"],
    steps=["Foot plate (1/2 x 8 bar), bearing skirt (1/2 x 3-1/2 bar) and 4 plasma-cut ribs. 168 lb finished.",LF], weld=[("1/2 in bearing skirt to 1/2 in foot plate","3/16 in fillet, both sides, full length (94.5 in)","2 welds"),
          ("4 ribs (1/2 in) to foot plate and skirt","3/16 in fillet, both sides, full length","16 welds")], flag="Estimate, no drawings yet.")
job("L06","L","W","Weld the 2 cylinder brackets (LF-207)", hrs=3, dep=["L05"],
    steps=["1 in plates with 3/4 in ears, 58 lb each. The plates are bought cut to 11 x 15-1/4 in, the ears are sawn from 3/4 x 4 bar. Fit the cylinder pins while tacking.",LF], weld=[("3/4 in ears to the 1 in bracket plates (ears fitted tight to the plate so they bear)","5/16 in fillet, all round (both 4 in sides and both ends)","8 ears")], flag="Estimate, no drawings yet.")
job("L07","L","W","Weld the base (LF-203 W6 beams + plasma-cut cross plates, LF-205 ring slots, rails) and the kickers", hrs=7, dep=["L06"],
    steps=["Stand the 5 plasma-cut cross plates between the W6x15 beams. Their top edges and rail seats are cut at 5 deg, so the rails sit at the launch angle when the W6 beams are level. Drop the two 1.5 in rails into the seats: no measuring for slope or spacing. Plasma is less exact than a laser, so check the rail top with the angle gauge at each cross plate and grind or shim any seat that is off before welding.",
           "Ring slots LF-205: each 1/2 in side plate drops into the slotted ears on cross plates 1 to 3 and stands on the W6 flange. The upper and lower 1/2 x 1.92 in strips push their 3 tabs through the side plate slots, which sets the 5.31 in slot height (within the slot play). Then the 4 end gussets. The ring lugs clear the strips by 0.66 in above and below and the side plate by 0.70 in.",
           "Kickers LF-208: the HSS ends are cut at an angle (about 40 deg) so each sits flat on its clip, top clip 1/2x5x6.4 in, bottom clip 1/2x5x12 in. A square-cut end only touches on an edge and fails (FoS 0.93).",LF],
    weld=[("Cross plates to the 2 W6x15 beams","3/16 in fillet, all round","5 cross plates"),
          ("1.5 in round rails to each cross plate seat","3/16 in fillet, both sides, 2 in long","10 joints"),
          ("Ring-slot side plates to the W6x15 top flange and the cross-plate ears","3/16 in fillet, both sides, full length","2 side plates"),
          ("Slot strips to the side plates (tabs through the slots)","3/16 in fillet, both sides, full length (34 in)","4 strips"),
          ("End gussets 1/2 in to the side plates and the W6x15 flange","1/4 in fillet, both sides","4 gussets"),
          ("Leveling-jack nut blocks to the base front","3/16 in fillet, all round","2 blocks"),
          ("Kicker HSS 3x3x1/4 ends to their clips (ends mitred to sit flat, gap 1/16 in max)","3/16 in fillet, all round","4 ends (2 kickers)")], flag="Estimate, no drawings yet.")
job("L08","L","H","Inspect and paint the launch frame pieces", hrs=4, ppl=2, dep=["L07"], hold=True, steps=["Fillet-gauge every weld. Mark each piece. Paint, but not the bolted faces."])
job("L09","L","H","Trial assembly in the lab: wall, base, brackets, cylinders", hrs=6, ppl=4, dep=["L08","X01","S13"],
    steps=["Heaviest pieces: base about 500 lb, beams 256 lb each. Use the gantry crane or forklift.","Bolt the 4 beams together with the straps, then the foot, brackets and kickers. Pin the 4 cylinders to the brackets.",
           "Set the 5 deg: level the two W6 beams side to side and end to end with the leveling jacks (a level on the top flanges). Then put a digital angle gauge on top of a rail: it must read 5.0 deg. The rail angle is cut into the cross plates, so only the W6 level is adjusted, never the rails.",
           "Cut a recess about 4 in deep in the soil face for the cutterhead before setting the machine down. With the cylinders fully retracted (the most room there is) the ring face is about 42.9 in from the portal face and the machine is about 45.9 in long, so the cutterhead needs about 3 in, plus 1 in of working room. Do not extend the cylinders first: that moves the ring toward the face and makes the gap smaller.",
           "Set the machine on the rails and check it slides."],
    check="All bolts go in by hand; the 4 cylinder rod ends line up in one plane; rail top reads 5.0 deg with the W6 beams level.")

# ---------------- N: thrust ring ----------------
job("N01","N","X","Thrust plate PJ-111 cut by an outside shop (BOM-241)",
    steps=["One solid 2.5 in A36 plate with an open 5 in slot at the top so the hoses lift out, 2 pin-bolt holes and 2 lift holes. About 213 lb.","The DXF (RevD) is ready. Needs a burn or waterjet shop: Xometry and SendCutSend stop at 1 in and 1/2 in."],
    flag="Not quoted, not ordered. No date.")
job("N02","N","X","Saddle blocks PJ-113 (x4) and ears PJ-114 (x8)",
    steps=["Blocks: 4.10 x 3.94 in and 3.29 in tall, with a half-round seat for the cylinder cross tube. One piece of 2 in plate is too thin. Cut 2 slices of 2 in A36 per block with the seat in the outline, and stand them side by side along the pin (8 slices). Ears: 20 mm plate, or 2 layers of 3/8 in welded together (16 pieces; DXF ready in the batch 2 pending-card folder)."],
    flag="No supplier and no order. No date.")
job("N03","N","H","Prep the 12 spigot segments PJ-112", hrs=1, ppl=1, dep=["C01","S05"],
    steps=["12 pieces of 1/4 in: 8 top segments (flip 4 of them for the left side) and 4 bottom segments. 4 layers = 1 in.","They arrive deburred: file off any burr left. Degrease, then grind the inside edges bright.","Grind 1/8 in x 45 deg on the inside edge wherever two layers touch. Leave the outside square: it slides into the pipe."])
job("N08","N","W","Join the saddle ear layers and block slices", hrs=2.5, dep=["N02","S05","S25"],
    steps=["Ears: grind a 1/8 in x 45 deg bevel on the long edges where the two 3/8 in layers touch. Clamp each pair with the pin holes in line (use a pin). 6 welds, 1 in long: 3 down each long edge. Grind flush.",
           "Blocks: grind a 1/4 in x 45 deg bevel where the two 2 in slices meet, on the 2 outside faces that have no ears. Clamp with the half-round seats in line (use a piece of 2.5 in round). Fill both seams, grind flush.",
           "Grind the bottom of each block flat: it must sit tight on the thrust plate."],
    weld=[("Ear layers PJ-114, long edges","V groove 1/8 in deep, 6 x 1 in, flush","8 ears"),("Saddle block slices PJ-113, outside seams","V groove 1/4 in deep, 3.3 in, flush","8 seams")],
    check="A pin slides through every ear. A 0.010 in feeler does not go under a block on a flat plate.",
    flag="Skip the parts that arrive in one piece: it depends on the shop picked in N02.")
job("N04","N","H","Lay out the plate, fit the spigot and saddles", hrs=2.5, ppl=2, dep=["N01","N02","N03","N08"],
    steps=["Spigot layers on the FRONT face, centred on the bore, gap at the top slot, notches at 3 and 9 o'clock for the pipe's pin blocks.","Saddles on the REAR face at R 10 in, 62 deg either side of 12 and of 6 o'clock. The pins must be HORIZONTAL (left to right) on all 4, to match the cylinder rods.","Grind both faces flat where they meet: a 0.010 in feeler should not go under a saddle block. The plate then takes the jack push, not the weld.","The inner ear hangs about 0.5 in over the edge of the bore at one corner, and the outer ear about 0.25 in over the plate's outside edge. That is how it is drawn.","Slot the ear pin holes 3 mm toward the plate, so the pin only carries load on retract. Use a pin and a piece of 2.5 in round as the fixture."],
    check="A real cylinder rod end drops into each saddle and the pin goes through.")
job("N05","N","W","Weld the spigot to the thrust plate", hrs=2, dep=["N04","S25"],
    steps=["Preheat the 2.5 in plate to 150 F around the weld: thick cold plate cracks small welds.","Clamp the 4 layers in line. Weld the 3 layer seams on the inside edge: 1 in long, one every 3 in, staggered from seam to seam. Grind flush.","Then weld the first layer to the plate, all along the inside edge.","No weld on the outside: it slides into the pipe."],
    weld=[("Spigot layer seams, inside edge (3 seams)","V groove 1/8 in deep, 1 in long every 3 in, flush","about 16 per seam"),("PJ-112 spigot to PJ-111, inside edge","3/16 in fillet, continuous","3 segments, 47 in total")])
job("N06","N","W","Weld the 4 saddles and 8 ears", hrs=5, dep=["N05"],
    steps=["Same 150 F preheat. Pins in place while tacking so the ears stay in line.",
           "Blocks to plate first: 3/8 in fillet, 2 to 3 passes, along the two 4.1 in sides that have no ears.",
           "Ears to block: 5/16 in fillet down both edges of each ear, full block height.",
           "Ears to plate: 5/16 in fillet along the outer face and round the ends, only where there is plate under it. Stop 5/16 in before an edge of the plate. Do not weld over the edge.",
           "Alternate saddles so the plate stays flat. Let it cool slowly."],
    weld=[("4 saddle blocks PJ-113 to PJ-111","3/8 in fillet, the 2 sides without ears","8 x 4.1 in"),("8 ears PJ-114 to the block","5/16 in fillet, both edges","16 x 3.3 in"),("8 ears PJ-114 to the plate","5/16 in fillet, outer face and ends, stop 5/16 in before a plate edge","8 ears, 1.7 in or more each")],
    check="Fillet gauge on every weld. Pins still slide in and out by hand.")
job("N07","N","H","Inspect the thrust ring and hang it on the cylinders", hrs=2, ppl=3, dep=["N06","X01","L09"], hold=True,
    steps=["Inspect every weld. Lift the ring (about 305 lb) with a 2-leg sling and 1/2 in shackles in the 2 lift holes; it hangs upright.","Rod ends into the saddles, 4 pins in. The ring stays on the cylinders from here on.","Try the 3 in hose through the slot."], safety="305 lb: hoist or forklift, nobody under it.")

# ---------------- X: tests ----------------
job("X02","X","H","Pre-test check: every bolt marked and torqued", hrs=1, ppl=1, dep=["A16","A17","Z09"], hold=True,
    steps=["Walk every bolted joint. Paint-mark each bolt head across the joint after torque check (shows if it turns later)."])
job("X09","X","H","Set up the hydraulic power unit and power it on", hrs=4, ppl=2, dep=["D10","D06","S03"],
    steps=["Set the power unit and valves in place, fill with oil, connect the 480 V plug and the 24 V valve coils.","Check the pump turns the right way with a quick bump, then run it with no load. Look for leaks and set the reliefs low before anything is connected to the machine."],
    flag="Hours are an estimate. Eitan's procedure takes over if it differs.")
job("X03","X","H","Dry test 1: spin", hrs=3, ppl=3, dep=["X02","D07","X09"],
    steps=["Spin the cutterhead both directions at low flow. Listen for rubbing; watch the bearing area temperature (IR) every 10 min; check the rear seal for weeping."])
job("X04","X","H","Dry test 2: thrust dead-head at the 1,700 psi relief", hrs=3, ppl=3, dep=["X03","N07"],
    steps=["Uses the launch frame, the thrust ring and the 4 cylinders. Connect the cylinder hoses to the power unit and check for leaks at low pressure first. Give the cutterhead end something solid to push on.","Step 25 / 50 / 75 / 100 % up to the 1,700 psi relief (593.9 kN), hold 1 minute each. This is the frame proof load: it seats the shimmed tube ends and the thrust plug.","Verify the 50 bar retract relief; do NOT load-test retraction."],
    flag="The stop for the front end is not designed. The old lab stop is only rated 60 bar, about half the load.")
job("X05","X","H","Dry test 3: torque reaction", hrs=2, ppl=3, dep=["X04"])
job("X06","X","H","Dry test 4: conditioning flow", hrs=2, ppl=2, dep=["X03"],
    steps=["Run water through the 4 tips and the intake jet. Read the flowmeter and the pressure, and check for leaks. Close the globe valve until the meter reads 10 gpm: about 2 gpm per jet at about 10 psi at the manifold. The target is 6 gpm or more.","Look at the jets: 2 flat fans going forward through the front ring, 2 round jets sweeping down to the outtake. Add the detergent additive with ACP-214 per Scott Wells."],
    flag="Wide open it would be about 12 gpm (calculated, assumed pump curve), and the flowmeter only reads up to 10.")
job("X07","X","H","Dry test 5: E-stop", hrs=1, ppl=2, dep=["X03"])
job("X08","X","H","After the tests: inspect welds and re-check end play", hrs=2, ppl=2, dep=["X04","X05","X06","X07"], hold=True,
    steps=["Look over all 16 tube-end welds, all strut welds, the thrust ring and the pin-block welds for cracks (dye penetrant if available).","Re-check the shaft end play (0.004 to 0.008 in). If it grew, the rear plate or a seat moved: tell Sam.","Gate W3: log the tests, write the punch list."])

# ---------------- P: pipes ----------------
job("P01","P","H","Deburr and mark 56 pipe pin blocks (full 2.5 in, no grinding down)", hrs=3, ppl=1, dep=["R04","S05"],
    steps=["The blocks come as 2.5 in cubes, already sawn. Use them full size: the extra 1/4 in goes toward the middle of the pipe (Sam, Dec 21).","Deburr. Mark one face PIPE SIDE. Grind the weld edges bright."],
    check="Every block measured and marked PIPE SIDE.", flag="3 h is an estimate (about 3 min a block).")
job("P02","P","H","Drill the 28 front (clearance) blocks Ø1.3125", hrs=5, ppl=1, dep=["P01","S09"],
    steps=["Mag drill or drill press, annular cutter. The mag drill cuts 2 in deep at most and the block is 2.5 in, so on the mag drill cut from one end, flip, and finish from the other. Hole centre 1.23 in from the PIPE SIDE face (1.27 in from the inner face), midway across the width."])
job("P07","P","X","1-1/4-7 tap, 1-1/8 drill and big tap wrench (BOM-363)", eta="2027-01-06", flag="Tap and wrench due by Sat Jan 2. The 1-1/8 drill is not at the lab and not ordered (BOM-433): Jan 6 is an assumed date.")
job("P03","P","H","Drill and tap the 28 rear blocks 1-1/4-7", hrs=6, ppl=1, dep=["P01","S09","P07"],
    steps=["Same hole position as the front blocks: 1.23 in from the PIPE SIDE face, midway across the width.","Drill press: pilot about 1/2 in, then 1-1/8 in right through. Keep the block clamped and square.","Tap 1-1/4-7 right through. Start the tap straight in the drill press chuck, turned by hand, then finish with the long tap wrench. Cutting oil, back off every half turn.","Do ONE block first and run a bolt through it before drilling the other 27. If tapping is too hard by hand, stop and tell Sam: the hole can still be opened to 1-5/16 in for a welded nut."],
    check="A 1-1/4-7 bolt runs in by hand at least 2 in.")
job("P04","P","H","Build jig F8 (pin-block jig)", hrs=3, ppl=1, dep=["S10"],
    steps=["Plate with 2 pins at R 8.3125 in, 180 deg apart, locating on the pipe end."])
job("P06","P","X","1/4 in MDF for the pipe packers (BOM-242)", eta="2027-01-04", flag="Bought Dec 29 (Fine Lumber & Plywood). Jan 4 is an assumed date.")
job("P05","P","H","Glue a 1/4 in MDF packer on each pipe joint", hrs=2, ppl=1, dep=["T11","P06"])
for i in range(1,15):
    job(f"P1{i:02d}","P","W",f"Pipe {i}: weld the 4 pin blocks", hrs=1.5, dep=["P02","P03","P04","T11"] if i==1 else [f"P1{i-1:02d}"],
        steps=["Jig F8 locates the blocks. 2 clearance blocks at the front end, 2 threaded blocks at the rear, at 3 and 9 o'clock. PIPE SIDE face against the bore; the extra 1/4 in points to the middle. Add the end-face gap to the leg where over 1/16 in."]+(["Spare pipe: the 5 m drive needs 11."] if i>11 else []),
        weld=[(f"Pipe {i}: 4 pin blocks to pipe bore","3/8 in fillet, all round (2 passes)","4 blocks")])

# ---------------- checks and output ----------------
ids = [j["id"] for j in J]
assert len(ids) == len(set(ids)), "duplicate job id"
unknown = {(j["id"], d) for j in J for d in j["dep"] if d not in set(ids)}
assert not unknown, f"unknown dependencies: {unknown}"

json.dump(dict(phases=[dict(k=a,n=b,d=c) for a,b,c in PHASES], jobs=J), sys.stdout, indent=0)
