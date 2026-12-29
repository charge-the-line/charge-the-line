# Charge the Line — changelog

Pump panel simulator for Engine 10-2. Plain-language history, newest first. Practice, not certification.

## 2.28.0 — December 29, 2026 — Build my setup, calmer
Max, after testing: "it is a lot, in your face. A little overwhelming." Same tool, same numbers, a quieter screen.
- **A calmer look.** The tool now wears the app's own soft look: dark cards with thin edges, rounded corners, sentence case, and one yellow button per screen. A selected chip is tinted and outlined, not a solid block.
- **The bold look is still there for the sun.** Set Contrast to Daylight (or High) in Settings and the tool turns white on black with thick edges and capitals, as before. The setup screen says where that switch is.
- **The setup screen shows the setup.** The water path, then three rows: Conditions, Start from a preset, Save or open a setup. Presets, conditions, saving and My rigs each open a short screen of their own. Ten buttons where there were twenty-seven.
- **More options.** Each line, hose and rig shows what is usually changed (hose, length, nozzle) and folds the rest (floor, grade, two lines, the aerial's waterway, a rig's appliance figures, Customize) behind "+ More options". A screen opens unfolded when one of those is in use, so nothing set is hidden.
- **Simpler readings.** Your three numbers, then each line with its pressure, its flow and one instruction ("Gate this line down to 80", "This line sets the pump"). Each other rig is one card. The sums moved to How figured, one tap away.
- **One thing per screen.** The supply hose, a reading from the gauge, and adding a rig each have their own short screen. A reading can be set from the readings as well as from the water supply.
- Every control is still at least 56 px, nothing is typed, every number is still labeled an estimate, and the framing line is on the setup, the readings and How figured.

## 2.27.0 — December 29, 2026 — Build my setup, easier to find and to use
- **Easier to find.** The Build my setup card sits right under the readiness card with its own look and a Field tool tag. The Preconnect home page has a Field tool card that opens it in one tap.
- **The main button stays in reach.** What should I see?, Done, Back, Change setup and How figured are pinned to the bottom of the screen on every screen of the tool, so they never have to be scrolled to.
- **Clearer cards.** The build screen opens with one line that says what to do. Every card carries an arrow. The hose between two rigs is a button that opens that hose.
- **Units beside every number** on the readings: 145 psi · 815 gpm.
- **Your work is protected.** A preset or a saved setup no longer replaces a setup you built by hand without a second tap, and removing a line, a rig or a preconnect takes two taps.
- Saving, saved setups and My rigs sit together at the end of the build screen; saved setups also show at the top once you have one.
- **More apparatus to pick from.** Beside Engine 10-2 and the generic engine: a 1,500 gpm engine, a 2,000 gpm engine, a tanker, a quint and a mini pumper; and for aerials a 75 ft ladder, a 100 ft ladder and a 100 ft tower. They carry typical figures, marked to confirm, and no maker's name.
- **Customize.** One tap copies the rig or aerial you picked into My rigs and opens it, so you change a few figures instead of starting from a blank. My rigs also offers "Or start from a typical rig".

