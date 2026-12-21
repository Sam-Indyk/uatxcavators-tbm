# Job list for the Shamir V2 weld-by-weld tracker. Run: python3 jobs.py > jobs.json
import json, sys

PHASES = [
 ("S", "0. Lab setup and safety", "Everything that has to be true before the first arc."),
 ("F", "1. Fixtures", "Build these while waiting for parts. They hold each weldment square so the job shop only cleans up."),
 ("R", "2. Receiving and metal prep", "Count, mark, measure, deburr, degrease and grind every part before it goes near the weld table."),
 ("U", "3. Sub-welds (stubs)", "Small welds that must be done before the stubs go through the bulkhead box."),
 ("B", "4. Bulkhead box", "The box that holds the bearings. Critical path: it has to go to the job shop for boring."),
 ("G", "5. Centre wedge CH-110", "AR400 blade on a laminated base."),
 ("T", "6. Thrust box", "Rear box of the shell with the socket ring the first jacking pipe seats in."),
 ("K", "7. Seal carrier and rear cover weldments", "Both are water barriers and go to the job shop for finish turning."),
 ("C", "8. Cutterhead (Daniel's arms, batch 2)", "Laminated bar, paddles, gussets, hub stack, mount blocks, pilot ring, then drilling and tapping."),
 ("J", "9. Job shop round trip and inspection", "Box bore, spindle, spacer, end plate, carrier and cover come back and get checked."),
 ("M", "10. Shell frame", "Thrust box and bulkhead box joined by 8 tubes and 2 ring plates on fixture F4."),
 ("A", "11. Spindle cartridge and cutterhead assembly", "Bearings, greasing, seals, cutterhead, wedge and cutters."),
 ("D", "12. Drive bay (on hold: gearbox decision)", "Motor mount, coupling, motor, hoses. Must be done before the skin closes the shell."),
 ("Z", "13. Close the shell", "Front ring, skin, runners. Skin goes on LAST."),
 ("X", "14. Dry tests", "Spin, thrust, torque reaction, conditioning flow, E-stop, proof load."),
 ("P", "15. Jacking pipes (batch 4, after the dry tests)", "Pin blocks into the 14 pipes. Not needed for the dry tests."),
]

J = []
def job(id, ph, lane, title, hrs=1.0, ppl=1, dep=(), steps=(), check="", parts="", tools="", weld=(), flag="", safety="", eta="", hold=False, optional=False):
    J.append(dict(id=id, ph=ph, lane=lane, t=title, hrs=hrs, ppl=ppl, dep=list(dep), steps=list(steps), check=check,
                  parts=parts, tools=tools, weld=[dict(j=w[0], s=w[1], n=w[2]) for w in weld], flag=flag,
                  safety=safety, eta=eta, hold=hold, opt=optional))

GRIND = "Flap disc (60-80 grit) to bright metal 1 in back from every weld line, both sides. Mill scale, laser oxide, paint and oil all cause porosity."
ACET = "Wipe the ground area with acetone on a clean rag just before fit-up. Wear clean gloves after this: skin oil causes porosity too."
TACK = "Tacks: 3/4 to 1 in long, same wire and settings as the final weld, ground at the ends (feather) so the final pass blends over them."
CLOCK = ("Tube lines (machine clock, seen from the front, clockwise from 12 o'clock = breather): line 1 = 22.5 deg, 2 = 67.5, 3 = 112.5, "
         "4 = 157.5, 5 = 202.5, 6 = 247.5, 7 = 292.5, 8 = 337.5. Tube centre radius R 8.864 in. Opposite pairs: 1-5, 3-7, 2-6, 4-8.")
COOL = "Let the joint cool to hand-warm before the next weld in the sequence."

# ---------------- S: setup and safety ----------------
job("S01","S","X","Miller Multimatic 255 welder delivered (FedEx 386897441742)", eta="2026-12-18",
    steps=["Sign for it. Check the box for damage before signing.","Contents should include the MDX-250 gun, stick holder, work clamp, .035/.045 drive rolls and the Ar/CO2 flowgauge regulator (no gas cylinder, no plug on the cord)."])
job("S02","S","X","Shielding gas and wire on hand (BOM-338, Airgas: not bought yet)", eta="2026-12-18",
    steps=["1 x C25 (75% Ar / 25% CO2) cylinder, CGA-580 valve.","1 x 33 lb spool ER70S-6, 0.035 in.","0.035 contact tips (a box of 10+). Harbor Freight order 133369299 also has tips and wire.","Spare nozzle and anti-spatter (gel or spray)."],
    flag="BOM-338 is still 'Awaiting purchase'. No gas = no welding at all. Buy it with the next order.")
job("S03","S","X","Electrician fits a plug for the lab's 480 V single-phase receptacle", eta="2026-12-18",
    steps=["The Multimatic 255 (907728) is the Auto-Line model, rated 208 to 575 V single-phase (Miller spec sheet DC12.9), so it runs on the lab's 480 V. Its cord comes with no plug.","Confirm the weld receptacle at grid 10, row J is SINGLE-phase 480 V (not three-phase) and within cable reach of the weld table.","Electrician fits the matching plug to the welder cord.","Included with the welder: flowgauge regulator, MDX-250 gun, stick holder, work clamp."],
    flag="Cord has no plug. Needs an electrician, and the receptacle must be single-phase.")
job("S04","S","X","Extinguishers, first aid and eyewash on site (BOM-204)", eta="2026-12-18",
    steps=["2 more ABC extinguishers (1 is on order), a first aid kit, the eyewash station.","One extinguisher within 10 ft of the weld table, one by the grinder bench."])
job("S05","S","X","Grinding and cut-off consumables on hand (BOM-216 items are ON HOLD)", eta="2026-12-18",
    steps=["2 or more 4-1/2 in angle grinders with guards.","Flap discs 60 and 80 grit (at least 20), cut-off wheels 0.045 in (10+), knotted wire cup brush, hard grinding wheels for tack prep.","Carbide burr set and a set of files (flat, half-round) for deburring.","Sam has to release the BOM-216 grinding lines or confirm the lab already has these."],
    flag="Every metal-prep job depends on these. BOM-216 grinding/cut-off items are still on hold.")
job("S06","S","X","Measuring and shimming kit on hand", eta="2026-12-18",
    steps=["Feeler gauge set 0.0015 to 0.025 in (on the buy list).","Steel shim stock 0.001 to 0.010 in (BOM-240).","Calipers 0-6 and 0-12 in, 24 in pi tape (BOM-183), 12 and 24 in squares, 4 ft straightedge, dial indicator with mag base.","Fillet weld gauge set (1/8 to 1/2 in) to check every weld size.","Temperature sticks (Tempilstik 150, 200, 300, 400 F) or an IR thermometer, for preheat and for heating the bearing cones.","Inside measurement for the 250 mm bore: a bore gauge or telescoping gauges plus a 9-10 in micrometer. If the lab has none, ask the job shop to write the measured bore on the ticket."])
job("S07","S","X","Prep and assembly consumables on hand", eta="2026-12-18",
    steps=["Acetone and lint-free rags, paint markers (white and yellow), soapstone, centre punch, scribe.","Bearing grease: NLGI 2 lithium-complex EP, about 2 lb (grade is still an open item in the design, see Open questions).","Anti-seize, blue threadlocker (Loctite 243), PTFE pipe-thread paste, light machine oil, cutting/tapping oil.","1/32 in gasket sheet (rear cover), closed-cell EPDM gasket tape 1/8 x 1 in (skin lap seam), sealant for the skin-to-front-ring butt joint."],
    flag="Grease grade and the skin sealant have not been chosen in the design records.")
job("S08","S","X","Torque wrench picked up from the Union in Austin (Abolox AB126999)", eta="2026-12-21",
    steps=["It was delivered to the Union on W 24th St on Dec 17 instead of the Bastrop lab. Someone has to collect it.","Also check the lab has a 3/8 in drive wrench for the small bolts (5 to 30 ft-lb)."])
job("S09","S","X","Taps, drills and cutters on hand", eta="2026-12-18",
    steps=["Taps (plug and bottoming) + tap wrenches: 1/4-20, 3/8-16, 1/2-13. Matching drills: #7 (0.201), 5/16, 27/64. Clearance drills: 0.266 (H), 0.413 (Z) for the M10 holes, 17/32.","82 deg countersink for 1/4-20 flat heads (runners).","Annular cutter about 1-5/16 in for the mag drill (socket-ring pin blocks, and later the pipe front blocks). Check the exact size against the SH-117 pin hole.","1/2 in drill (breather port) and 5/8 in drill (0.62 in intake-jet port)."])
job("S10","S","X","Plasma table (Langmuir) set up and cutting", eta="2026-12-21",
    steps=["Needed for the AR400 wedge blade and the 6 o'clock notch in intermediate ring 1.","Test-cut 1/2 in scrap and check kerf and bevel."])
job("S11","S","X","Hoist on site (Global 29524293)", eta="2026-12-22",
    steps=["Hoist due Dec 22, gantry crane Jan 11. Until then use the forklift or 3-4 people for anything over 50 lb."])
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

# ---------------- F: fixtures ----------------
job("F01","F","H","F1 weld table datum: check and fix flatness", hrs=2, ppl=2,
    steps=["Lay the 4 ft straightedge across the table in 6 directions over the work area (about 24 x 24 in).","Feeler under it. Grind high spots or shim low spots until a 1/32 in (0.031) blade does not pass anywhere.","Mark the centre of the work area and scribe two lines at 90 deg through it. Mark 8 lines at 22.5 + k x 45 deg (the tube lines) so plates can be clocked."],
    check="No gap over 1/32 in under the straightedge.")
job("F02","F","H","F2 box clamp set", hrs=1, ppl=1,
    steps=["4 deep-throat C-clamps (5 in or more throat), or 4 lengths of all-thread with nuts and big washers that pass through the plate bores.","Pad the jaws with scrap so they don't mark the plates."])
