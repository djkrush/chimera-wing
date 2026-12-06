# Playtest notes

Matt's notes on builds of the new game. Write anything here, in any form, under the build you played. A
session re-reads this file whole at the start of every round and answers each note in `docs/roadmap.md` or
`docs/decisions.md`.

Notes on the browser game from September and October 2026 are in `docs/designs/playtest-notes-2026-10.md`.

## How to add a note

1. Find the heading of the build you played: every new build adds its own below, newest first. The number is
   the one the game shows under PAUSE and at the foot of the STAGE LIST.
2. Write what you saw. Pressing F in the game flags that moment in the play journal, so "the F near the second
   boss" is enough for a session to find it.

## Notes

### Build 352D6F4, 2026-12-05 19:04

### Build 31ABF04, 2026-12-05 18:43

### Build 61BF57E, 2026-12-05 18:18

### Build E54B1F6, 2026-12-05 16:11

### Build A0F51D8, 2026-12-05 16:01

### Build 6C3486D, 2026-12-05 13:26

### Build 576F422, 2026-12-05 12:23

### Build 15E86C5, 2026-12-05 09:55

### Build F193A99, 2026-12-05 09:49

### Build 414C073, 2026-12-05 09:42

* Vulcan needs to slighlty cone from starting position to the end of the screen. No wider than the ship itself. Each shot shooting in a slightly different angle so it doesn't look uniform like a spread but effectively acts a very small horizontal ranged spread at rapid fire.
* When the player sees the boss ship fly underneath it currently flies left to right. It should fly from below to top because then the player catches up to it and it comes from the top.

(Given in chat, 2026-12-05.)

Claude, 2026-12-05:
- Vulcan: done. Each shot leaves at a random angle up to four degrees either side of straight, so the stream
  opens to about 27 pixels at the top of the screen; your ship is 33 wide. The sway is gone.
- The boss far below: done. It comes up from under the foot of the screen and leaves over the top, bow first,
  down the middle. It crossed left to right before.


### Build 087AD30, 2026-12-05 09:38

### Build 4D8B900, 2026-12-05 09:14

* There was only one red enemy wave that allowed me to get a shield upgrade. There should be two. One in the middle and one before the boss.
* When hitting one of the enemies that is slow and takes a lot of hits and shoots blue straight ahead the effect when the enemy got hit was a white square that looked like a hit box detector placeholder and not a damage indicator. Now that I check again it looks like all enemies have this problem. There either needs to be a different animation besides a small square or the square should be removed.
* You were right about the vulcan cannot blender graphic. It does look like shooting crosses. It should just be tiny circles that slightly wave left and right.
* The battleoid shotgun is useless. Since it has a short range it should hit hard. Change the blender effect and shotgun animation so it shoots four shots in a spread formation and the bullet is a larger ball (slightly bigger than the enemy shots).

Claude, 2026-12-05:
- Second red wave: my mistake. I had added it, but it came in from the left edge flying a path turned to the
  left, so it left the screen at once and you never saw it. It now comes in from the right at 2:22. The bot
  meets it and shoots all five down.
- The white square: removed everywhere. An enemy that takes a hit and lives now flashes white for four ticks,
  the same flash the boss's guns and bridge have. The grey square where a shot stopped on a shielded part is
  gone as well.
- Vulcan: now a round shot 5 pixels across that sways a pixel and a half left and right. On a page for you.
- Shotgun: four balls 9 pixels across in a fan, 8 damage each (was eight pellets of 3). A full volley is 32;
  the laser's beam is 24. Same short range. On the same page.

### Build 08DDFA5, 2026-12-05 09:11

* The buttons work now but the animations going from F->G->B->F and different than going F->B->G->F. The later should simply play the former animation in reverse.

(Given in chat, 2026-12-05.)

Claude, 2026-12-05: done. The game had in-between frames only for the forward changes, and going back fell to
the plain squash it uses when a change has no frames. Each change back now plays its forward frames in reverse.