## 2.26.0 — December 29, 2026 — Build my setup, part two
- **More than one rig.** A setup is now a line of up to four rigs from the water to the fire. Add a rig upstream or downstream, set the hose between them, and mark which one is yours. The readings show your panel first, then every other rig's.
- **Being fed and feeding.** A rig that is fed by another wants 50 psi at its intake by default (marked to confirm, adjustable per rig, never under 20). The rig upstream pumps the hose loss, the grade and that intake.
- **The aerial.** Add an aerial as a line: the tip, how high it is (a height, or the extension and the angle), a piped waterway or a ladder pipe, the hose to its inlet, and who pumps the tip, you or the aerial's own pump.
- **Supply another engine** as a quick line when you only need your own number.
- **A reading from the gauge.** While flowing, set the intake you read and the hydrant range collapses to that hydrant, with how much more it has to give. Two supply lines, or a second hydrant on another main, are one tap.
- **My rigs.** Save your own engines and aerials: pump rating, tank, fog pressure, preconnects, appliance figures, the intake it wants, an aerial's waterway loss and limits. Named from a type and a number pad, so nothing is typed.
- **Saved setups.** Keep up to twelve setups on the phone and reopen them in one tap. They ride along in the hub's backup.
- Below freezing, each rig has its own "water kept moving" setting, and what a rig upstream keeps moving is counted in what the hydrant has to give.
- Still to come: "Something's off" (after the operators' review of its table) and running your setup in the simulator.

## 2.25.0 — December 29, 2026 — Build my setup, part one
- A new field tool on the home list: **Build my setup**. Build the setup in front of you with taps only (hydrant, draft or tank; supply hose; your rig; handlines, a deck gun, a ground monitor, wyed lines, a sprinkler FDC, a standpipe), starting from a preset.
- **What should I see?** shows the expected intake, pump pressure and flow, each line's pressure with the sum behind it, which lines to gate down, and how hard the pump is working. A hydrant's intake is a range until you set the static pressure you read.
- Conditions, one tap each: Below 32°F (with the water you keep moving counted in the numbers, and the cold-weather reminders marked per department SOP), Hot day, Wind.
- **How figured** lists every formula and coefficient so a pump operator can check them.
- It is a tool, not a scored activity: nothing is recorded, and Charge the Line still counts 20. An aid for a trained operator, never a substitute for your gauges, your SOPs or your officer.
- Still to come: rig-to-rig chains and aerials, "Something's off", and running your setup in the simulator.

## 2.24.1 — October 18, 2026 — preconnect.org
- Preconnect lives at https://preconnect.org, and this module at https://preconnect.org/charge-the-line/. Nothing in the app names a host: links stay relative, and the install settings (start, scope and id) are relative, so the offline copy, deep links and the new version notice work the same at the new address.

## 2.24.0 — October 18, 2026
- One Pump math drill (eight multiple-choice questions: four pump-pressure problems, four tank-time problems) replaces the typing drill and Tank time, so Charge the Line counts 20 activities like every other module.
- Saved runs of Tank time and the old Pump math merge into one Pump math record; the best score is kept. The old Tank time link opens Pump math.

## 2.23.2 — October 11, 2026
- The foam proportioner's and the eductor's percentage chips are finger-sized (the 1% chips were 42 px wide).

## 2.23.1 — October 11, 2026
- Found by the every-activity gate: the governor can reach 400 psi on the First Interstate two-stage pumper, so its 315–345 psi standpipe band is reachable with the buttons (it was capped at 300).

## 2.23.0 — October 11, 2026 — tester release
- Every activity (the lesson, five drills, Pump math and all fourteen scenarios) is played to the end with real taps at 390 px before a release.
- CHANGELOG added; the post-pilot backlog recorded in CLAUDE.md.

## 2.22.0 — October 10, 2026
- A decision card's options and the result row ignore taps for about half a second after they appear, so a finger still moving from the last tap cannot answer by accident.
- A check keeps every button that refuses an action down to physical prerequisites (no tanker to connect, no water to bleed, and so on).

## 2.21.0 to 2.21.2 — October 10, 2026 — one voice
- Start on the briefing, Stop and go back on the panel, Again · Home · Next on every result, ◂ Preconnect · Feedback under every result, About with the version line.
- The EV fire's tanker wait fast-forwards once tankers are requested.
- Links open a scenario, the lesson or Pump math directly (for the hub's Continue).
- "New version available — tap to reload" when a new offline copy takes over.

## 2.19.1 to 2.20.0 — October 10, 2026 — final sweep
- A sticky status strip under the header shows the current step and the crew's last line while a scenario runs.
- The governor's buttons are two rows, all finger-sized; gauge labels 13 px; the text floor everywhere.
- Pump math counts as the 21st activity (a set of five or more typed answers).
- The gauges draw once and only the needle moves; the loop rests at the menu.
- The offline helper loads the page and the shared core network-first, then the saved copy.
- A readiness card and the standard home layout shared with every module.

## 2.15.0 to 2.19.0 — October 8, 2026 — five additions
- Tank time drill; EV fire on a county road; Defensive commercial fire, going big; Fill site at a dry hydrant; Real Save: One Meridian Plaza, Philadelphia, 1991.

## 2.6.0 to 2.14.1 — October 3, 2026
- Shared core, Debrief 2.0, the Station look, the pump lesson and quick drills, layouts and instructor mode, sound and haptics, Drill Night, the daily drill link, Daylight contrast and landscape.