job("F03","F","H","F3 centring discs (hub ring and socket ring)", hrs=3, ppl=1,
    steps=["Disc A (hub ring on the rear bulkhead plate): 3/4 in plywood, turned on a router circle jig. Lower step a slip fit in the SH-112 bore (220 mm = 8.661 in), upper step a slip fit in the hub ring's MEASURED ID (from job R06).","Disc B (socket ring on SH-117): lower step a slip fit in the SH-117 bore (13.48 in), upper step a slip fit in the 20 in pipe ID (about 19.25 in; measure the actual ring).","Mark the 12 o'clock on each disc."],
    check="Each step slides in with no visible play.", dep=["R06"])
job("F04","F","H","F4 vertical frame stand and ring-plate spacers", hrs=3, ppl=2,
    steps=["Uses F1 as the base: thrust box face down, bulkhead box on top later.","Make 8 spacer blocks (wood or steel) that hold intermediate ring plate SH-105 #1 and #2 at their stations along the tubes: CAD Z 18.128 and Z 24.939 in, which is 6.561 and 13.372 in behind the rear face of the bulkhead rear plate (Z 11.567).","Check in the CAD whether those Z values are the ring plate's front or rear face before cutting the spacers.","Plumb line or a laser line down the bore centre to check the two boxes are concentric."],
    flag="Ring plate station Z values come from the CAD; confirm which face they refer to before cutting spacers.")
job("F05","F","H","F5 cutterhead squaring fixture", hrs=2, ppl=1,
    steps=["Angle plate or a big machinist square clamped to F1 so the paddle plates stand square (within 1/2 deg) to the bar.","A Ø5.000 mandrel (bar or pipe turned or picked to slip in the 5.06 in ID) to stack the 8 CH-113 hub rings on, standing up from the bar centre.","A centring template for the CH-112 pilot ring on the bar's rear face (laser or plywood)."])
job("F06","F","H","F6 mount-block stack clamp", hrs=1, ppl=1,
    steps=["A 0.75 in spacer bar to set the two gaps in each 4-slice stack.","Two 1/2-13 bolts or a bar clamp plus an angle block. Best fixture: bolt a real cutter on the 27 deg seat so the slices line up to it."])
job("F07","F","H","F7 skin roll template R 10.0 in", hrs=1, ppl=1,
    steps=["Plywood arc, R 10.0 in on the inside, about 24 in long, to check the rolled skin panels along their length."])

# ---------------- R: receiving and metal prep ----------------
job("R01","R","X","Laser batch 1 delivered (SendCutSend SG477173, FedEx Freight PRO 300477002540)", eta="2026-12-18",
    steps=["1 pallet, 370 lb, NO liftgate booked: have the forklift ready or 3 people to hand-unload. Someone must sign."])
job("R02","R","H","Receive laser batch 1: count and check every part", hrs=2, ppl=3, dep=["R01"],
    steps=["Count against the BOM-233 DXF list (19 lines): SH-103, SH-112, SH-104, SH-117, SH-105 x2, SH-116 x16, SH-114 x8, SH-106 x4, SH-120 x2, SH-108 skin blanks x2, CH-103 slices x16, CH-110 base layers, CH-112 pilot ring, and the 4 SH-107 front-ring laser layers (used: Sam switched back to them Dec 21, see Z02).","Caliper the thickness of each part type. Check plate flatness with the straightedge (1/32 in).","Check hole positions on the big plates with the 1/8 in drill templates.","Photograph the parts, log the date received in the Master BOM."],
    check="Every line counted; anything missing or wrong reported to Sam the same day.")
job("R03","R","H","Mark every laser part with its part number and orientation", hrs=1, ppl=2, dep=["R02"],
    steps=["Paint-marker the part number on every part. SH-103, SH-112, SH-104 and both SH-105 are all Ø19.88 in and look alike; SH-117 is Ø20.00. Mark them before anything else.","On every plate mark FRONT FACE and 12 o'clock (breather side on the bulkhead plates).","Bag and label the CH-103 slices (16) and CH-110 layers so they don't get lost."])
job("R04","R","H","Receive HSS and bar from Speedy Metals", hrs=1, ppl=1,
    steps=["BOM-001: 8 tubes at 20.50 in, 8 struts at 4.65 in, 8 struts at 3.10 in (HSS 2x2x1/4).","BOM-225 grate flat bar 1/4 x 1/2; BOM-230 2-1/2 in square bar for pin blocks.","Find the mill cert: the tubes should be A500 Gr C (most stock is dual B/C). Tell Sam if it says Gr B only."])
job("R05","R","H","Receive and tag the pipe", hrs=0.5, ppl=1,
    steps=["BOM-005 3 NPS Sch 40 (on site Dec 17, one piece already cut to 10-1/8 in), BOM-007 10 NPS XH x 5 in (on site Dec 17), BOM-006 1/2 NPS, BOM-008 2 NPS, BOM-236 8 NPS, BOM-226 1/4 NPS, BOM-227 1/2 NPT half coupling.","Tag each piece with its BOM number and part use."])
job("R06","R","H","Measure the hub ring pipe (BOM-007)", hrs=0.5, ppl=1, dep=["R05"], hold=True,
    steps=["ID at 12, 3, 6 and 9 o'clock at BOTH ends (8 readings). OD 10.75 in. Wall at 4 places.","Look for deep pitting inside (it is 'less than prime' stock with no mill cert)."],
    check="Every ID 9.78 in or less is good. Any ID over 9.80 in: STOP and tell Sam before anything else (the 250 mm bore may not clean up).")
job("R07","R","X","Job shop PO placed (BOM-235)", eta="2026-12-18",
    steps=["Covers: hub ring facing, box bore 250 J7 + 220/252 bores + seal faces, CH-106 spindle, CH-107, CH-108 and CH-109 finish turning, CH-111. See the Outside Shop Work doc, tab 1.","Ask the shop to confirm whether they tap the 12 carrier and 8 rear-cover holes or we do."],
    flag="No PO yet. This gates the whole bulkhead box, spindle and W2.")
job("R08","R","H","Number, square-check and dress all 24 HSS pieces", hrs=3, ppl=2, dep=["R04","S05"],
    steps=["Number the frame tubes 1-8, bulkhead struts B1-B8, thrust-box struts S1-S8. Mark which end is UP.","Stand a machinist square on 2 adjacent side faces at each end and look under the blade. If a 0.004 in blade passes at one corner, dress only that high corner with a flap disc and re-check.","Knock off the saw burrs inside and out so each end sits on its face, not on a lip."],
    check="0.004 in blade does not pass under the square at any end.")
job("R09","R","H","Measure every HSS piece and record", hrs=1.5, ppl=1, dep=["R08"],
    steps=["Caliper each piece at all 4 corners. Write the readings on the piece and in the shim record sheet (Frame shim and tack procedure doc).","The longest of each set sets the gap. Write the longest bulkhead strut length big: the job shop faces the hub ring to it."])
job("R10","R","H","Take the hub ring to the job shop for facing", hrs=2, ppl=1, dep=["R06","R07","R09"],
    steps=["Give the shop the longest bulkhead strut length from R09. Ask for both ends faced square, length = that number, +0.000/-0.001 in.","Pass on the ID readings from R06."])
job("R11","R","X","Hub ring back from the job shop, faced", eta="2026-12-22", dep=["R10"])
job("R12","R","H","Grind weld zones on all 24 HSS pieces", hrs=3, ppl=2, dep=["R08","S05"],
    steps=[GRIND+" On HSS: 1 in back from both ends, all 4 faces.","Do not grind the end faces themselves (they are the bearing faces)."])
job("R13","R","H","Deburr all laser parts", hrs=3, ppl=2, dep=["R02","S05"],
    steps=["File or flap-disc the dross off the bottom edge of every cut and every hole.","Break sharp edges lightly (do not round the plate ODs that the skin sits on)."])
job("R14","R","H","Degrease the laser parts (pickled and oiled steel)", hrs=1, ppl=2, dep=["R13"],
    steps=["SendCutSend HRPO plate comes oiled. Wipe both faces of every part with acetone.","Keep the cleaned parts off the floor, covered."])
job("R15","R","H","Tap the 12 seal-carrier holes in SH-103 (3/8-16)", hrs=2, ppl=1, dep=["R14","S09"],
    steps=["First measure one hole. If it is 5/16 in (0.3125, the tap drill) tap it. If it is bigger (clearance) or missing, STOP and tell Sam.","Put SH-103 flat on the drill press table. Use the press as a tap guide: tap in the chuck, chuck loose, turn by hand with tapping oil so every thread is square to the face.","Blow out chips. Thread a bolt into each to check."],
    check="All 12 accept a 3/8-16 bolt by hand.", flag="Skip if the job shop PO includes tapping (see R07).")
job("R16","R","H","Tap the 8 rear-cover holes in SH-112 (1/4-20)", hrs=1, ppl=1, dep=["R14","S09"],
    steps=["Measure a hole: #7 (0.201 in) means tap 1/4-20. Anything else, STOP and tell Sam.","Same drill-press tap-guide method as R15."],
    check="All 8 accept a 1/4-20 bolt by hand.", flag="Skip if the job shop taps them (see R07).")
job("R17","R","H","Protect the tapped holes from spatter", hrs=0.3, ppl=1, dep=["R15","R16"],
    steps=["Thread a scrap bolt into each tapped hole (or plug with high-temp tape) before the plates go on the weld table. Chase the threads after welding."])
job("R18","R","H","Cut and prep the stubs", hrs=2, ppl=1, dep=["R05","S05"],
    steps=["Saw 4 nozzle stubs SH-113 from 1/2 NPS at 7.10 in, the pressure-port stub SH-124 from 1/4 NPS at 7.10 in, the breather SH-122 from 2 NPS at 10.10 in (skip if already cut).","Outtake SH-109: use the 3 NPS piece cut to 10-1/8 in. Leave it long; it is trimmed at fit-up.","Deburr ID and OD. "+GRIND+" On each stub grind a band where it passes through each plate."])