### Build 7BA1B26, 2026-12-05 09:07

* L button behaves like R button should behave and R button doesn't do anything.

(Given in chat, 2026-12-05.)

Claude, 2026-12-05: your pad reports its L as the right shoulder button and its R as the right trigger, which is
an axis and not a button. The Last Shogunate's pad file had recorded exactly that on 2026-10-12; I had not read
it. Your pad's layout here now carries both, and a layout can name an axis.


### Build 481C97E, 2026-12-05 08:57
* There should be two more turrets opposite the bridge on the right side in the same vertical locations as the ones on the left side.
* The patrol should have two opporunities to get a shield upgrade. One in the middle and one before the boss.
* Instead of pressing SELECT to change forms make L button change from F->B->G->F and R button change from F->G->B->F

Claude, 2026-12-05:
- Turrets: done. Two more guns on the right of the spine, level with the two on the left: eleven guns and the
  bridge.
- Shields: done. A second red squadron comes in at 2:22, just before the last waves and the boss; destroy all
  five and it drops a shield, as the first does at 0:58. The first was left at its approved time, which is two
  fifths of the way through, not the exact middle; say if it should move. Your rule stands: a shield item gives
  back one lost shield and never takes you above what you took off with.
- L and R: done. R goes Fighter, Guardian, Battloid; L goes Fighter, Battloid, Guardian. Select now does nothing.
  On the keyboard, S is R and A is L (C still works as R). Your pad's saved layout has no entry for its
  shoulder buttons, so I used the standard ones; if L or R does nothing on your pad, tell me and I will add them.

### Build 86552DD, 2026-12-05 08:52

### Build 25575F8, 2026-12-05 08:49

* The boss didn't export and there should be music when fighting the boss

(Given in chat, 2026-12-05.)

Claude, 2026-12-05: the journal shows the flight after this build was made was PROVING: BOSS on the stage list:
my block-drawn test boss, which holds still and has no art and no music. The real boss is BOSS: METHYL PICKET
(`Top-Down Boss.cmd`), and it plays the stage's song. This is the second time that list entry has passed for
the boss, so the fault is the list's, not yours: a build's stage list no longer shows the three PROVING stages.


### Build B84BD5E, 2026-12-05 08:41

* The guns on the far left and right of this picture are wrong because you can see the original guns underneat and they don't move and cannot be shot. Try and move the gun placement for these up so it covers the turret of the original guns and then erase any cannon barrels that stick out from the original.
* Remove the boss health meter.
* Remove the weapon change notification on the hud when switching forms.

(Given in chat, 2026-12-05. No picture came with the message.)

Claude, 2026-12-05:
- Side guns: done, as I read it without the picture: the two guns on the side sponsons. Each now sits over the
  turret RD Pro painted (it covers about 95% of it), and the painted barrels that stuck out past the hull's edge
  are erased from the hull's picture. The painted turrets were 7 pixels toward the bow from where my guns sat, so
  the guns moved that way, which is down the picture as the hull first comes in, not up.
- Boss health meter: removed. The boss's name still shows as it arrives, and PASS 2 as you come about.
- Weapon notice: removed, at a change of form and at the start of a stage.


### Build 9F095FD, 2026-12-05 01:49

### Build CBC20B7, 2026-12-05 01:43

### Build BE114C9, 2026-12-05 01:35

### Build 9AD0CBC, 2026-12-05 01:24

* The bridge of the ships should be able to be hit before all the guns. Also there are guns drawn from RD Pro that need to have Blender guns put on top of them or else we need to switch to a hull design that allows blender guns and enhancements to fit easier.
* The battleoid laser is supposed to be very strong which is why it charges and shoots so slowly. The gun turrets on the first boss should die with one laser blast, two twin lasers, and three spreads.

Claude, 2026-12-05:
- Bridge: done. It can be hit from the start; it no longer waits for the guns.
- Painted guns: done on this hull. There are now nine Blender guns, each over a turret RD Pro painted, and the
  bridge. Two of the nine are on the left of the spine only, because RD Pro painted them on one side. If the
  hull still does not suit, say so on the page and I will look for another.
