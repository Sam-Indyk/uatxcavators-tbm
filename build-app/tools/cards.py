"""Part-card text for data/parts.json, kept in step with Rev I (Dec 21, 2026).

    python3 tools/cards.py        # writes the cards below into data/parts.json

import_fusion.py calls update_cards() too, so a new mesh import keeps this text.
CARDS overrides fields of a card, or creates it when it does not exist. GONE cards stay for reference.
"""
import json
from pathlib import Path

S, H, B, W = "Spindle cartridge", "Cutterhead", "Bulkhead box", "Seals and covers"
B1, B2 = "Received Dec 18 (batch 1)", "Here since Dec 28 (batch 2), not counted yet"
SCS1, SCS2 = "BOM-233 (SendCutSend batch 1)", "BOM-349 (SendCutSend batch 2)"
SPEEDY = "Here since Dec 30, not counted yet"
CIERRA = "Here since Dec 23"

def seat(name, qty, what, stock, work, joins, grp=S):
    return dict(name=name, grp=grp, qty=qty, what=what, stock=stock, bom=SCS2, supplier="SendCutSend", make="Laser cut.",
                work=work, joins=joins, status=B2, pending=False)

CARDS = {
    # bulkhead box
    'SH-103': dict(what="Front wall of the bulkhead box, facing the muck chamber. The front bearing seat rings bolt to it.",
        stock="1/2 in A36 plate, laser cut with all holes (Ø252 mm bore, 12 seat holes on Ø280 mm, stub holes)",
        work="Tap the 12 seat holes 3/8-16. No machining.",
        joins="Welded: struts SH-119 3/16 in all round; bulkhead pipe SH-131 1/4 in on its outside; ribs SH-116 both sides, 1/4 in + the gap (about 0.40 in, provisional); stubs seal-welded (outtake 3/16, others 1/8). Bolted: FS and FR seat rings (12 x 3/8-16 x 2-1/4).",
        weldTo=['SH-119', 'SEAT-BOX', 'SH-116', 'SH-109', 'SH-122', 'SH-113', 'SH-124'], status=B1),
    'SH-112': dict(what="Rear wall of the bulkhead box. The thrust disc pushes on it through a shim ring, so it takes the full thrust.",
        stock="1/2 in A36 plate, laser cut (Ø220 mm bore)",
        work="No new holes. The 8 old 1/4-20 cover holes are unused. Goes down first on the weld table (F1).",
        joins="Welded: thrust plug BX-T2 in the bore; struts SH-119 3/16 all round; bulkhead pipe SH-131 full penetration + 1/4 outside + 3/16 inside; ribs SH-116 1/4 both sides; stubs seal-welded; rear seat stack RS 3/8 in outside (1/2 in beside the pipe notch).",
        weldTo=['SH-119', 'SEAT-REAR', 'BOX-SLEEVE', 'THRUST-PLUG', 'SH-116', 'SH-109', 'SH-122', 'SH-113', 'SH-124'], status=B1),
    'SH-119': dict(status=SPEEDY),
    'SH-116': dict(what="Two 1/2 in plates side by side on each tube line, tying the bulkhead pipe to both plates.",
        joins="Welded to the bulkhead pipe and both plates 1/4 in both sides, full length, in opposite pairs. At the front plate add the gap: about 0.40 in, provisional.",
        weldTo=['BOX-SLEEVE', 'SEAT-BOX', 'SH-103', 'SH-112'], status=B1),
    'SH-113': dict(what="Carry conditioning water through the bulkhead at 270°, 315°, 45° and 90°. Fan spray tips screw into the upper two, drilled hex plugs that sweep the outtake into the lower two.",
        stock="1/2 NPT x 8 in Sch 80 black nipple, cut to 7-1/4 in", bom="BOM-368 (stubs), BOM-144 (fan tips), BOM-369 (plugs)", supplier="Zoro",
        make="Cut one threaded end off (R33).", work="Front end drilled 37/64 x 3/4 deep and tapped 3/8 NPT. The rear end keeps its 1/2 NPT thread for the hose.",
        joins="Front end 1/8 in proud of the bulkhead face. Seal-welded 1/8 in all round at both plates; front weld not ground.", status="Not bought, waiting on Sam's OK"),
    'SH-109': dict(what="3 in muck outlet at 6 o'clock through both bulkhead plates, with an intake-jet lateral.",
        stock="3 NPS Sch 40 pipe, cut in the lab from the long length; lateral from a 1/2 NPT Sch 80 nipple", bom="BOM-005, BOM-368", supplier="Texas Iron & Metal / Zoro",
        work="Sub-weld first: drill the 11/64 in jet hole at 45°, then cope the lateral over it. Its outer end keeps the nipple's 1/2 NPT thread for the street elbow. No grate bars (dropped Dec 20).",
        joins="Lateral seal-welded 1/8 all round. Through both plates, seal-welded 3/16 in.", make="Cut 10-1/4 in long in the lab (R32), trimmed to 10.07 in at fit-up.", status="Long pipe on hand, not cut yet"),
    'SH-124': dict(bom="BOM-359", supplier="Hardware store / McMaster-Carr", status="Not bought"),
    'BRE-DUCK': dict(what="Rubber one-way valve inside the breather: lets air into the chamber while the vacuum runs, keeps slurry out of the drive bay.",
        work="Slip it into SH-122 from the drive bay with the bill pointing toward the muck chamber. The valve's flow arrow points toward the chamber."),
    'SH-122': dict(what="2 in breather at 12 o'clock: lets air from the drive bay into the top of the muck chamber. Holds the duckbill valve; its rear end stays open.",
        work="Plain pipe: no hole and no fitting (flush port dropped Dec 22). Duckbill slips in at assembly.", weldTo=['SH-103', 'SH-112']),
    # thrust box and frame
    'SH-117': dict(joins="Welded: struts SH-111 3/16 all round; bands SH-114 and gussets SH-106 5/16 (about 0.07 in gap); socket ring SH-118 1/4 on its OD; the 2 pin blocks 5/16 on the sides, 1/4 on the inner edge.", work="No new holes and no nuts inside: the bolts thread into the 2 pin blocks on the rear face.", status=B1),
    'SH-104': dict(status=B1, joins="Welded: struts SH-111 3/16; bands and gussets 5/16 (about 0.07 in gap); frame tubes SH-101 3/16 all round."),
    'SH-114': dict(status=B1, joins="Welded to both plates only, 5/16 in inside and outside. 3.00 in tall, so about 0.07 in of gap at each plate."),
    'SH-106': dict(status=B1, joins="Welded to both plates 5/16 in (about 0.07 in gap at each), and to the band face 3/16 in."), 'SH-105': dict(status=B1, work="Plasma the same Ø3.75 in hose notch at 6 o'clock in both rings (M01, M03). Set on spacers at their stations on F4."),
    'SH-120': dict(status=B1), 'SH-111': dict(status=SPEEDY), 'SH-101': dict(status=SPEEDY),
    'SH-118': dict(what="Short ring of jacking pipe on the rear plate that the first jacking pipe seats in; its 2 blocks take the pin bolts.",
        stock="NPS 20 Std pipe, 3.00 in as cut; 2 of the 2.5 in A36 cubes, full size",
        make="Cut by Cierra from the 22 ft jacking pipe, used as cut. Blocks arrive already sawn.",
        work="Drill 1-1/8 in and tap 1-1/4-7 right through each block, 1.23 in from the face that sits on the bore. Bolts: 1-1/4-7 x 5-1/2 (not the 8-1/2 in ones, their smooth part jams against the block). Centre the ring with the F3 disc.", status="Pipe: "+CIERRA[0].lower()+CIERRA[1:]+"; blocks here since Dec 30"),
    'SH-107': dict(stock="5 laser-cut A36 rings from SendCutSend batch 1: two 1/4 in and three 1/2 in (2.00 in thick in all, OD 19.88 in, holes 19.01, 19.01, 18.26, 17.51 and 16.76 in).", bom="BOM-233", supplier="SendCutSend (received)",
        make="Stack the 5 rings, biggest holes at the front, clamp and stitch-weld on the inside (Z02, Z10).",
        work="Inside steps form the cutting bevel; break the sharp front edge. 12 radial 1/4-20 taps at Z 1.75 (10 skin + 2 runner screws), drilled through the skin at fit-up.",
        joins="Skin laps over its OD (sealant bead) and is screwed into it with 10 screws; 2 runner screws.", weldTo=[], status=B1, notes=""),
    'SH-108': dict(joins="Bolted: 1/4-20 x 1/2 button head screws over washers. Runs the full 35.5 in from Z 0 and laps over the front ring OD (10 screws into the ring).",
        weldTo=[], status="Flat blanks received Dec 18; no rolling shop found yet"),
    # spindle
    'CH-106': dict(name="Spindle (140 mm chrome rod)", what="One-diameter rotating shaft: 140 mm induction-hardened chrome rod. No lathe work and no welding on it.",
        stock="140 mm chrome rod, 17 in long (the model shows 16.6 in)", bom="BOM-348", supplier="CRC Distribution", make="Bought cut to length.",
        work="Front: 12 x M10 x 1.5, 22 mm deep, drilled through the welded cutterhead as the guide. Rear: 8 x 1/2-13 on a 4.0 in circle for the coupling hub.",
        joins="Cutterhead bolts to the front end. Bearings and hub slip on with Loctite 641.", status="Ordered Dec 21; no ship date yet (sales tax question open)", pending=False),
    'KOYO-23228': dict(name="Radial bearings Koyo 23228 (donated)", grp=S, qty=2, what="Spherical roller bearings, 140 x 250 x 88 mm. The front one is clamped by the front retainer, the rear one floats.",
        stock="Koyo 23228, donated by JTEKT", bom="BOM-021", supplier="Koyo (sponsor)", make="On hand.", work="Slip fit on the rod with Loctite 641; outer rings in the laser seat rings (660 on the front one only).",
        joins="Inner ring on CH-106, outer ring in the FS rings and bulkhead pipe (front) or the RS rings (rear).", status="Received"),
    'KOYO-29328': dict(name="Thrust bearing Koyo 29328N (donated)", grp=S, qty=1, what="Spherical roller thrust bearing, 140 x 240 x 60 mm. Carries the cutterhead thrust into the box.",
        stock="Koyo 29328N, donated by JTEKT", bom="BOM-347", supplier="Koyo (sponsor)", make="On hand, with 1 spare.", work="Inner ring against the backing ring BR, outer ring on the thrust disc BX-T1.",
        joins="Between BR and BX-T1.", status="Received"),
    'SP-BR': seat("Backing ring BR", 1, "Ring between the front bearing and the thrust bearing.", "1/4 in A36, 190 x 140.5 mm", "None; arrives deburred.", "Slips on the rod behind the front bearing."),
    'SEAT-FRONT': seat("Front seat rings FS (3 layers)", 3, "Ring stack that holds the front bearing's outer ring in front of the bulkhead.", "1/2 in A36, 250.15 mm bore, notch for the outtake pipe", "None; arrives deburred. Bolt on, no welding.", "Bolted to SH-103 under FR, 12 x 3/8-16 x 2-1/4."),
    'RETAINER-F': seat("Front retainer FR", 1, "Ring bolted over the front seat. Shims under it set the end play (0.004 to 0.008 in).", "1/4 in A36, 230 mm bore", "Drill and tap 6 holes 1/4-20 on a 9.70 in circle for the front seal cover. Fit shims at assembly.", "Bolted with the FS rings to SH-103. The front seal cover screws to its front face."),
    'SEAT-BOX': seat("Bulkhead pipe SH-131, bearing end", 1, "Front end of the shop-made bulkhead pipe. It holds the back half of the front bearing. The model still shows the 6 BX-A rings it replaces.", "Part of SH-131: bored 9.855 in, 1.520 in deep", "None before welding. After welding, dress the bore if the bearing is tight.", "1/4 in fillet to SH-103; the ribs weld to its outside."),
    'BOX-SLEEVE': dict(name="Bulkhead pipe SH-131 (shop-made)", grp=S, qty=1, what="Steel pipe between the two bulkhead plates, around the thrust bearing. It sets the distance between the plates. Replaces the lab-cut 10 in pipe and the 6 BX-A rings (Jan 1, 2027).",
        stock="Our own 10 NPS XH pipe (no mill certificate), measured first (R06)", bom="BOM-007", supplier="Outside shop (3 asked for quotes)", make="Shop faces it to 4.720 in, bores the front 1.520 in to 9.855 in and bevels the rear end 45 deg. Outside and the rest of the bore stay as they are.",
        work="Check size and bearing fit (R39), preheat to 200 F.", joins="To SH-112: full penetration + 1/4 in fillet outside + 3/16 in inside. To SH-103: 1/4 in fillet outside. Ribs 1/4 in.", weldTo=['SH-112', 'SH-103', 'SH-116'], status="Pipe on hand since Dec 17; shop quotes asked Jan 1, not ordered"),
    'THRUST-DISC': seat("Thrust disc BX-T1", 1, "Loose disc the thrust bearing's outer ring sits on.", "1/2 in A36, 9.70 in OD x 150 mm bore", "Grind a 3/16 in x 45 deg corner off the outer rear edge, must sit flat. Not welded.", "Sits on the shim ring (8.75 x 9.25 in, about 0.153 in thick with shim stock, provisional) on the rear plate."),
    'THRUST-PLUG': seat("Thrust plug BX-T2", 1, "Ring welded into the rear plate bore to stiffen it. The thrust goes past it, into the plate.", "1/2 in A36, 219.6 mm OD x 150 mm bore", "Set flush with the plate on both faces, weld before the box is closed.", "Groove weld 3/16 in deep on both faces, ground flush."),
    'SEAT-REAR': seat("Rear seat rings RS (7 layers)", 7, "Ring stack behind the box that holds the rear bearing's outer ring; the bearing floats in it.", "1/2 in A36, 250.15 mm bore, notch and flat for the outtake pipe", "On hold until Sam picks laser-cut or one-piece rings (R38). Then: bevel, weld into one stack, dress the bore to the bearing, tap 8 x 1/2-13 in the rear end.", "Welded: seam 1 1/4 in groove, seams 2-3 3/16 in, seams 4-6 3/16 in stitches; 3/8 in fillet to SH-112 (1/2 in beside the notch). RC2 and RC bolt to it."),
    'SEAL-LIP': seat("Rear seal lip ring RC2", 1, "Shoulder the rear lip seal is pressed against.", "1/4 in A36, 150 mm bore", "Drill the 8 holes to 17/32 in.", "Bolted between RS and RC, 8 x 1/2-13 x 1-3/4.", W),
    'SEAL-CAP': seat("Rear seal cap RC", 1, "Holds the rear lip seal.", "1/2 in A36, 170 mm bore", "Drill the 8 holes to 17/32 in. Press the seal in with Loctite on its OD.", "Bolted to the RS stack through RC2, 8 x 1/2-13 x 1-3/4.", W),
    'SEAL-140': dict(name="Rear lip seal 140 x 170 x 15", grp=W, qty=1, what="Keeps grease in and water out at the rear of the box.", stock="Nitrile lip seal with dust lip", bom="BOM-351", supplier="TBD",
        make="Purchased.", work="Press into RC.", joins="In RC, runs on the rod.", status="Not bought", pending=True),
    # cutterhead
    'CH-101': dict(name="Cutterhead bar", what="The rotating bar across the face that carries the cutters; bolts to the front end of the rod.",
        stock="3 x 1/2 in A36 laser layers (lam1 front, lam2, lam3 rear) = 1.5 in", bom="BOM-319", supplier="SendCutSend (batch 2)",
        make="Stack the 3 layers and weld the outside seams.", work="Tap the 4 wedge holes 1/2-13 (tap-drill holes are laser cut in lam1 and lam2). No angled drilling: the cutter screws go into nuts trapped behind the CH-115 plates.",
        joins="Bolted to the rod with 12 x M10 x 60 12.9. Welded: hub CH-113, paddles CH-102, gussets CH-114. Bolted: 2 cutter mount plates CH-115 (8 x 7/16-14 Gr 8).",
        weldTo=['CH-113', 'CH-102'], status=B2, pending=False),
    'CH-113': dict(name="Cutterhead hub (ring stack)", what="10 x 1/2 in laser rings, 6.60 in OD x 140.5 mm bore, welded into a hub that slips over the rod.",
        stock="1/2 in A36", bom="BOM-319", supplier="SendCutSend (batch 2)", make="Laser cut.", work="Line up on the shaft, clamp, take the shaft out, weld the seams, weld to the bar's rear face. Its rear end pushes on the front bearing's inner ring.",
        joins="Ring seams 3/16 in V groove, flush. To the bar: 1/4 in groove outside, 1/4 in fillet in front. Paddles and gussets weld to its side.", weldTo=['CH-101', 'CH-102'], status=B2, pending=False),
    'CH-102': dict(name="Paddles CH-102 (Daniel)", grp=H, qty=2, what="Two 1 in paddles (2 x 1/2 in plates each) behind the bar, braced by 4 gussets CH-114.",
        stock="1/2 in A36: 4 paddle plates", bom="BOM-319", supplier="SendCutSend (batch 2)", make="Laser cut.", work="Stitch each plate pair, weld to the bar and hub.",
        joins="1/4 in flush grooves to the bar and hub, before the gussets go on. 3/8 in fillet at the paddle tip.", weldTo=['CH-101', 'CH-113', 'CH-114'], status=B2, pending=False),
    'CH-103': dict(name="Cutter mount slices CH-103", what="Roof-shaped blocks that seat the cutters at 27°, welded to 2 bolt-on plates. A 1/2-13 nut is trapped behind each cutter.",
        stock="16 slices CH-103 (batch 1); 2 plates CH-115, 1/2 in (batch 2); 8 gap blocks CH-116 cut in the lab from 1/2 x 3/4 flat bar", bom="BOM-233, BOM-319, BOM-358",
        work="Weld slices and gap blocks to the plates in fixture F6, then bolt the plates to the bar with the nuts inside. Grind the bolt tails flush.",
        joins="Slices to CH-115: 3/16 in, 1.1 in long in each gap, plus the plate ends. Plates bolted to the bar with 8 x 7/16-14 x 2-1/2 Gr 8.", weldTo=[], status="Slices received; plates due about Dec 28; flat bar and hardware not bought",
        notes=""),
    'CH-110': dict(what="Pointed hard-steel blade at the centre of the face that cuts the core the cutters miss.",
        stock="Base: 1/2 in + 1/4 in A36 laser layers (batch 1) on a 1/2 in spacer CH-117 (batch 2). Blade: 1/2 in AR500", bom="BOM-233, BOM-319, BOM-320", supplier="SendCutSend",
        make="Blade: laser-cut AR500 blank, 7.5 x 2.285 in, with 3/16 in x 45° bevels ground by hand on both faces of the V edges.", work="Open the countersinks to Ø1.010. Preheat about 300 F, low-hydrogen practice. Hardface the edges after welding (BOM-029).",
        joins="Welded: blade to base 5/16 in both sides, full 7.5 in, end returns. Bolted to the bar: 4 x 1/2-13 x 2 FHCS.", weldTo=[], status="Base received; blade in the cart, not ordered"),
    'CH-114': dict(name="Gussets CH-114 (Daniel)", grp=H, qty=4, what="Triangle plates that brace the paddles against the bar and hub.", stock="1/2 in A36", bom="BOM-319", supplier="SendCutSend (batch 2)", make="Laser cut.",
        work="Fit after the paddles are welded.", joins="5/16 in flush groove to the bar, 1/4 in fillet to the paddle, 1/2 in fillet to the hub.", weldTo=['CH-101', 'CH-102', 'CH-113'], status=B2),
    'CH-115': dict(name="Cutter mount plates CH-115", grp=H, qty=2, what="Bolt-on plates that carry the cutter slices, with pockets for the trapped nuts.", stock="1/2 in A36", bom="BOM-319", supplier="SendCutSend (batch 2)", make="Laser cut.",
        work="Weld the slices and gap blocks on in fixture F6, then bolt to the bar with the nuts inside.", joins="Slices 3/16 in, 1.1 in long in each gap, plus the plate ends. Bolted to the bar: 8 x 7/16-14 x 2-1/2 Gr 8.", weldTo=['CH-103'], status=B2),
    'CH-116': dict(name="Cutter gap blocks CH-116", grp=H, qty=8, what="Small blocks between the slices, beside each cutter bolt.", stock="1/2 x 3/4 flat bar, 1.03 in long", bom="BOM-372", supplier="Zoro", make="Sawn in the lab.",
        work="Saw at 27°, slot in fixture F6.", joins="Welded in with the slices.", weldTo=['CH-103', 'CH-115'], status="Bar not bought"),
    'CH-117': dict(name="Wedge spacer CH-117", grp=H, qty=1, what="1/2 in plate under the centre wedge, level with the cutter mount plates.", stock="1/2 in A36", bom="BOM-319", supplier="SendCutSend (batch 2)", make="Laser cut.",
        work="None.", joins="Clamped between the wedge base and the bar by the 4 wedge screws.", status=B2),
    'NUT-CUT': dict(name="Trapped cutter nuts 1/2-13 heavy hex", grp="Fasteners & purchased", qty=8, what="Sit in pockets behind the CH-115 plates; the cutter screws run into them.", stock="1/2-13 heavy hex", bom="BOM-358", supplier="TBD", make="Purchased.",
        work="Drop into the pockets before the plates go on.", joins="Take the 1/2-13 x 2 cutter screws.", status="Not bought", pending=True),
    'BOLT-PLATE': dict(name="Plate bolts 7/16-14 x 2-1/2 Gr 8 + nuts", grp="Fasteners & purchased", qty=8, what="Hold the cutter mount plates on the bar.", stock="Grade 8 hex bolt and nut", bom="BOM-358", supplier="TBD", make="Purchased.",
        work="Grind the bolt tail flush with the nut after torquing.", joins="Through CH-115 and the bar.", status="Not bought", pending=True),
    # front seal and jet tips (Dec 22)
    'SEAL-COVER': dict(name="Front seal cover", grp=W, qty=1, what="Thin ring on the front retainer that keeps muck out of the front bearing. The V-ring lip runs on its front face.", stock="0.074 in steel, 10.20 in OD x 6.75 in bore, 6 holes; 6 button heads 1/4-20 cut to 3/8 in, 6 washers",
        bom="BOM-366 (cover), BOM-367 (sealant), BOM-037 (screws)", supplier="SendCutSend", make="Laser cut.", work="None. Keep it flat.", joins="Screwed to FR over a bead of RTV, after the end play is accepted.", status="Not bought", pending=True),
    'SEAL-VRING': dict(name="Front V-ring 170 VL", grp=W, qty=1, what="Rubber ring that turns with the hub and rubs on the seal cover. Keeps dirt out; not a pressure seal (10 psi at most).", stock="V-ring type 170 VL, nitrile, for a 165 to 175 mm shaft", bom="BOM-365", supplier="Zoro",
        make="Purchased, with 1 spare.", work="Fitted width 0.315 in.", joins="Stretched onto the hub CH-113, lip against the cover.", status="Not bought", pending=True),
    'JET-TIP': dict(name="Water jet tips", grp=W, qty=4, what="2 fan spray tips aimed at the face (45° and 315°) and 2 drilled plugs that sweep the outtake (90° and 270°).", stock="VeeJet H3/8U-5040 x2; 3/8 NPT hex plug x2, drilled 5/16 + 11/64", bom="BOM-144 (fan tips), BOM-369 (plugs)", supplier="Zoro",
        make="Fan tips purchased; plugs drilled in the lab (R33).", work="PTFE paste on the threads.", joins="Screwed into the 3/8 NPT front ends of the stubs SH-113.", status="Not bought", pending=True),
    'CUTTER': dict(joins="Bolted: 1/2-13 x 2 socket screw + F436 washer into the trapped nuts."),
    'BOLT-HEAD': dict(what="Clamp the cutterhead bar to the front end of the rod.", joins="Through the bar into the M10 taps in the rod."),
    'BOLT-CUT': dict(name="Cutter screws 1/2-13 x 2 + F436 washers", stock="Alloy socket head cap screw", bom="BOM-358, BOM-040", joins="Into the heavy hex nuts trapped behind the CH-115 plates.", status="Not bought", pending=True),
    'BOLT-WEDGE': dict(name="Wedge screws 1/2-13 x 2 FHCS", bom="BOM-358", status="Not bought (the 1-1/2 in ones on hand are too short)", pending=True),
    # drive
    'COUPLING': dict(name="Chain coupling 8020", what="Two sprocket hubs and a double chain that join the motor shaft to the rear end of the rod.", stock="Martin 8020, 2 hubs with 1-1/2 in bore + 8020 chain; spindle hub drilled 8 x 17/32 on a 4.0 in circle",
        joins="Spindle hub bolted to the rod face and dial-indicated; motor hub keyed on the motor shaft with Loctite 660 in the bore.", status="Released Dec 21; Sam buying (BOM-053, $680.64)"),
    'BOLT-HUB': dict(name="Hub bolts 1/2-13 x 2-3/4 Gr 8", grp="Fasteners & purchased", qty=8, what="Clamp the spindle-side coupling hub to the rear face of the rod.", stock="Socket head cap screw, Grade 8", bom="BOM-361", supplier="McMaster-Carr", make="Purchased.",
        work="The rod holes are tapped 1.25 in deep; with the head in the 0.55 in counterbore the screw goes about 0.68 in into the rod.", joins="Through the hub into the 8 x 1/2-13 taps in the rod.", status="Not bought", pending=True),
    'BOLT-MOUNT': dict(name="Motor and mount plate bolts 1/2-13 Gr 8", grp="Fasteners & purchased", qty=8, what="4 bolts hold the motor to the mount plate; 4 hold the plate to the brackets.", stock="Hex bolts 1/2-13 x 2-1/4 (motor) and x 1-1/2 (brackets), Grade 8, with nuts and a washer at each end", bom="BOM-361", supplier="McMaster-Carr", make="Purchased.",
        work="The bracket holes are 11/16 in, so the plate can be lined up with a dial indicator before tightening.", joins="Motor to plate, plate to brackets.", status="Not bought", pending=True),
    'MOUNT': dict(name="Motor mount plate and brackets", what="Round plate on 4 angle brackets welded to the frame tubes. The motor bolts to it.", stock="1/2 in A36 plate, 13.25 in diameter, with a muck hose notch at 6 o'clock and 5 water hose notches 1.4 in wide; 3 x 2 x 1/4 angle, 4 pieces 2 in long",
        bom="BOM-361", supplier="Lab / local", make="Lab plasma from an offcut.", work="Pilot hole 5.03 in. 11/16 in bracket holes, so the plate can be lined up with a dial indicator.", joins="Brackets welded to the tubes at 22.5°, 112.5°, 202.5° and 292.5°; plate and motor bolted.", status="Drawn Dec 22, not made"),
    'MOTOR': dict(notes="Drawn from the data-sheet sizes, ports at 12 o'clock."),
    'MUCK-HOSE': dict(name="Muck hose, 3 in", grp="Drive", qty=1, what="Carries the muck from the outtake stub to the rear. Only its path inside the shell is drawn.", stock="3 in hose, 3.5 in outside", bom="\u2014", supplier="TBD", make="Purchased.",
        work="Runs at 6 o'clock through the notches in both ring plates and the motor mount plate. Tight: about 0.02 in from the thrust ring and 0.04 in from the thrust box rear plate, 0.3 in from the motor, so route it carefully.", joins="Open: a 3 in ID hose will not slip over the 3.5 in OD outtake stub SH-109. It needs a hose shank or cam-lock fitting on the stub, or a 3-1/2 in ID hose. Drawn with gentle bends (about 14 in radius) and a band clamp.", status="Size set (3 in); this is the path only", pending=True),
    # water / conditioning manifold (Dec 22)
    'WATER-MAN': dict(name="Water manifold", grp="Drive", qty=1, what="Splits the one 1 in water + ACP hose (ACP is the soil conditioner) into 5 small hoses, one per jet.", stock="Hex aluminum block, 3/4 NPT in, 5 x 1/2 NPT out, McMaster 3490N112", bom="BOM-146, 406, 410", supplier="McMaster-Carr", make="Purchased.",
        work="Fit the barbs on the bench with PTFE paste.", joins="2 x 1/4-20 x 2-1/4 screws with lock nuts into its bracket, inlet to the rear.", status="Not bought, waiting on Sam's OK", pending=True),
    'WATER-BRKT': dict(name="Water manifold bracket", grp="Drive", qty=1, what="Holds the manifold behind the motor plate.", stock="3 in of 3 x 2 x 1/4 angle", bom="BOM-412", supplier="Lab", make="Saw and drill in the lab.",
        work="2 x \u00d89/32 holes 2.23 in apart, 2.33 in from the outside corner.", joins="3/16 fillet weld to the rear face of the second ring plate.", weldTo=["SH-105"], status="Not made", pending=True),
    'WATER-ELBOW': dict(name="45\u00b0 elbows, 1/2 NPT", grp="Drive", qty=5, what="Turn each hose toward the manifold. 4 on the nozzle stubs, 1 on the intake-jet side pipe.", stock="Iron elbow, 1/2 NPT female, McMaster 44605K123", bom="BOM-407", supplier="McMaster-Carr", make="Purchased.",
        work="PTFE paste. The intake-jet one goes on before the outtake pipe goes into the box (U07).", joins="Screwed onto the stubs.", status="Not bought, waiting on Sam's OK", pending=True),
    'WATER-HOSE': dict(name="Water hoses, barbs and clamps", grp="Drive", qty=5, what="5 rubber hoses from the manifold to the jets, and the 1 in supply hose from the rear. The supply hose is only drawn for the first part of its path.", stock="1/2 in ID x 13/16 OD rubber hose 7879N29; 1/2 in barbs 5350K82; 1 in hose 5796K11", bom="BOM-146, 408, 409, 411", supplier="McMaster-Carr, Zoro (clamps)", make="Purchased.",
        work="Cut 1 in long and trim to fit. No bend tighter than 3 in radius. Each hose lies in its notch in the motor plate.", joins="Clamped on barbs at both ends.", status="Not bought, waiting on Sam's OK", pending=True),
    # pipe jacking
    'PJ-101': dict(what="Pipe pushed in behind the machine one at a time. Each has 2 clearance blocks at the front and 2 threaded blocks at the rear.",
        stock="NPS 20 Std pipe A53 B, 18.00 in as cut by Cierra; 4 of the 2.5 in A36 cubes each, full size",
        work="Drill the front pair Ø1.3125, 1.23 in from the face that sits on the bore; drill 1-1/8 and tap the rear pair 1-1/4-7. Weld the 4 blocks inside with jig F8.", status="Pipe: "+CIERRA[0].lower()+CIERRA[1:]),
    'PJ-111': dict(name="Thrust ring plate", what="Plate the 4 cylinders push on; it pushes the last pipe. Open at the top so the hoses lift out.", stock="One solid 2.5 in A36 plate, about 213 lb",
        supplier="Burn or waterjet shop: not quoted", work="2 lift holes for a 2-leg sling. Finished ring about 305 lb.", status="Not ordered (DXF RevD ready)"),
    'PJ-112': dict(name="Spigot segments", qty=12, stock="1/4 in A36, 4 layers = 1 in (8 top, 4 bottom segments)", bom="BOM-360", supplier="SendCutSend (batch 2)", make="Laser cut.", joins="3/16 in fillet to the plate and 1/8 in V stitches between layers, inside edge only.", status=B2, pending=False),
    'PJ-113': dict(stock="2 slices of 2 in A36 per block, side by side along the pin (block is 3.29 in tall)", joins="3/8 in fillet to the plate on the 2 sides without ears, pins horizontal.", status="No supplier yet", notes="Drawn before the saddles were turned (Dec 21)."),
    'PJ-114': dict(stock="3/4 in plate, or 2 x 3/8 in layers", joins="5/16 in fillets to the block edges and to the plate.", status="No supplier yet", notes="Drawn before the saddles were turned (Dec 21)."),
    'CYL': dict(joins="Rod ends pinned in the saddles; cap ends pinned to the launch frame LF-200 brackets."),
}
GONE = ['SH-115', 'CH-107', 'CH-111', 'KOYO-CONE', 'KOYO-CUP', 'CH-108', 'CH-109', 'SEAL-5', 'ORING', 'SEAL-25', 'BOLT-CAR', 'BOLT-COV', 'CH-112']
REMOVED = ['BRE-COUP']  # dropped from the design, no card at all

def update_cards(parts):
    for k in REMOVED:
        parts.pop(k, None)
    for k, c in CARDS.items():
        parts.setdefault(k, dict(key=k, grp=S, qty=1, weldTo=[], status="", notes="", pending=False)).update(c)
    for k in GONE:
        if k in parts:
            parts[k].update(gone=True, status="Not used in Rev I", notes="Not in the Dec 20 no-lathe design (replaced). Kept for reference.")
    for c in parts.values():  # weld links only to parts that still exist
        c['weldTo'] = [w for w in c.get('weldTo', []) if w not in GONE or c.get('gone')]

if __name__ == '__main__':
    pj = Path(__file__).resolve().parent.parent / 'data/parts.json'
    P = json.loads(pj.read_text())
    update_cards(P['parts'])
    pj.write_text(json.dumps(P, separators=(',', ':')))
    print(len(CARDS), 'cards written')