job("R19","R","H","Cut and prep the grate bars", hrs=1, ppl=1, dep=["R04","S05"],
    steps=["Cut 2 bars of 1/4 x 1/2 flat (BOM-225) to fit across the outtake stub bore (3.068 in ID) as chords at their positions, so the 3 openings are 0.856 in wide.","Deburr, grind the ends bright."])
job("R20","R","H","Grind weld zones on the bulkhead box plates and ribs", hrs=2, ppl=2, dep=["R14","S05"],
    steps=[GRIND,"SH-103 and SH-112: 8 strut footprints, 16 rib lines, a 1 in band around the hub ring position, and around each stub hole.","SH-116 ribs x16: the 3 edges that get welded (laser oxide on the edges must come off)."])
job("R21","R","H","Grind weld zones on the hub ring", hrs=0.5, ppl=1, dep=["R11","S05"],
    steps=["Grind the OD bright 1 in back from each end. Do not touch the faced ends.","Measure its faced length and compare to the longest bulkhead strut (within 0.001 in)."])
job("R22","R","H","Lay out the strut and rib positions on both bulkhead plates", hrs=1.5, ppl=2, dep=["R20"],
    steps=[CLOCK,"Use the breather hole (12 o'clock) and outtake hole (6 o'clock) as the clock reference on each plate.","Scribe each 2 x 2 in strut footprint centred on R 8.864 in on its tube line, and the paired rib lines either side of each tube line from R 5.43 to R 7.75 in. Centre-punch the corners.","Do the SAME layout on both plates and check the two match by laying one on the other (front faces out)."])
job("R23","R","H","Grind weld zones on the thrust box parts", hrs=2, ppl=2, dep=["R14","S05"],
    steps=[GRIND,"SH-117 and SH-104: 8 strut footprints, band lines, gusset lines, socket ring circle on SH-117 rear face, nut pads around the 2 pin holes on SH-117's inside face.","SH-114 bands x8 and SH-106 gussets x4: welded edges."])
job("R24","R","H","Lay out the thrust box strut, band and gusset positions", hrs=1, ppl=2, dep=["R23"],
    steps=[CLOCK,"Struts on SH-117 and SH-104 at R 8.864 on the 8 tube lines. Bands between struts with ends 0.083 in clear of the struts. Gussets from the ring-plate ID to the band face (positions from the CAD).","Pin holes on SH-117 are at 3 and 9 o'clock: they set the clock."])

# ---------------- U: sub-welds ----------------
job("U01","U","H","Breather stub: drill the Ø0.50 flush-port hole", hrs=0.5, ppl=1, dep=["R18","S09"],
    steps=["Position from the CAD (BRE-COUP on SH-122): it sits on the drive-bay end, behind the rear plate, upstream of the duckbill. Measure from the CAD before drilling.","Centre-punch, drill Ø0.50 on the drill press with the stub in a V-block. Deburr inside and out."])
job("U02","U","W","Weld the 1/2 NPT half coupling to the breather stub", hrs=0.5, dep=["U01","S25"],
    steps=["Grind the coupling's weld end bright. Centre it over the hole.","Coat the threads with anti-spatter (don't screw a plug in while welding: it can seize).","Tack 2 places, then weld all round."],
    weld=[("Half coupling to SH-122 breather stub","1/8 in fillet, all round, seal","1 joint")],
    check="Thread clean (a 1/2 NPT plug starts by hand). Look down the stub: no weld or burr inside the bore.")
job("U03","U","H","Clamp the grate bars into the outtake stub", hrs=0.5, ppl=1, dep=["R18","R19"],
    steps=["Bars flush with the FRONT end of the stub, turned tangential (parallel to the paddle sweep), with 0.856 in gaps set by spacer blocks."])
job("U04","U","W","Weld the grate bars", hrs=0.7, dep=["U03","S25"],
    steps=["Weld each bar end to the stub bore on both faces.","Grind any weld standing proud of the FRONT face flush: the cutterhead paddles pass 0.25 in in front of this face."],
    weld=[("Grate bar ends to SH-109 bore (2 bars x 2 ends)","1/8 in fillet, both faces","8 short welds")],
    check="Front face flat across the stub and bars; gaps still 0.856 in.")
job("U05","U","H","Intake-jet lateral: cope the pipe and drill the port", hrs=1.5, ppl=1, dep=["R18","S09"],
    steps=["Cope one end of the 1/2 NPS lateral to fit the 3.5 in stub OD at 45 deg (grinder, file or hand plasma). Position along the stub from the CAD.","Drill the Ø0.62 port through the stub wall at 45 deg, stub in a V-block tilted 45 deg on the drill press (or mag drill).","Deburr the port inside the stub."])
job("U06","U","W","Seal-weld the intake-jet lateral to the outtake stub", hrs=0.5, dep=["U05","U04"],
    steps=["Tack 3 places, then weld all round.","Run a 5/8 drill through the port afterwards to clear any weld that dripped in."],
    weld=[("1/2 NPS lateral to SH-109 outtake stub","1/8 in fillet, all round, seal","1 joint")])
job("U07","U","H","Inspect the sub-welds", hrs=0.3, ppl=1, dep=["U02","U06"], hold=True,
    steps=["Wire-brush, fillet-gauge each weld, look for pinholes or cracks. Grind out and re-weld any pinhole (these are water barriers)."])

# ---------------- B: bulkhead box ----------------
job("B01","B","H","Fit-up: rear plate, hub ring and struts on F1", hrs=1.5, ppl=2, dep=["F01","F03","R21","R22","R12","R17","R09"],
    steps=["SH-112 flat on F1, REAR face down, clocked to the table lines.","Disc A (F3) in the bore; stand the faced hub ring SH-115 on it so it is centred.","Stand the 8 struts B1-B8 on their footprints, numbered end up as marked."],
    check="Hub ring OD runout to the plate OD within 1/32 in at 4 places (tape or caliper).")
job("B02","B","H","Fit-up: front plate on top, clock and clamp", hrs=1, ppl=3, dep=["B01"],
    steps=["Lower SH-103 (FRONT face up) onto the struts and ring.","Clock it to SH-112: slide the breather stub and the outtake stub through both plates as alignment pins.","Clamp with F2 at 4 places, light pressure."],
    check="Plate gap measured at 8 places is within 0.005 in of each other.")
job("B03","B","H","Shim every strut and the hub ring to bear", hrs=1.5, ppl=2, dep=["B02","S06"],
    steps=["Feeler each strut top at all 4 sides and the hub ring at 4 places. Record the biggest blade that enters on the record sheet.","Stack full 2 x 2 in steel shims to that reading and slide them in. No strips or part pads.","Re-check: a 0.002 in blade must not enter at any strut. These struts are short, so a gap here costs almost as much as at the thrust-box struts."],
    check="0.002 in blade does not enter at any strut or at the hub ring.",
    flag="0.002 in target for the bulkhead struts is my recommendation (same reason as the thrust-box struts). The build plan only says plate gap within 0.005 in.")
job("B04","B","H","Gun-reach trial before any tack", hrs=0.3, ppl=1, dep=["B03"],
    steps=["With the welder's gun (no arc), try to reach every joint inside the 4.65 in slot between the plates: rib-to-hub-ring, rib-to-plate, hub-ring-to-plate and the inner face of each strut.","Note which joints can't be reached with the box rear-down. Those are done after the box is flipped (B10). If a joint can't be reached in either position, STOP and tell Sam."])
job("B05","B","W","Tack the struts and hub ring", hrs=1, dep=["B04","S25"],
    steps=[TACK,"Struts: 2 tacks per end on opposite flats, top and bottom, in opposite pairs 1-5, 3-7, 2-6, 4-8.","Hub ring: preheat the joint area to 200 F (temp stick) first: this pipe has no mill cert and Sam asked for preheat. Then 4 tacks per plate at 12, 6, 3, 9 o'clock."],
    weld=[("Struts B1-B8 to SH-103 and SH-112","Tacks only","32 tacks"),("Hub ring SH-115 to both plates","Tacks only, 200 F preheat","8 tacks")])
job("B06","B","H","Re-feeler after tacking", hrs=0.5, ppl=1, dep=["B05"], hold=True,
    steps=["Feeler all 8 struts again. If any gap opened past 0.002 in: break that tack, re-shim, re-tack."],
    check="0.002 in blade does not enter anywhere.")
job("B07","B","H","Fit the 16 ribs", hrs=1, ppl=2, dep=["B06"],
    steps=["Slide the ribs in as pairs on each tube line, on the scribed lines, from the hub ring OD to the strut.","Check each rib touches the hub ring and both plates; a gap over 1/16 in gets the gap added to the fillet leg."])
job("B08","B","W","Tack the 16 ribs", hrs=1, dep=["B07"],
    steps=[TACK,"2 tacks per rib: one at the hub ring, one at a plate. Work in opposite pairs of lines."],
    weld=[("Ribs SH-116 to hub ring and plates","Tacks only","32 tacks")])
pairs = [("1","5"),("3","7"),("2","6"),("4","8")]
n=9
for a,b in pairs:
    job(f"B{n:02d}","B","W",f"Weld ribs on lines {a} and {b}: rib to hub ring", hrs=1.2, dep=[f"B{n-1:02d}"] if n>9 else ["B08"],
        steps=["Hub ring area preheated to 200 F before each weld (temp stick).","Weld each rib to the hub ring on both sides, full depth (4.57 in, vertical-up in the slot). Start at the rear plate end.",COOL,"Check the plate gap at 4 places after this step. If it closed more than 0.005 in anywhere, tell Sam before going on."],
        weld=[(f"Ribs on lines {a} and {b} (4 ribs) to hub ring SH-115","1/4 in fillet, both sides, full depth","8 welds x 4.57 in")])
    n+=1