- Gun strength: done. A gun has 8 where it had 30: one beam (24), two twin volleys (4 each), or three spread
  volleys when all three shots land (3 each). I widened the guns' hit boxes so a close spread can land all
  three. The bot now beats the boss on its first pass in about 15 to 22 seconds, so it may be too easy; the
  bridge still has 120.

### Build 92C6EF3, 2026-12-05 01:12

* The laser charge effect should be at the front of the gun. Also the laser shouldn't automatically charge. The player needs to hit the attack button and then it charges and then attacks.
* When the bridge of the ship is hit there is no indication that it is taking damage other than the HUD health bar of the boss. It should make a sound and have an effect to let the player know they hit something. Verify the gun turrets also have an effect when they are hit. The effect should be something simple like a flash.
* The engine exhaust flames still are two narrow when they start. They need to cover the area of the ship engine that is making that power when it is first seen in space.
  (Claude, 2026-12-05: done. Each flame is now as wide as its nozzle where it leaves it and narrows astern.)

(Given in chat, 2026-12-05.)

Claude, 2026-12-05:
- Laser: done. Nothing charges until you press fire. A press starts the charge; half a second later the beam
  fires by itself, held or not. Holding fire gives a beam every half second. The glow is now at the front of the
  gun in the Battloid's right hand.
- Hits on the boss: done. A gun or the bridge that takes a hit flashes white for four ticks and plays the boss-hit
  sound you chose on 2026-12-03, which was installed but had never been wired to anything. Before this a hit drew
  only a small spark and the ordinary hit sound. Guns and bridge use the same code, tested for both.


### Build 0442071, 2026-12-05 01:04

### Build 16CDD4A, 2026-12-05 00:44

### Build 0438ADD, 2026-12-05 00:30

### Build CA4DC90, 2026-12-04 23:46

* The laser is better but the player shouldn't have to hold down the attack button to charge. Also when the player does hold down the attack button it should rapid fire like all weapons and it should charge and shoot every 0.5 seconds.
* Is there any way to speed up the tests? The Last Shogunate project put a lot of time into making the tests fast to reduce the feedback loop from game changes and myself.
* I want to change something fundamental. Each mission should end in a boss fight. Each planet then only needs two missions to conquer it. One should always be in space and the other on the planet. This should work for top-down like 1943 and this should work in side-view like UN Squadron. The player does not land back on the carrier until the boss is defeated. This means each mission should be longer (4-5 mins) but there will be less of them so the overall game time will decrease. The pre-mission briefing should detail the types of enemies the player is up against and also information about the boss.
* Volume levels for Music 10 and Sound 2 are how I like it. This means that needs to be more headway for Music so the current 10 setting is more like 7 and less headway for the sound setting so the current 2 setting is more like 6.

Claude, 2026-12-05:
- Laser: done. It charges by itself in half a second and waits. A tap releases the beam; holding fire releases
  one every half second. Taking the Battloid form starts the charge from nothing, so the first beam comes half a
  second after the change.
- Tests: done. Everything but the bot tests ran in 231 seconds and now runs in 21. One test rendered every song
  on every run; it now does that only when a song or the sound tool has changed.
- Two missions a planet, each ending in a boss: written into the design and the rules. Two things are yours to
  decide before I re-plan the later phases: what becomes of the ring and behind-the-ship modes (they were the
  two missions without a boss), and whether ORBIT PATROL, now about three and a half minutes with its boss, is
  lengthened to 4 to 5 now.
- Volume: done. Your MUSIC 10 is now 7 and your SOUND 2 is now 6, and the game starts there. Your saved
  levels were on the old scale and are reset to 7 and 6.

### Build E584607, 2026-12-04 22:59

