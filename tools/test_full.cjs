const h = require('./harness.cjs');
const { run, tap, shot, until, G, gs, poke, peek, peek16, saveWav } = h;
h.setRec(true); run(30); shot('01_title_pan_start');
run(150); shot('02_title_pan_mid');
until(() => h.peek16('_cam_y') === 0, 300); const kick0 = h.frame; shot('03a_title_roof');
for (const [k, n] of [[16, 'b_windup'], [24, 'c_kick'], [36, 'd_ball16'], [48, 'e_ball32'], [62, 'f_ball48'], [71, 'g_flash']]) { run(k - (h.frame - kick0)); shot('03' + n); }
run(30); shot('03_title_logo'); run(200); saveWav('title_music');
tap('START'); run(20); shot('04_title_press_start');
until(() => h.peek('_cam_y') === 0, 300); run(20);
tap('START'); run(20); shot('04b_title_menu');
tap('START'); until(() => gs() === G.SELECT, 200); run(30); shot('05_select');
for (let i = 0; i < 10; i++) tap('SELECT', 1, 4);
run(20); console.log('unlock flag', h.mem()[0x300]); shot('06_select_michelle_unlocked');
tap('A'); tap('RIGHT'); tap('A'); tap('DOWN'); tap('RIGHT'); tap('RIGHT'); tap('A');
run(120); shot('07_select_done');
tap('START');
h.setRec(true);
until(() => gs() === G.INTRO, 200); run(40); shot('08_intro_welcome');
until(() => gs() === G.PLAY, 600); saveWav('intro_voice');
run(30); shot('09_kickoff');
h.setRec(true); run(100, ['UP']); shot('10_play_dribble'); saveWav('game_music');
run(24, ['LEFT']); shot('10b_dribble_left'); run(24, ['RIGHT']); shot('10c_dribble_right'); run(16, ['DOWN']); shot('10d_dribble_down'); run(12, ['UP']); shot('10e_dribble_up');
run(30, ['UP', 'B']); shot('11_power_charge'); run(6, []); run(10); shot('12_power_shot');
for (let k = 0; k < 6; k++) { const d = ['UP', 'LEFT', 'RIGHT', 'DOWN'][k % 4]; run(40, [d]); tap(k % 2 ? 'A' : 'B'); }
shot('13_play_misc');
console.log('lag', peek16('_lagtotal'), 'of', peek16('_playframes'), 'score', peek('_score'), peek('_score') );
// fight
poke(0x302, 2); until(() => gs() === G.FIGHT, 30); run(30); shot('14_fight_gather');
for (let i = 0; i < 60; i++) { run(2, ['A']); run(2, ['B']); }
shot('15_fight_brawl');
until(() => false, 80, []); run(30); shot('16_fight_result');
run(60); shot('17_referee');
until(() => gs() === G.PLAY, 900); run(10); shot('18_penalty_box');
run(120); shot('19_play_after_fight');
// goal
poke(0x302, 3); until(() => gs() === G.GOAL, 30); run(52); shot('20a_goal_ball_incoming'); h.setRec(true);
run(16); shot('20b_goal_impact_rattle'); run(62); shot('20c_goal_team_runs_in'); run(70); shot('20_goal_scene'); saveWav('goal_jingle'); until(() => gs() === G.PLAY, 400); run(20); shot('21_kickoff_pause_after_goal');
// end first half
poke(0x302, 1); until(() => gs() === G.HALF, 400); run(80); shot('22_halftime');
tap('START'); until(() => gs() === G.PLAY, 400); run(60); shot('23_second_half');
console.log('score', h.mem()[h.labels['_score']], h.mem()[h.labels['_score'] + 1]);
poke(0x302, 4); until(() => gs() === G.SHOOT, 600); run(60); shot('24_shootout_banner');
until(() => peek('_hud_mode') === 1, 400); run(20); shot('25_shootout_aim');
let kicks = 0;
for (let i = 0; i < 40 && gs() === G.SHOOT; i++) {
  run(30, ['LEFT']); tap('B'); run(20); if (i === 0) shot('26_shootout_kick'); run(120);
}
until(() => gs() === G.VICTORY, 1500);
h.setRec(true);
run(60); shot('27_victory_run');
run(90); shot('28_victory_dive'); saveWav('victory_music');
until(() => false, 200); shot('29_winner_is_you');
run(60); saveWav('winner_voice');
run(60); shot('30_winner_final');
tap('START'); until(() => gs() === G.TITLE, 300); run(10); shot('31_back_to_title');
console.log('done frame', h.frame);