# position 1 rear plate joints
job("B13","B","W","Rear plate joints with the box rear-down (all reachable)", hrs=3, dep=["B12"],
    steps=["Box still rear plate down. Weld every joint at the REAR plate that the gun reached in B04, in opposite pairs of lines (1-5, 3-7, 2-6, 4-8):","1) Ribs to SH-112, 1/4 in both sides, full 2.33 in.","2) Hub ring to SH-112, 1/4 in on the OD only, in 4 quarters (12-3, 6-9, 3-6, 9-12), 200 F preheat.","3) Struts to SH-112, 3/16 in all round.",COOL+" Check the plate gap at 8 places after each pair of lines."],
    weld=[("16 ribs to rear plate SH-112","1/4 in fillet, both sides, full length (2.33 in)","32 welds"),
          ("Hub ring to rear plate SH-112","1/4 in fillet, OD side only (bore is machined later)","1 ring weld in 4 quarters"),
          ("8 struts to rear plate SH-112","3/16 in fillet, all round","8 x 8 in")])
job("B14","B","H","Flip the box front-plate down", hrs=0.5, ppl=4, dep=["B13"],
    steps=["Let it cool. Lift with 4 people or the hoist (about 150 lb). Set it on F1 front plate down on clean scrap strips so the front face is not marked.","Keep the clamps on."], safety="Lift with legs, gloves on, hot metal marked HOT.")
job("B15","B","W","Front plate joints with the box front-down", hrs=3, dep=["B14"],
    steps=["Same order at the FRONT plate, in opposite pairs of lines:","1) Ribs to SH-103, 1/4 in both sides, full 2.33 in.","2) Hub ring to SH-103, 1/4 in on the OD only, 4 quarters, 200 F preheat.","3) Struts to SH-103, 3/16 in all round.","Also finish any rear-plate joints that could not be reached in B13 (flip back if needed).",COOL+" Check the gap at 8 places after each pair."],
    weld=[("16 ribs to front plate SH-103","1/4 in fillet, both sides, full length (2.33 in)","32 welds"),
          ("Hub ring to front plate SH-103","1/4 in fillet, OD side only","1 ring weld in 4 quarters"),
          ("8 struts to front plate SH-103","3/16 in fillet, all round","8 x 8 in")])
job("B16","B","H","Fit the stubs through both plates", hrs=1, ppl=2, dep=["B15","U07","R18"],
    steps=["Breather SH-122 at 12 o'clock (coupling on the drive-bay end), outtake SH-109 at 6 o'clock (no grate bars: dropped Dec 20; lateral where the CAD shows it), 4 nozzle stubs SH-113 at 270, 315, 45 and 90 deg, pressure-port stub SH-124 at 135 deg.","Every stub ends FLUSH with the front face of SH-103 (Z 6.0). Set it with a straightedge across the face.","Mark and trim the drive-bay ends to the CAD length (outtake and breather to Z 16.07)."])
job("B17","B","W","Seal-weld the stubs at both plates", hrs=2, dep=["B16"],
    steps=["Tack each stub, then weld all round at the front plate and at the rear plate.","Grind the front-face welds flush or smooth (muck side)."],
    weld=[("Outtake stub SH-109 to SH-103 and SH-112","3/16 in fillet, all round, seal","2 joints"),
          ("Breather stub SH-122 to both plates","1/8 in fillet, all round, seal","2 joints"),
          ("4 nozzle stubs SH-113 to both plates","1/8 in fillet, all round, seal","8 joints"),
          ("Pressure-port stub SH-124 to both plates","1/8 in fillet, all round, seal","2 joints")])
job("B18","B","H","Clean and inspect every bulkhead box weld", hrs=1.5, ppl=2, dep=["B17"], hold=True,
    steps=["Wire-brush off the glass (silicate) islands and spatter. Chase the tapped holes.","Fillet-gauge every weld. Look for cracks, undercut, porosity, unfilled craters. Mark repairs in yellow and have the welder fix them.","Seal welds: no pinholes anywhere."],
    check="Every weld at or over its size; no cracks or pinholes.")
job("B19","B","H","W1 hold point: measure, record, photograph", hrs=1, ppl=2, dep=["B18"], hold=True,
    steps=["Plate parallelism: gap at 8 places. Front face flatness with the straightedge in 4 directions. Write it on the record sheet.","Photograph the box from both sides and every weld group.","Coat the bare machined-to-be areas with light oil so they don't rust before the shop."],
    check="This is gate W1.")
job("B20","B","H","Take the box to the job shop", hrs=3, ppl=2, dep=["B19","R07"],
    steps=["Strap it to a pallet, forklift it onto the truck.","Hand over: the record sheet, the RFQ line 2 drawing (bore 250 mm J7, 220 mm rear bore, 252 mm front bore, seal faces), and ask them to confirm the J7 band on the return ticket."])

# ---------------- G: wedge ----------------
job("G01","G","X","AR400 plate for the CH-110 blade on hand (BOM-320)", eta="2026-12-28",
    flag="BOM-320 is 'Needs sourcing'. A 1/2 in AR400 piece about 8 x 4 in is enough.")
job("G02","G","H","Plasma-cut the AR400 wedge blade and grind the chamfers", hrs=2, ppl=1, dep=["G01","S10"],
    steps=["Cut the blade profile from the CH-110 blade DXF (Documents\\Shamir V2 As-Ordered...\\Waterjet batch 1, still valid for the blade).","Grind the 4 edge chamfers by hand to the drawing. AR400 is hard: use a hard grinding wheel, not a flap disc, and expect it to take a while.","Grind the weld edge bright."])
job("G03","G","H","Prep the wedge base layers", hrs=0.5, ppl=1, dep=["R14"],
    steps=["Deburr the 1/2 in and 1/4 in CH-110 base layers, grind the weld zones bright, check the 4 countersinks (17/32 holes, Ø0.938 countersink) are clean.","Stack them and clamp in line (pins or bolts through the countersunk holes)."])
job("G04","G","W","Weld the AR400 blade to the base", hrs=1.5, dep=["G02","G03","S25"],
    steps=["Preheat per the AR400 plate maker's data sheet (typically 200 to 300 F for 1/2 in; check the sheet). Check with temp sticks.","Low-hydrogen practice: dry, clean wire; no moisture on the parts.","Weld both sides, full 7.5 in length, with end returns. Weld the base layers to each other at their edges if the drawing shows it.","Let it cool SLOWLY (wrap in a welding blanket). Fast cooling cracks AR400."],
    weld=[("CH-110 AR400 blade to base and strip","5/16 in fillet, both sides, full 7.5 in, end returns, preheated","2 welds + 4 returns")],
    check="No cracks at the toes after it cools (look with a light at a low angle).")
job("G05","G","W","Hardface the 4 chamfered edges of the wedge", hrs=1, dep=["G04"],
    steps=["Hardfacing wire/rod per BOM-029. Thin passes along each chamfered edge.","Let cool slowly."],
    flag="Check BOM-029 hardfacing consumable is on hand.")
job("G06","G","H","Inspect the wedge, clean the countersinks", hrs=0.3, ppl=1, dep=["G05"], hold=True,
    steps=["Countersinks still clean and a 1/2-13 FHCS sits flush. No cracks."])

# ---------------- T: thrust box ----------------
job("T01","T","H","Drill the 2 socket-ring pin blocks (clearance, Sam's pick)", hrs=1.5, ppl=1, dep=["R04","S09"],
    steps=["Saw 2 blocks of the 2-1/2 in square bar to 2.50 in long. Deburr, grind all faces bright.","Drill a clearance hole through each, about Ø1-5/16 in (match the SH-117 pin hole: measure it first), with the mag drill and annular cutter. Hole centre 1.019 in from the block's inner face, so that it lines up with the SH-117 pin hole once the block sits on the bore.","Deburr both ends of each hole."],
    check="A 1-1/4 in bolt passes through freely.")
job("T02","T","H","Fit the 2 heavy hex nuts over the SH-117 pin holes", hrs=0.5, ppl=1, dep=["R23","R03"],
    steps=["Run a 1-1/4-7 bolt through each pin hole from the REAR face and thread a heavy hex nut (BOM-237) on the INSIDE face, snug. The bolt holds the nut square and centred.","Coat the bolt threads with anti-spatter."])
job("T03","T","W","Weld the 2 nuts inside SH-117 (do first: unreachable later)", hrs=0.5, dep=["T02","S25"],
    steps=["Weld each nut to the inside face of SH-117 around its flats. Keep weld off the threads.","Back the bolts out while still warm, then run them in and out again by hand."],
    weld=[("2 heavy hex nuts 1-1/4-7 to SH-117 inside face","1/4 in fillet around the nut (size not in the schedule: confirm)","2 nuts")],
    check="Bolt runs in by hand through both nuts.", flag="Weld size for the nuts is not in the weld schedule. 1/4 in all round is my suggestion; confirm with Sam.")
job("T04","T","H","Fit-up: SH-117, struts and SH-104 on F1", hrs=1, ppl=2, dep=["T03","R24","R12","R09","F01","F02"],
    steps=["SH-117 down on F1, INSIDE face (nuts) up.","Stand struts S1-S8 on their footprints, then lower SH-104 on top. Clamp lightly with F2."])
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
job("T09","T","H","Fit the 8 bands and 4 gussets", hrs=1, ppl=2, dep=["T08"],
    steps=["Bands SH-114 between the struts, ends 0.083 in clear of the struts (use a 5/64 drill bit as a feeler). They are welded to the plates only, never to the struts.","Gussets SH-106 from the ring-plate ID to the band face, at their CAD positions."])
job("T10","T","W","Weld the bands and gussets", hrs=3, dep=["T09"],
    steps=["Tack all, then weld in opposite pairs around the box. Bands to both plates along both edges. Gussets to both plates and to the band face.",COOL],
    weld=[("8 bands SH-114 to SH-104 and SH-117","3/16 in fillet (AISC minimum governs)","32 welds x 5.25 in"),
          ("4 gussets SH-106 to plates and band face","3/16 in fillet","12 welds")])
job("T11","T","X","Cierra pipe pieces delivered (BOM-031)", eta="2027-01-04",
    steps=["14 pipes at 18.00 in and 1 socket ring at 3.00 in. (No 2 in front-ring cut: the front ring is the laser layers again, Dec 21.)","Cierra is paid by ACH through the university; the school pays on Dec 30, so delivery is after that."],
    flag="")