* The start menu (pause) should include a music volume and game volume adjuster like in The Last Shogunate.
* In patrol mode there is too much time between waves. Enemies should almost always be dropping in to fight. It should be almost constant.
* When the battleoid laser weapon hits the enemies don't seem to react. Also it should be very powerful but not shoot fast. It should kill the bigger enemies that usually take multiple hits in one or two hits. Also it should be a laser beam that is much longer and the sound effect when it shoots should be like a charge up and then release. Like the battleoid is charging the laser and then releases it. The batteloid can have a small effect on the right gun of the batteloid to show his gun charging while it waits to release. Once released the player can start the warmup and release process again.
* When trying the boss the renders on the ship didn't work. Everything looks like a placeholder. Make sure you imported everything into GoDot. This was a common mistake when making The Last Shogunate. Also the boss didn't let me fly over and then return the opposite way. When the ship turns around to go at the boss again it should have an animation of the form it is using flipping around to face the boss again.

Claude, 2026-12-04:
- Volume: done. The PAUSE panel has MUSIC and SOUND lines, 0 to 10; left and right change the picked one, and
  the choice is kept between runs. I did not open The Last Shogunate to copy its layout; say if it should match.
- Waves: done. 26 groups of fighters now come in the gaps, one about every 3.5 seconds; the waves you approved
  keep their times. 126 enemies in the stage, was 55.
- Laser: now a charge laser. Hold fire two thirds of a second and it releases one beam 80 pixels long that goes
  through everything and does 24 (fighters, bombers, snipers and gunships die to one; the heavy to two). A glow
  grows on the right gun while it charges. The beam's picture and the charging and release sounds are on pages
  for you; until you choose, charging is silent.
- The boss as placeholders: your journal shows that flight was PROVING: BOSS on the stage list, which is my block
  test boss that holds still, not ORBIT PATROL's boss. I checked the exported build itself and it draws the real
  hull, guns and bridge. `Top-Down Boss.cmd` now starts at the real boss so you need not fly the stage to see it.
- Flying back: done as you chose on the page. At the hull's end your ship comes about with its form's own flip,
  then flies back down the screen over the hull; again at the other end.

### Build 6FDC96E, 2026-12-04 22:23

### Build 3F732DC, 2026-12-04 22:00

### Build 8B82FFC, 2026-12-04 21:31

### Build 1139CA9, 2026-12-04 20:40

* Enemies should animate when turning
* Use blender to create the shot animation for the weapons and specials. The current animation looks like it is drawn by the game pixel by pixel and it makes the twin gun and laser the same width line. They should have more detail.

Claude, 2026-12-04:
- Turning: agreed. Each enemy gets banking frames by Blender, like the ship's, and the game shows them as a plane
  moves across. They come to you moving, on the enemies' page.
- Shots: agreed, and you are right about why: every shot is still a block drawn by code. Each gun's shot and the
  bomb are being made in Blender, each with its own shape, and come to you moving on a page.

### Build A2943FE, 2026-12-04 11:26

* When an enemy dies it shows a red square. It should be an explosion animation.
* I don't like the battleoid graphic. The ships look very cool and modern but the battleoid looks cartoonish, childish and silly.

Claude, 2026-12-04:
- Explosion: agreed, and it is art, so takes of an explosion animation come to you moving on an approval page; the
  block stays only until you pick one.
- Battloid: recorded as turned down (docs/decisions.md). The Fighter and Guardian stay. A new Battloid, drawn to
  look like the same hard-edged machine as the other two, comes to you on a page.

### Build 98FB9DE, 2026-12-04 10:43

### Build 40C13CD, 2026-12-04 09:54

### Build 1B680DD, 2026-12-04 06:29

* I don't like the gun pod. Try the vulcan instead.
* The spread shot is too weak.
* The shotgun is too weak.

### Build 0B56BB6, 2026-12-04 06:05

* There shouldn't be tanks in space because or top-down views because they cannot be shot-down with the fighter.
* The spread shot and laser seemed to go through one of the stronger enemies and then they died. Enemies need a sound and visual indicator when they get hit so the player knows they are making progress to defeating them
* When the player changes forms it should animate from the original form to the new form