job("T12","T","H","Prep the socket ring", hrs=1, ppl=1, dep=["T11","S05"],
    steps=["Check the 3.00 in ring: ends square within 1/32 in (it is used as cut). Deburr.",GRIND+" OD at the plate end; inside at the 2 pin-block spots (3 and 9 o'clock)."])
job("T13","T","H","Fit the socket ring and pin blocks on SH-117", hrs=1, ppl=2, dep=["T12","T10","T01","F03"],
    steps=["Flip the box so SH-117's REAR face is up. Disc B (F3) centres the ring on the SH-117 bore.","Set the 2 pin blocks inside the ring at 3 and 9 o'clock, flush on SH-117 over the pin holes. Run a 1-1/4-7 bolt through block, plate and into the welded nut to line them up.","Measure the gap between each block's flat face and the curved bore at the centre (about 0.08 in expected)."],
    check="Ring runout to the SH-117 OD within 1/32 in. Bolts run through both blocks into the nuts.")
job("T14","T","W","Weld the socket ring and pin blocks", hrs=2.5, dep=["T13"],
    steps=["Tack the ring at 4 places, then weld its OD to SH-117 all round. Leave the INSIDE clear: it is the pipe spigot seat.","Pin blocks: weld to the ring bore (2 x 2.5 in sides + 2.5 in along the bore) and to the SH-117 face. Where the block-to-bore gap at the centre is over 1/16 in, add the gap to the leg (so about 3/8 in there).","Keep the bolts in while welding so the holes stay lined up (anti-spatter on them)."],
    weld=[("Socket ring SH-118 OD to SH-117","1/4 in fillet, OD all round","1 ring weld"),
          ("2 pin blocks to the socket ring bore","5/16 in fillet (+ gap where over 1/16 in), both faces","2 blocks"),
          ("2 pin blocks to SH-117 face","5/16 in fillet","2 blocks")])
job("T15","T","H","Clean and inspect the thrust box", hrs=1, ppl=2, dep=["T14"], hold=True,
    steps=["Wire-brush, fillet-gauge every weld, mark repairs.","Bolts still run in by hand through both pin blocks into the nuts.","Record the box's end faces flatness (straightedge across SH-104)."])

# ---------------- K: seal carrier and rear cover ----------------
job("K01","K","X","CH-108 and CH-109 weldment plates ordered and on site",
    eta="2026-12-28",
    steps=["CH-108: 3/4 in flange Ø12 (waterjet), 1-1/2 in hub ring Ø7.125 (waterjet), 1/2 in spigot ring (laser).","CH-109: 1/4 in flange (10.5 OD, 8.661 hole), 1/2 in end disc (8.625 OD, 2.495 hole), laser. DXFs in Documents\\Shamir V2 DXF\\Batch 2 - CH-108 CH-109 weldment parts (Daniel to confirm)."],
    flag="Never ordered. Both have to go to the job shop with the box, so this is on the critical path.")
job("K02","K","H","Cut the CH-109 cup wall from the 8 in pipe", hrs=0.5, ppl=1, dep=["R05","S05"],
    steps=["Saw 2.0 in off the 8 NPS Sch 40 pipe (BOM-236). Ends square within 1/32 in. Deburr, grind weld zones bright."])
job("K03","K","H","Prep and fit the CH-108 seal carrier parts", hrs=1, ppl=1, dep=["K01","S05"],
    steps=["Deburr, degrease, grind weld zones bright on the flange, hub ring and spigot ring.","Stack them concentric (turn a plywood centring plug or use the bolt holes) and clamp."])
job("K04","K","W","Weld the CH-108 seal carrier", hrs=1.5, dep=["K03","S25"],
    steps=["Tack at 4 places, check concentric, then weld continuous. It is a water barrier: no pinholes, no stops without overlapping the restart.","Let it cool before unclamping."],
    weld=[("CH-108 hub ring to flange, spigot ring to flange","Continuous fillet, size NOT in the schedule","2 ring welds")],
    flag="Weld size for CH-108 is not set (build plan open item 10). Get it from Daniel or Sam before welding.")
job("K05","K","H","Fit the CH-109 rear cover parts", hrs=0.5, ppl=1, dep=["K01","K02"],
    steps=["Pipe cup through the flange hole (slip fit), end disc on the other end, both concentric, clamp."])
job("K06","K","W","Weld the CH-109 rear cover", hrs=1, dep=["K05","S25"],
    steps=["Tack, check square, weld continuous both rings. Water and grease barrier: no pinholes."],
    weld=[("CH-109 flange to 8 in pipe cup","Continuous fillet, size NOT in the schedule","1 ring weld"),
          ("CH-109 end disc to pipe cup","Continuous fillet, size NOT in the schedule","1 ring weld")],
    flag="Weld size not set (build plan open item 10).")
job("K07","K","H","Leak-check and send CH-108 and CH-109 to the job shop", hrs=1, ppl=1, dep=["K04","K06","R07"], hold=True,
    steps=["Dye-penetrant or bright-light check of every weld for pinholes (no pressure test is possible yet); grind out and re-weld any.","Deliver with RFQ lines 5 and 6 (CH-108 spigot and seal bore turned in one setup; CH-109 3.250 in seal bore and flange face)."])

# ---------------- C: cutterhead ----------------
job("C01","C","X","Cutterhead batch 2 ordered and on site (BOM-319, SendCutSend $792.74 cart)", eta="2026-12-28",
    steps=["Lam A x2, lam B x1, CH-102 paddle plates x4, CH-114 gussets x4, CH-113 hub rings x8, all 1/2 in A36.","The cart is built but NOT ordered. Sam balked at the price and was shown cheaper options."],
    flag="Not ordered. Also open: CH-113 hub as 8 laser rings or one turned tube from the job shop (Sam hasn't answered).")
job("C02","C","X","Cutterhead weld sizes set (Daniel / Sam)", eta="2026-12-28",
    steps=["Missing from the weld schedule: lamination seams, paddle plates to bar and to each other, gussets, hub stack to bar and paddles, pilot ring CH-112.","The CH-000 v27 weld note says: fill the paddle/gusset/hub-ring gaps with weld to Z 3.5, weld return at the paddle tip (R 7.95), stitch the paddle plate pairs."],
    flag="Build plan open item 10. The welder needs a size on every joint.")
job("C03","C","H","Receive, mark and prep batch 2", hrs=2, ppl=2, dep=["C01","S05"],
    steps=["Count and mark every part. Deburr, degrease, grind weld zones bright on all edges that get welded.","Lam A x2 and lam B: grind the faces that touch only at the seam edges (the faces don't need grinding)."])
job("C04","C","H","Stack and clamp the 3 bar laminations", hrs=1, ppl=2, dep=["C03","F05"],
    steps=["Lam A, A, B in order (B is the rear lamination). Line up the 12 Ø10.5 mm holes with 3 M10 bolts or pins through the stack; clamp every 4 in with C-clamps so there is no gap between plates.","Feeler the seams: no gap over 0.010 in."])
job("C05","C","W","Weld the lamination seams", hrs=2.5, dep=["C04","C02","S25"],
    steps=["Weld the outside seams fully (the CH-101 note: seams fully welded). Short alternating runs on opposite sides to keep the bar flat.","Check flatness of the rear face with the straightedge between runs."],
    weld=[("CH-101 lamination seams (2 seams, full perimeter)","Continuous, size per C02","2 seams")])
job("C06","C","H","Stack the 8 CH-113 hub rings on the mandrel", hrs=0.5, ppl=1, dep=["C03","F05"],
    steps=["8 rings on the Ø5.000 mandrel standing up from the bar's front face centre (hub sits Z -0.5 to 3.5). Clamp the stack down."])
job("C07","C","W","Weld the hub ring stack and stack to bar", hrs=2, dep=["C05","C06"],
    steps=["Weld the ring-to-ring seams on the OD (rotate around, short runs), then the stack to the bar.","After cooling, check the ID still slips over a Ø5.000 gauge (the spindle collar). Welding can shrink it."],
    weld=[("CH-113 ring-to-ring seams (7) and stack to bar","Size per C02","8 ring welds")],
    check="Ø5.000 gauge slips through the stack.")
job("C08","C","H","Fit the 4 paddle plates and 4 gussets on F5", hrs=1, ppl=2, dep=["C07"],
    steps=["2 paddle plates per arm side by side make each 1 in paddle (y ±0.5, R 3.21 to 7.95, up to Z 4.62). Gussets either side (y 0.5 to 1.0).","Square to the bar within 1/2 deg with F5."])
job("C09","C","W","Weld the paddles and gussets", hrs=3, dep=["C08"],
    steps=["Stitch each paddle plate pair together.","Paddles and gussets to the bar; fill the gap between paddles, gussets and the hub stack with weld up to Z 3.5 (Sam accepted FoS 1.49 on this).","Weld return around the paddle tip at R 7.95 (it is a hot spot).","Alternate arms to balance heat."],
    weld=[("Paddle plate pairs stitched","Size per C02","4 plates"),("Paddles and gussets to bar","Size per C02","2 arms"),
          ("Gap fill paddle/gusset/hub to Z 3.5","Fill weld","2 arms"),("Paddle tip return at R 7.95","Return","2 tips")])
job("C10","C","H","Prep and stack the 16 CH-103 mount-block slices in F6", hrs=1.5, ppl=2, dep=["C09","R14","F06"],
    steps=["4 slices per block, 4 blocks, centred at ±5.25 and ±8.75 in. Slices at block-local x -1.75 to -1.25, -0.5 to 0, 0 to 0.5, 1.25 to 1.75 in; the 0.75 in gaps set with the spacer bar.","Roof flat across all 4 slices: check with a straightedge, or bolt a cutter on as the fixture."])
job("C11","C","W","Weld the 4 mount-block stacks to the bar", hrs=2.5, dep=["C10"],
    steps=["Tack, then weld each block: the full 4 in on the two outer faces, and only 1.5 in centred (|y| ≤ 0.75 in) on each of the 4 gap faces, so the welds stay clear of the 27 deg bolt holes."],
    weld=[("CH-103 stacks to bar, outer faces","3/16 in fillet, full 4 in","8 welds"),("CH-103 stacks to bar, gap faces","3/16 in fillet, 1.5 in centred","16 welds")])
job("C12","C","H","Centre the pilot ring CH-112 on the bar's rear face", hrs=0.5, ppl=1, dep=["C11","F05"],
    steps=["Deburr, grind bright. Line up its 12 Ø10.5 mm holes with the bar holes using 3 M10 bolts, centred with the template."])
job("C13","C","W","Weld the pilot ring CH-112", hrs=0.7, dep=["C12"],
    steps=["Short alternating welds around the ring to the bar's rear face."],
    weld=[("Pilot ring CH-112 to bar rear face","Size per C02","1 ring")])
job("C14","C","H","Clean, inspect and check the rear face for flatness", hrs=1, ppl=1, dep=["C13"], hold=True,
    steps=["Wire-brush, fillet-gauge every weld.","Straightedge and feelers across the rear face over the hub: the head joint must seat flat on the spindle face. If it rocks, grind the high spot or send it for a skim."],
    check="0.004 in blade does not pass under the straightedge over the hub area.")
job("C15","C","H","Drill and tap the 16 cutter holes at 27 deg", hrs=4, ppl=2, dep=["C14","S09"],
    steps=["On the drill press with the bar on a 27 deg angle plate (2 setups of 8), drill 27/64 through the mount-block gaps into the bar and tap 1/2-13, at x = ±4.375, ±6.125, ±7.875, ±9.625 in.","Use tapping oil, start the tap square in the press, finish by hand.","Only 8 of the 16 holes are used; tap them all anyway."],
    check="Each hole takes a 1/2-13 bolt by hand; a cutter sits flat on both seats.")
job("C16","C","H","Drill and tap the 4 wedge holes (1/2-13 through)", hrs=1, ppl=1, dep=["C14","G06","S09"],
    steps=["At (±2.85, ±1.25) in from the bar centre. Clamp the finished wedge in place and use its countersunk holes as a drill guide (spot with a 17/32 bit), then drill 27/64 and tap 1/2-13 through."],
    check="All 4 FHCS sit flush in the wedge.")
job("C17","C","H","Coat the cutters with anti-stick coating", hrs=0.5, ppl=1,
    steps=["Scott Wells' advice for the Bastrop clay. Coat the 8 cutters (4 spares too) except the carbide tip and the seat face."],
    flag="No coating product is chosen in the records. Sam to pick one.")

# ---------------- J: job shop ----------------
job("J01","J","X","Bored box, spindle CH-106, CH-107, CH-111 back from the job shop", eta="2027-01-04", dep=["B20"])
job("J02","J","X","CH-108 and CH-109 back from the job shop", eta="2027-01-06", dep=["K07"])
job("J03","J","H","Inspect the bored box", hrs=1, ppl=1, dep=["J01","S06"], hold=True,
    steps=["250 mm bore at 3 depths and 2 angles (90 deg apart). J7 = 250.000 -0.016 / +0.030 mm (9.8419 to 9.8437 in). Write all 6 readings down.","220 mm rear bore and 252 mm front bore, seal faces clean, no burrs. Tapped holes chased if the shop tapped them."],
    check="All 6 bore readings inside J7. If not: tell Sam before anything else.")
job("J04","J","H","Protect the bore and machined faces from rust", hrs=0.2, ppl=1, dep=["J03"],
    steps=["Wipe a thin film of light oil or grease on the bore and seal faces, cover with plastic. Bare machined steel flash-rusts in days."])
job("J05","J","H","Inspect the spindle, spacer and end plate", hrs=1, ppl=1, dep=["J01"], hold=True,
    steps=["Spindle: Ø140 n6 seats, Ø5.000 seal collar, 12 M10 taps 22 mm deep, rear stub and keyseat, no nicks. Compare with the shop's measured sizes on the ticket.","CH-107 width and faces, CH-111 holes vs the 6 tapped holes in the spindle end.","Oil and wrap everything."])
job("J06","J","H","Inspect CH-108 and CH-109 from the shop", hrs=0.5, ppl=1, dep=["J02"], hold=True,
    steps=["CH-108: Ø6.000 seal bore, spigot, O-ring groove, 12 holes line up with SH-103. CH-109: 3.250 in seal bore, flange flat, 8 holes on Ø9.75 BC.","Oil and wrap."])

# ---------------- M: shell frame ----------------
job("M01","M","H","Notch intermediate ring plate 1 at 6 o'clock (approved deviation)", hrs=1, ppl=1, dep=["R03","S10"],
    steps=["On SH-105 ring 1 (the one at Z 18.23, nearest the bulkhead): plasma a Ø3.75 in hole centred at (0, -6.92) in (straight below the centre), merged into the centre hole, out to about r 8.8 in. It clears the tubes by about 0.2 in. This lets the 3 in muck hose through.","Grind the cut edge smooth (the hose rubs on it)."],
    flag="Sam approved this notch Dec 17. Ring 2 notch waits on the gearbox decision (D01). Not in the CAD yet.")
job("M02","M","X","Ring 2 notch size decided (waits on gearbox decision)", dep=["D01"],
    flag="Ring 2 (Z 24.94) notch size depends on whether a gearbox is added to the BMK6-1000.")
job("M03","M","H","Notch intermediate ring plate 2 (size from M02)", hrs=1, ppl=1, dep=["M02","S10"],
    steps=["Same method as M01, at 6 o'clock, size from M02.","If the gearbox decision comes after the frame is welded, cut it in place with the hand plasma: shield the tubes and wiring with a steel plate, grind the edge smooth."])
job("M04","M","H","Prep the ring plates", hrs=1, ppl=1, dep=["M01","R14","S05"],
    steps=[GRIND+" At the 8 tube notches on both faces."])
job("M05","M","H","Frame fit-up on F4: thrust box down, tubes, ring plates", hrs=2, ppl=3, dep=["T15","J04","M04","F04","R12","R09"],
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
job("M15","M","H","Hold point: re-check the 250 mm bore after frame welding", hrs=0.5, ppl=1, dep=["M14"], hold=True,
    steps=["Same 6 readings as J03."],
    check="Still inside J7. If it moved out, the whole frame goes back to the job shop: tell Sam.")
job("M16","M","D","",)
J.pop()

# ---------------- A: spindle cartridge ----------------
job("A01","A","H","Clean everything for the bearing assembly", hrs=1, ppl=1, dep=["J05","M15","S07"],
    steps=["Do NOT wash the new Koyo bearings: their preservative is compatible with grease.","Clean the spindle seats, collar, CH-107, CH-111 and the box bore with solvent and lint-free rags. Stone off any nick.","Work on a clean bench covered with paper. No grinding nearby while bearings are open."])
job("A02","A","H","Measure the bearing bay and pick the rear-cup shim", hrs=1, ppl=1, dep=["A01"], hold=True,
    steps=["The two cups butt each other in the bore. The carrier spigot clamps the front cup and the rear cup must bear on the rear plate.","On the real box: measure from the rear-plate shoulder to the front-plate face through the bore, subtract the two cup widths and the spigot length. The difference is the shim behind the rear cup (the CAD shows about 2.1 mm, because the struts are 4.65 not 4.567 in).","Write it down. Make the shim as a full ring from shim stock (or the 16 ga spacer rings in BOM notes)."],
    check="Shim number recorded. With the carrier bolted later there must be NO gap behind the rear cup.")
job("A03","A","H","Bench: heat and fit the front cone on the spindle", hrs=1, ppl=2, dep=["A01","S06"],
    steps=["The cones go on from the REAR (stub) end: the Ø160 mm shoulder is at the FRONT of the seats.","Heat the front cone DRY on the hot plates to about 90 C (195 F). Check with a temp stick or IR thermometer. NEVER over 120 C.","Slide it on in one go until it hits the shoulder. Hold it there with a drift for 1 minute while it grips (it pulls away as it cools if you let go)."],
    safety="Heat-proof gloves. The cone is 90 C.", check="After cooling, 0.0015 in feeler does not enter between cone and shoulder.")
job("A04","A","H","Bench: cone spacer CH-107 and the rear cone", hrs=1, ppl=2, dep=["A03"],
    steps=["Slide CH-107 on against the front cone.","Heat the rear cone dry to about 90 C, slide it on against the spacer, hold until it grips."])
job("A05","A","H","Bench: bolt the end plate CH-111", hrs=0.5, ppl=1, dep=["A04","S08"],
    steps=["Only when both cones are back to room temperature.","6 x 1/2-13 x 1-3/4 SHCS Gr 8, blue threadlocker, criss-cross in 3 stages. CH-111 clamps the cone stack (the stack is 1.5 mm longer than the seat on purpose)."],
    check="Cones and spacer tight: 0.0015 in feeler does not enter at any joint.",
    flag="No torque values are in the records. Standard Gr 8 1/2-13 into steel is about 75-90 ft-lb oiled; confirm with Sam/Daniel.")
job("A06","A","H","Grease-pack both cones", hrs=0.5, ppl=1, dep=["A05","S07"],
    steps=["Hand-pack: press grease into the wide end of each roller cage with your palm until it comes out the small end, all the way round.","Wipe a thin film on the roller faces. Keep the spindle covered until it goes in."],
    flag="Grease grade not set in the design (see S07).")
job("A07","A","H","Bench: transfer-drill the cutterhead to the spindle face", hrs=1, ppl=2, dep=["A05","C15","C16"],
    steps=["Clamp the cutterhead (pilot ring on the Ø76 pilot) to the spindle front face, line up the holes.","Run a Ø10.5 mm (0.413 'Z') drill through the bar stack and pilot ring at each of the 12 holes so every M10 bolt passes freely into the spindle taps.","Trial-bolt with 12 M10 x 60, then take the head OFF again: it can't go on until the spindle, cups and carrier are in."])
job("A08","A","H","Rear cup into the bore from the FRONT, onto the shim", hrs=1, ppl=2, dep=["A02","J04"],
    steps=["Chill the cup in a freezer overnight if possible.","Lay the measured shim ring on the rear-plate shoulder. Thin film of oil on the cup OD.","Push the cup in from the FRONT through the 252 mm front bore (the 220 mm rear bore is too small). Tap evenly round the face with a soft drift (brass or aluminium), never one spot."],
    check="0.0015 in feeler does not enter behind the cup anywhere.")
job("A09","A","H","Spindle into the box from the front", hrs=1, ppl=3, dep=["A08","A06","S11"],
    steps=["Lift with the hoist (about 100 lb with cones). The box sits rear plate down or on its side so the spindle goes in level.","The rollers (Ø234 mm) clear the 250 mm bore: guide it slowly so the rollers don't hit the bore edge. The stub comes out through the 220 mm rear bore into the drive bay."])
job("A10","A","H","Front cup in from the front", hrs=0.5, ppl=2, dep=["A09"],
    steps=["Fill the space between the two cones about half full of grease first.","Push the front cup in over the front cone until it touches the rear cup."])
job("A11","A","H","Seal carrier: seals, grease, O-ring, bolt down", hrs=1.5, ppl=2, dep=["A10","J06","S08"],
    steps=["Press the two 5 x 6 in lip seals into CH-108, lips facing the MUCK (front) side. Press evenly with a flat plate, never hammer the seal face.","Fill the space between the two seals with grease. Grease the seal lips.","O-ring AS568-274 into the flange groove with a dab of grease.","Slide the carrier over the Ø5.000 collar from the front (wrap any sharp edge with tape so the lips don't cut).","12 x 3/8-16 x 1-1/8 SHCS Gr 8, criss-cross in 3 stages."],
    flag="No torque value in the records. Typical Gr 8 3/8-16 into 1/2 in steel taps: about 30 ft-lb; confirm.")
job("A12","A","H","Check end play and fix the shim if needed", hrs=1, ppl=2, dep=["A11"], hold=True,
    steps=["Dial indicator on the spindle face. Push and pull the spindle hard (bar through the head bolt holes). Turn by hand: it must turn smoothly with no tight spots.","Too tight or too loose: carrier off, change the shim behind the rear cup, repeat."],
    check="End play within the target, smooth rotation.",
    flag="No end-play target is in the records. For a slow tapered pair, 0 to 0.002 in (0 to 0.05 mm) is a common target; Sam/Daniel to confirm.")
job("A13","A","H","Rear cover, rear seal and grease fill (from the drive bay)", hrs=1, ppl=2, dep=["A12","J06"],
    steps=["Press the 2.5 x 3.25 in lip seal into CH-109, lip facing IN (toward the bearing, to hold grease). Grease the lip.","Cut a 1/32 in gasket with the 8 holes. Fill the cover cup with grease.","Tape the stub keyway so it can't cut the seal, slide the cover over the stub, bolt to SH-112 with 8 x 1/4-20 x 5/8 SHCS, criss-cross."],
    check="Must be done BEFORE the motor mount and skin, which block these bolts.", flag="1/4-20 torque not in the records (about 8 ft-lb into steel taps is typical).")
job("A14","A","H","Duckbill valve into the breather stub", hrs=0.2, ppl=1, dep=["B20","J01"],
    steps=["From the drive bay. Air leaves the chamber through it, so the BILL points DOWNSTREAM, toward the drive bay. Follow the valve's flow arrow.","The parts card says 'bill toward the chamber': that would block the breather. Check the arrow."],
    flag="BOM-151 duckbill is 'Needs sourcing'. Orientation conflict noted above.")
job("A15","A","H","Cutterhead onto the spindle", hrs=1, ppl=2, dep=["A13","A07","S08"],
    steps=["Seal carrier must already be on: the arms cover its bolts.","Pilot ring over the Ø76 pilot. 12 x M10 x 60 SHCS 12.9 with blue threadlocker, star pattern in 3 stages."],
    flag="No torque value in the records. A typical M10 12.9 value is about 60 ft-lb (80 N·m); confirm.")
job("A16","A","H","Bolt the centre wedge", hrs=0.3, ppl=1, dep=["A15","C16"],
    steps=["4 x 1/2-13 x 1-1/2 FHCS with blue threadlocker. It covers the head bolts, so it always comes off FIRST."])
job("A17","A","H","Bolt on the 8 cutters", hrs=0.5, ppl=1, dep=["A16","C17"],
    steps=["Anti-seize on the 8 cutter bolts (1/2-13 x 1-3/4 + F436 washers): they come off for cutter changes.","Two cutters per block, one for each rotation direction."],
    flag="BOM-039/040 cutter bolts are 'Needs sourcing'.")

# ---------------- D: drive bay ----------------
job("D01","D","X","Gearbox decision and coupler (BOM-053 on hold)",
    steps=["Sam put the 8020 coupler on hold Dec 17: a gearbox may be added to the BMK6-1000. That changes the coupler, the mount and the ring 2 notch."],
    flag="On hold. Motor mount, coupling, hoses and the skin all wait on this.")
job("D02","D","X","Motor mount plate and brackets designed, BOM lines added", dep=["D01"])
job("D03","D","H","Cut and prep the 4 motor-mount angle brackets", hrs=1.5, ppl=1, dep=["D02","S05"],
    steps=["Current draft: 4 angles 3 x 2 x 1/4 x 2 in at 22.5, 112.5, 202.5, 292.5 deg on the tube inner faces. Use the final design."])
job("D04","D","W","Weld the motor-mount brackets to the frame tubes", hrs=1.5, dep=["D03","M15"],
    steps=["Bolt the mount plate to the brackets loosely, line the plate up to the spindle with a dial indicator, then tack and weld the brackets."],
    weld=[("4 angle brackets to frame tube inner faces","Size per the final design","4 brackets")])
job("D05","D","H","Coupling, mount plate and motor in", hrs=3, ppl=3, dep=["D04","A13"],
    steps=["Coupling hub on the spindle stub (key, set screw with threadlocker), mount plate, motor through the 13.5 in ring-plate holes, coupling chain, chain grease."])
job("D06","D","X","Hydraulic hoses and fittings (BOM-055), HPU power-on (480 V, BOM-202)", eta="2027-01-04")
job("D07","D","H","Run the motor hoses and the water, breather and pressure lines", hrs=3, ppl=2, dep=["D05","D06"],
    steps=["PTFE paste on NPT threads (not on JIC/ORB seal faces).","3 in muck hose through the ring notches to the outtake stub. Nozzle and pressure-port lines. Breather line.","Leak-check every fitting at pressure before the skin goes on."])

# ---------------- Z: close the shell ----------------
job("Z01","Z","X","2.00 in front-ring cut added to the Cierra order (or cut in the lab from the drop)", eta="2027-01-04",
    steps=["After 14 x 18 in and 1 x 3 in, about 9 in of the 22 ft stick is left: enough for the 2 in ring.","If Cierra can't add it: cut it in the lab from the drop with the plasma and grind the faces square."],
    flag="Sam's Dec 17 pick. Someone has to ask Cierra.")
job("Z02","Z","H","Stack and clamp the 4 laser layers of the front ring SH-107", hrs=1.5, ppl=2, dep=["R13","S05"],
    steps=["Dec 21: Sam switched the front ring back from the 2 in pipe cut to the 4 laser layers from SendCutSend batch 1 (2.00 in thick in all, OD 19.88 in so the skin fits over it).",
           "Lay out the 4 layers by their part marks. The inside diameters step: the layer with the BIGGEST hole goes at the FRONT (Z 0), so the steps make the inside cutting bevel. The rear layer (Z 1.5 to 2.0) carries the screw taps.",
           "Grind the mill scale off a 1/2 in band at the inside step corners where the stitches go. "+GRIND,
           "Stack front layer DOWN on the flat table. Line up the ODs with a straightedge all round and the 12 o'clock marks on all layers. Clamp with at least 6 C-clamps evenly spaced."],
    check="OD lined up within 1/32 in all round (feel each seam with a fingernail; no layer stands proud). Stack sits flat on the table.")
job("Z10","Z","W","Stitch-weld the front ring layers", hrs=1.5, dep=["Z02"],
    steps=["Weld only at the INSIDE step corners (where each layer steps out from the one behind it). Do NOT weld the outside: the skin sits on the OD.",
           "1 in stitches, 8 per seam, evenly spaced. Stagger each seam's stitches from the seam before it. Weld opposite pairs around the ring to keep it flat.",
           "Keep every stitch at least 1/2 in away (around the ring) from the 12 screw spots marked on the rear layer (10 skin screws + 2 runner screws at Z 1.75).",
           COOL+" Unclamp, check flat on the table, wire-brush. Lightly break the sharp front inside edge with a flap disc."],
    weld=[("SH-107 front ring layers, inside step corners (3 seams)","3/16 in fillet stitches, 1 in long","24 stitches")],
    check="Ring flat on the table within 1/16 in. OD clean with no weld or spatter where the skin goes.")
job("Z03","Z","H","Trim 2 in off the front edge of both skin blanks", hrs=1, ppl=2, dep=["R02","S05"],
    steps=["With the pipe front ring, the skin starts at Z 2 and butts the ring, so each 35.5 in blank becomes 33.5 in along the machine axis. Trim the FRONT edge before the panels go to the roller.","Deburr."],
    flag="Part of Sam's Dec 17 pipe-ring pick. Do before Z04.")
job("Z04","Z","X","Skin panels rolled to R 10 in (outside roller: no shop found yet)", eta="2027-01-06", dep=["Z03"],
    steps=["Accept the short flat at the seam (Sam, Dec 16). Check each panel against the F7 template on return."],
    flag="Build plan open item 11: no roller found.")
job("Z05","Z","H","Prep the sled runners SH-120", hrs=2, ppl=1, dep=["R13","S09"],
    steps=["Countersink the 7 holes in each runner by hand, 82 deg, so a 1/4-20 FHCS sits flush or just below.","Grind the 45 deg x 0.375 in lead chamfer at the FRONT end of the outer face to a scribed line."])
job("Z06","Z","X","How the pipe front ring is held to the shell: confirmed by Sam",
    steps=["In the working CAD only the skin and the 2 runners tie the ring to the bulkhead (no tubes in the Z 2-6 bay), and the 8 skin screws into the ring were removed.","Decide: runner screws only, add skin screws back, or weld the ring to something."],
    flag="Open: the CAD change of Dec 16 leaves the front ring held by 2 runner screws. Needs Sam's call before Z08.")
job("Z07","Z","H","Final drive-bay check before closing", hrs=0.5, ppl=1, dep=["A13","A14","D07"], hold=True,
    steps=["Rear cover bolts tight, duckbill in, motor and coupling done, every hose and line leak-free at pressure. Once the skin is on, the drive bay is only reachable through the 13.5 in hole."])
job("Z08","Z","H","Fit the skin, match-drill and tap", hrs=5, ppl=3, dep=["Z07","Z04","Z10","Z06","M15"],
    steps=["Set the front ring in place at Z 0 to 2. Sealant bead around the ring OD: the skin panels run the full 35.5 in from Z 0 and lap over the ring.","Washers (SH-121) as spacers on the tube and strut faces, then the two rolled panels, plain 1 in lap at the seam with EPDM gasket tape on the lap, outer panel over the under panel.","Strap the panels down. Drill Ø0.201 (#7) through the skin into the tubes and struts at every screw station in the CAD (46 places, 10 of them into the front ring at Z 1.75).","Take the skin off, open the skin holes to Ø0.266, tap 1/4-20 by hand into the tube and strut walls and the front ring with tapping oil, deburr.","Refit and screw down with 1/4-20 x 1/2 BHCS over the washers."],
    check="Panels match F7; every screw tight; lap gasket continuous.")
job("Z09","Z","H","Fit the sled runners over the skin", hrs=2, ppl=2, dep=["Z08","Z05"],
    steps=["Runners on the 2 invert tube lines (4 and 5: 157.5 and 202.5 deg), front chamfer forward.","Clamp, drill Ø0.201 through each runner hole into the tubes, struts and front ring (at Z 1.75, into the rear laser layer). Tap 1/4-20.","1/4-20 x 1 FHCS with blue threadlocker."])

# ---------------- X: tests ----------------
job("X01","X","X","Thrust cylinders on site and plumbed (BOM-056, Bailey)", eta="2027-01-08")
job("X02","X","H","Pre-test check: every bolt marked and torqued", hrs=1, ppl=1, dep=["A17","Z09"], hold=True,
    steps=["Walk every bolted joint. Paint-mark each bolt head across the joint after torque check (shows if it turns later)."])
job("X03","X","H","Dry test 1: spin", hrs=3, ppl=3, dep=["X02","D07"],
    steps=["Spin the cutterhead both directions at low flow. Listen for rubbing; watch the bearing area temperature (IR) every 10 min; check the seals for weeping."])
job("X04","X","H","Dry test 2: thrust dead-head at the 1,700 psi relief", hrs=3, ppl=3, dep=["X03","X01"],
    steps=["Each cylinder to the 1,700 psi relief (593.9 kN cap). Step 25 / 50 / 75 / 100 %, hold 1 minute each. This is the frame proof load: it seats the shimmed tube ends.","Verify the 50 bar retract relief; do NOT load-test retraction."],
    flag="The lab stop is only rated 60 bar, so the dry test proof-loads to about half the cap unless the Bailey cylinders are used (frame shim doc).")
job("X05","X","H","Dry test 3: torque reaction", hrs=2, ppl=3, dep=["X04"])
job("X06","X","H","Dry test 4: conditioning flow", hrs=2, ppl=2, dep=["X03"],
    steps=["Run water through the 4 nozzles, the intake-jet lateral and the breather flush port. Check flow and leaks. Add the detergent additive with ACP-214 per Scott Wells."])
job("X07","X","H","Dry test 5: E-stop", hrs=1, ppl=2, dep=["X03"])
job("X08","X","H","After the tests: inspect welds and re-gauge the bore", hrs=2, ppl=2, dep=["X04","X05","X06","X07"], hold=True,
    steps=["Look over all 16 tube-end welds, all strut welds and the pin-block welds for cracks (dye penetrant if available).","Re-gauge the 250 mm bore.","Gate W3: log the tests, write the punch list."])

# ---------------- P: pipes ----------------
job("P01","P","H","Saw 56 pipe pin blocks", hrs=4, ppl=1, dep=["R04","S05"],
    steps=["2-1/2 in square A36 bar (BOM-230) to 2.50 in long, 56 pieces (14 pipes x 4). Deburr, grind bright."])
job("P02","P","H","Drill the 28 front (clearance) blocks Ø1.3125", hrs=5, ppl=1, dep=["P01","S09"],
    steps=["Mag drill or drill press, annular cutter. Hole 1.019 in from the inner face."])
job("P03","P","H","Make the 28 rear blocks' thread (match the socket-ring pick)", hrs=6, ppl=1, dep=["P01","S09"],
    steps=["The PJ-101 card says tap the rear pair 1-1/4-7. Sam picked nuts for the socket ring; check with Sam whether the pipes follow the same nut approach before drilling."],
    flag="Pipe rear blocks: tapped 1-1/4-7 or clearance + nut? Not decided for the pipes.")
job("P04","P","H","Build jig F8 (pin-block jig)", hrs=3, ppl=1, dep=["S10"],
    steps=["Plate with 2 pins at R 8.3125 in, 180 deg apart, locating on the pipe end."])
job("P05","P","H","Glue a 1/4 in MDF packer on each pipe joint (BOM-242)", hrs=2, ppl=1, dep=["T11"])
for i in range(1,15):
    job(f"P1{i:02d}","P","W",f"Pipe {i}: weld the 4 pin blocks", hrs=1.5, dep=["P02","P03","P04","T11"] if i==1 else [f"P1{i-1:02d}"],
        steps=["Jig F8 locates the blocks. 2 clearance blocks at the front end, 2 threaded blocks at the rear, at 3 and 9 o'clock. Add the end-face gap to the leg where over 1/16 in."],
        weld=[(f"Pipe {i}: 4 pin blocks to pipe bore","3/8 in fillet, all round (2 passes)","4 blocks")])


# ---------------- Dec 20, 2026: no-lathe redesign (Sam) ----------------
# Held jobs stay in the list with a reason; cancelled jobs count as satisfied for dependencies.
HOLD_BEARING = "On hold: the spindle and bearings are being redesigned with no lathe (Dec 20). New jobs will replace or change this one."
CANCEL_LATHE = "Cancelled: no lathe and no job shop (Dec 20)."
PAUSE = {}
for i in range(1, 21): PAUSE[f"B{i:02d}"] = HOLD_BEARING + " The centre hub ring becomes a laser-cut ring-stack bearing seat."
for i in range(1, 8): PAUSE[f"K{i:02d}"] = HOLD_BEARING + " CH-108 seal carrier and CH-109 rear cover change with the new bearing stack; don't order plates."
for k in ("C06", "C07", "C12", "C13"): PAUSE[k] = HOLD_BEARING + " CH-113 hub ID 5.06 in is smaller than the new 140 mm (5.51 in) shaft; hub rings are being resized (SCS batch 2 held)."
for i in range(5, 16): PAUSE[f"M{i:02d}"] = HOLD_BEARING + " Frame work after M04 waits for the new bearing layout."
for i in range(1, 18): PAUSE[f"A{i:02d}"] = HOLD_BEARING + " Bearing assembly steps follow the old tapered-bearing design."
for k in ("R06", "R21"): PAUSE[k] = HOLD_BEARING + " The hub ring pipe is replaced by the new bearing seat."
for k in ("R15", "R16", "R17", "R20", "R22"): PAUSE[k] = HOLD_BEARING + " Bulkhead box plate prep waits until the box (B jobs) is released."
CANCEL = {k: CANCEL_LATHE for k in ("J01", "J02", "J03", "J04", "J05", "J06", "R07", "R10", "R11")}
for k, why in (("Z01", "no 2 in pipe cut is needed"), ("Z03", "the skin blanks stay 35.5 in and lap over the ring"), ("Z06", "the laser ring is held by 10 skin screws and 2 runner screws, as in the frozen design")):
    CANCEL[k] = "Cancelled: Sam switched the front ring back to the 4 laser layers (Dec 21); " + why + "."
for k in ("R19", "U03", "U04"): CANCEL[k] = "Cancelled: Sam dropped the grate bars in front of the outtake pipe (Dec 20)."
# Re-wire the jobs that can start now without the held parts (Dec 20 split).
def rewire(id, dep, note):
    j = next(x for x in J if x["id"] == id); j["dep"] = dep; j["steps"].insert(0, "Dec 20 change: " + note)
rewire("F03", [], "make Disc B (socket ring) now. Disc A (hub ring) waits: the hub ring is replaced by the new bearing seat.")
rewire("C08", ["C05"], "the paddles go on before the hub stack, which is on hold for the bigger shaft.")
c09 = next(x for x in J if x["id"] == "C09")
c09["steps"].insert(0, "Dec 20 change: weld the paddles and gussets now, but leave the gap fill to the hub (up to Z 3.5) until the resized hub stack is on.")
ids = {j["id"] for j in J}
assert set(PAUSE) <= ids and set(CANCEL) <= ids, (set(PAUSE) | set(CANCEL)) - ids
for j in J:
    if j["id"] in CANCEL: j["cancel"] = CANCEL[j["id"]]
    elif j["id"] in PAUSE: j["paused"] = PAUSE[j["id"]]

json.dump(dict(phases=[dict(k=a,n=b,d=c) for a,b,c in PHASES], jobs=J), sys.stdout, indent=0)
