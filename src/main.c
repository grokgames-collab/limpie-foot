/* LIMPIE FOOT - 3 on 3 chain-link soccer for the NES (cc65) */
#include "lib.h"
#include "assets.h"

#define NE 9
#define GK0 6
#define GK1 7
#define REF 8
#define NONE 0xFF
#define HALF_SECS 180
#define TICK 50

enum { S_NORM, S_SLIDE, S_GETUP, S_FALL, S_KICK, S_PEN, S_HIDE, S_ESCORT, S_CELEB, S_OFF };
/* 2 vs 2: slots 2 and 5 are never on the field (S_OFF); the 3rd pick plays in goal (GK0/GK1) */
enum { D_DOWN, D_UP, D_LEFT, D_RIGHT };
enum { G_BOOT, G_TITLE, G_SELECT, G_INTRO, G_PLAY, G_GOAL, G_FIGHT, G_HALF, G_SHOOT, G_VICTORY };

const char* const names[7] = { "MIKE", "BRYAN", "NATE", "MARK", "JAIMIE", "CHRIS", "MICHELLE" };
const unsigned char cspeed[7] = { 15, 14, 16, 14, 15, 14, 17 };
const unsigned char cshot[7]  = { 4, 6, 3, 6, 4, 5, 8 };
const unsigned char csteal[7] = { 100, 92, 112, 88, 104, 96, 130 };
const unsigned char TEAM[NE] = { 0, 0, 0, 1, 1, 1, 0, 1, 2 };
const unsigned char lane_x[3] = { 128, 84, 172 };
const unsigned char kitcol[2] = { 0x16, 0x12 };
const char* const tname[2] = { "RED", "BLUE" };
const unsigned char slot_x[7] = { 32, 96, 160, 224, 64, 128, 192 };
const unsigned char slot_y[7] = { 88, 88, 88, 88, 168, 168, 168 };
const unsigned char jtab[32] = { 0,3,6,9,11,13,15,16,17,17,16,15,13,11,9,6,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0 };
const unsigned int pen_y[2] = { 304, 328 };

unsigned char players2;
unsigned char roster[2][3];
unsigned char npick[2];
unsigned char px[NE];
unsigned int  py[NE];
unsigned char pdir[NE];
signed char   pfx[NE], pfy[NE];
unsigned char pst[NE], ptm[NE], pacc[NE], pmove[NE], pstyle[NE], pnopick[NE], pcool[NE];
unsigned char pent[6];
unsigned int bx, by;
int bvx, bvy, bz, bvz;
unsigned char owner, last_touch, ball_power, bpx;
unsigned int bpy;
unsigned char ctrl[2], chaser[2], chase_lock;
unsigned char charge[2], charging[2];
int cam_y;
unsigned char score[2], half;
unsigned int clock_sec;
unsigned char clk_div, clk_m, clk_s10, clk_s1;
unsigned char heat, heat_div;
unsigned char fight_x;
unsigned int fight_y;
unsigned char gk_hold, goal_flag, rot, lag;
unsigned char hud_mode;          /* 0 = match clock, 1 = shootout */
unsigned char so[2], so_done;
unsigned char kpause, cpu_react, prev_owner;
char line[34];
unsigned char q8;
extern unsigned char dord[9], dnum, dcrowd;
void depth_sort(void);
void depth_init(void);

/* ------------------------------------------------------------ helpers */
#define AD8(a,b) ((a) > (b) ? (a) - (b) : (b) - (a))
#define ad16(a,b) ((a) > (b) ? (a) - (b) : (b) - (a))
#define human(t) ((t) == 0 || players2)
const unsigned char SLOT[NE] = { 0, 1, 2, 0, 1, 2, 0, 0, 0 };

void wait_frame(void)
{
    oam_hide_rest();
    ppu_wait_nmi();
    pad_poll_all();
    oam_clear();
}

void wait_frames(unsigned char n) { while (n--) wait_frame(); }

unsigned char slen(const char* s) { unsigned char n = 0; while (s[n]) ++n; return n; }

void put_str(unsigned char x, unsigned char y, const char* s) { vram_adr(NTADR(x, y)); vram_str(s); }
void put_strc(unsigned char y, const char* s) { put_str((32 - slen(s)) >> 1, y, s); }

void vb_text(unsigned int adr, const char* s)
{
    unsigned char n, p, q;
    n = slen(s);
    vbuf_lock = 1;
    p = vbuf_len;
    if (p + n + 4 < 95) {
        vbuf[p] = n; vbuf[p + 1] = adr >> 8; vbuf[p + 2] = adr & 255;
        for (q = 0; q < n; ++q) vbuf[p + 3 + q] = s[q];
        vbuf_len = p + 3 + n;
        vbuf[vbuf_len] = 0;
    }
    vbuf_lock = 0;
}

char* add_str(char* d, const char* s) { while (*s) *d++ = *s++; *d = 0; return d; }
char* add_num(char* d, unsigned char v)
{
    if (v >= 10) { *d++ = '0' + v / 10; v %= 10; }
    *d++ = '0' + v; *d = 0; return d;
}
void score_line(unsigned char a, unsigned char b)
{
    char* d = line;
    d = add_str(d, "RED "); d = add_num(d, a); d = add_str(d, " - "); d = add_num(d, b); add_str(d, " BLUE");
}

void set_scroll(void)
{
    scroll_x = 0;
    if (cam_y >= 240) { ppu_ctrl_v = 0x8A; scroll_y = cam_y - 240; }
    else { ppu_ctrl_v = 0x88; scroll_y = cam_y; }
}
void reset_scroll(void) { cam_y = 0; scroll_x = 0; scroll_y = 0; ppu_ctrl_v = 0x88; }

#pragma code-name (push, "BANK0")
void follow_cam(unsigned int ty)
{
    int t, d;
    t = (int)ty - 120;
    if (t < 0) t = 0;
    if (t > 240) t = 240;
    d = t - cam_y;
    if (d > 0) { d >>= 3; if (!d) d = 1; }
    else if (d < 0) { d = -((-d) >> 3); if (!d) d = -1; }
    cam_y += d;
    set_scroll();
}

#pragma code-name (pop)
/* ------------------------------------------------------------ drawing */
void draw_char(unsigned char sx, int sy, unsigned char style, unsigned char fr, unsigned char view, unsigned char bpal)
{
    dc_x = sx; dc_y = sy; dc_style = style; dc_fr = fr; dc_view = view; dc_pal = bpal;
    draw_char_g();
}

#pragma code-name (push, "BANK0")
void draw_ent(unsigned char e)
{
    int sy;
    unsigned char view, fr, side, anim, st;
    st = pst[e];
    if (st == S_HIDE || st == S_OFF) return;
    sy = (int)py[e] - cam_y;
    if ((unsigned int)(sy + 4) > 268u) return;
    view = pdir[e] == D_DOWN ? 0 : pdir[e] == D_UP ? 1 : pdir[e] == D_LEFT ? 2 : 3;
    side = view >= 2;
    anim = ((fc >> 3) + e) & 1;
    if (st == S_SLIDE || st == S_GETUP) { fr = FR_SLIDE; if (!side) view = (pfx[e] > 0) ? 3 : 2; }
    else if (st == S_FALL) { fr = FR_FALL; if (!side) view = 2; }
    else if (st == S_KICK) { fr = side ? FR_KICK : FR_STAND; }
    else if (st == S_PEN) { fr = FR_SIT; view = 3; }
    else if (st == S_CELEB) { fr = FR_CELEB; view = 0; }
    else if (pmove[e]) fr = side ? (anim ? FR_SRUN1 : FR_SRUN2) : (anim ? FR_RUN1 : FR_RUN2);
    else fr = side ? FR_SSTAND : FR_STAND;
    if (e == REF) {
        if (view >= 2) view = 0;
        fr = pmove[e] ? (anim ? FR_RRUN1 : FR_RRUN2) : FR_RSTAND;
    }
    dc_x = px[e]; dc_y = sy; dc_style = pstyle[e]; dc_fr = fr; dc_view = view; dc_pal = e < 3 ? 0 : e < 6 ? 1 : 3;
    if (e == GK0) spr_alt = 0; else if (e == GK1) spr_alt = 1;   /* keeper: white top, team shorts */
    draw_char_g();
    spr_alt = 3;
    if (st == S_FALL && (fc & 8)) {
        spr_x = px[e] + 6; spr_y = sy - 18; spr_ptr = ms_star; spr_attr = 3; oam_meta();
    }
}

void draw_ball(void)
{
    int sy;
    sy = (int)bpy - cam_y;
    if (sy < 0 || sy > 250) return;
    spr_x = bpx;
    spr_y = sy - 8 - (bz >> 4);
    if (owner != NONE) spr_ptr = (pmove[owner] && (fc & 8)) ? ms_ball1 : ms_ball0;
    else spr_ptr = (((bx + by) >> 6) & 1) ? ms_ball1 : ms_ball0;     /* roll with distance */
    spr_attr = (ball_power && (fc & 2)) ? 0 : 3;
    oam_meta();
    spr_y = sy - 2; spr_ptr = ms_shadow; spr_attr = 2; oam_meta();
}

#pragma code-name (pop)
#define spr_char(x, y, ch, pal) (spr_x = (x), spr_y = (y), spr_tile = (ch), spr_attr = (pal), oam_spr())
void spr_text(unsigned char x, unsigned char y, const char* s, unsigned char pal)
{
    while (*s) { if (*s != ' ') spr_char(x, y, *s, pal); x += 8; ++s; }
}

#pragma code-name (push, "BANK0")
void draw_hud(void)
{
    if (hud_mode) {
        spr_char(96, 14, 'S', 3); spr_char(104, 14, 'O', 3);
        spr_char(120, 14, '0' + so[0], 0); spr_char(128, 14, '-', 3); spr_char(136, 14, '0' + so[1], 1);
        return;
    }
    spr_char(16, 14, '0' + (score[0] > 9 ? 9 : score[0]), 0);
    spr_char(24, 14, '-', 3);
    spr_char(32, 14, '0' + (score[1] > 9 ? 9 : score[1]), 1);
    spr_char(208, 218, '0' + clk_m, 3);
    spr_char(216, 218, ':', 3);
    spr_char(224, 218, '0' + clk_s10, 3);
    spr_char(232, 218, '0' + clk_s1, 3);
}

void draw_indicators(void)
{
    unsigned char t, e, lv;
    int sy;
    for (t = 0; t < 2; ++t) {
        if (!human(t)) continue;
        e = ctrl[t];
        if (e >= 6 || pst[e] == S_HIDE || pst[e] == S_PEN || pst[e] == S_OFF) continue;
        sy = (int)py[e] - cam_y - 40;
        if (sy < 8 || sy > 230) continue;
        if (charging[t] && owner == e) {
            lv = charge[t] >> 3; if (lv > 7) lv = 7;
            spr_char(px[e] - 4, sy, bar_tiles[lv], 3);
        } else if (fc & 16 || !(fc & 8)) {
            spr_x = px[e]; spr_y = sy; spr_ptr = ms_arrow; spr_attr = t; oam_meta();
        }
    }
}

void draw_all(void)
{
    /* Players are drawn front-to-back (lowest on screen first) so overlaps are stable. Only when
       5+ players share a 32px band (more than 8 sprites on a scanline) is the order rotated, so the
       dropped sprites flicker instead of vanishing. HUD and arrows go last (lowest priority). */
    unsigned char q, j;
    draw_ball();
    depth_sort();                       /* asm: dord[] front-to-back, dnum visible, dcrowd */
    if (dcrowd) { if (++rot >= dnum) rot = 0; } else rot = 0;
    j = rot;
    for (q = 0; q < dnum; ++q) {
        draw_ent(dord[j]);
        if (++j >= dnum) j = 0;
    }
    draw_indicators();
    draw_hud();
}

/* ------------------------------------------------------------ screens */
void load_field(void)
{
    ppu_off();
    bank_set(0);
    vram_adr(0x2000); vram_unrle_far(nt_field_a);
    vram_adr(0x2800); vram_unrle_far(nt_field_b);
    pal_load(pal_field);
}

void banner(const char* l1, const char* l2, const char* l3)
{
    ppu_off();
    bank_set(2);
    vram_adr(0x2000); vram_unrle_far(nt_banner);
    pal_load(pal_banner);
    put_strc(11, l1); put_strc(14, l2); put_strc(17, l3);
    reset_scroll();
    ppu_on();
}

#pragma code-name (pop)
void wait_or_start(unsigned char n, unsigned char minf)
{
    unsigned char t;
    for (t = 0; t < n; ++t) {
        wait_frame();
        if (t > minf && (padnew[0] & PAD_START)) break;
    }
}

#pragma code-name (push, "BANK1")
void title_reveal(void)
{
    pal_load(pal_title);
    cam_y = 0; set_scroll();
}

void title_screen(void)
{
    unsigned char t, stage, sel, hero, k, fr;
    int bxs, bys;
    gstate_pub = G_TITLE;
    ppu_off();
    bank_set(1);
    vram_adr(0x2000); vram_unrle_far(nt_title_a);
    vram_adr(0x2800); vram_unrle_far(nt_title_b);
    put_str(2, 27, "@2026 LIMPIE CO.");
    pal_load(pal_title);
    for (k = 5; k < 8; ++k) pal_buf[k] = pal_buf[0];     /* logo (BG palette 1) hidden until the kick */
    pal_dirty = 1;
    cam_y = 240; set_scroll();
    ppu_on();
    music_play(SONG_TITLE);
    t = 0; stage = 0; sel = 0; k = 0;
    while (1) {
        ++t;
        fr = FR_STAND;
        if (stage == 0) {                                     /* pan up the building */
            if (t > 40 && cam_y > 0) { --cam_y; set_scroll(); }
            if (padnew[0] & PAD_START) { title_reveal(); stage = 1; t = 0; }
            else if (cam_y == 0) { stage = 3; k = 0; }
        } else if (stage == 3) {                              /* hero on the roof kicks the ball at the camera */
            ++k;
            if (k >= 18 && k < 30) fr = FR_RUN1;
            if (k == 22) sfx_play(SFX_KICK);
            if (k < 22) { bxs = 210; bys = 136; }
            else {
                q8 = k - 22;                                   /* 0..47: ball flies at the viewer */
                bxs = 210 - ((int)q8 * 82) / 48;
                bys = 136 - ((int)q8 * 24) / 48 - (int)((q8 * (48 - q8)) >> 5);
            }
            if (k >= 70) {                                    /* impact: white flash, then the logo */
                if (k == 70) sfx_play(SFX_FENCE);
                for (q8 = 0; q8 < 32; q8 += 4) pal_buf[q8] = 0x30;
                for (q8 = 1; q8 < 16; ++q8) if (q8 & 3) pal_buf[q8] = 0x30;
                pal_dirty = 1;
                if (k >= 76) { title_reveal(); stage = 1; t = 0; }
            }
            if (padnew[0] & PAD_START) { title_reveal(); stage = 1; t = 0; }
        } else if (stage == 1) {
            if ((t & 31) == 1) vb_text(NTADR(3, 21), "PRESS START");
            if ((t & 31) == 17) vb_text(NTADR(3, 21), "           ");
            if (padnew[0] & PAD_START) {
                seed_rng(fc);
                vb_text(NTADR(3, 21), "1 PLAYER   ");
                vb_text(NTADR(3, 23), "2 PLAYERS");
                sfx_play(SFX_PICK);
                stage = 2;
            }
        } else {
            if (padnew[0] & (PAD_UP | PAD_DOWN | PAD_SELECT)) { sel ^= 1; sfx_play(SFX_BEEP); }
            if (padnew[0] & (PAD_START | PAD_A)) { players2 = sel; sfx_play(SFX_PICK); break; }
            spr_x = 18; spr_y = 168 + (sel << 4); spr_tile = '>'; spr_attr = 0; oam_spr();
        }
        if (stage == 3 && k >= 22 && k < 70) {                /* growing ball, drawn in front of the hero */
            q8 = k - 22;
            spr_x = (unsigned char)bxs; spr_y = bys; spr_attr = 3;
            spr_ptr = q8 < 12 ? ms_ball0 : q8 < 24 ? ms_bigball : q8 < 36 ? ms_ball32 : ms_ball48;
            if (q8 < 12) spr_y = bys - 4;
            oam_meta();
        }
        hero = (t & 8) ? ST_HERO : ST_HERO2;
        if (cam_y < 200) {
            draw_char(196, 144 - cam_y, hero, fr, 0, 0);
            if (stage != 3 || k < 22) {
                spr_x = 210; spr_y = 144 - 8 - cam_y; spr_ptr = ms_ball0; spr_attr = 3; oam_meta();
            }
        }
        wait_frame();
    }
    wait_frames(12);
}

unsigned char picked(unsigned char team, unsigned char s)
{
    unsigned char q;
    for (q = 0; q < npick[team]; ++q) if (roster[team][q] == s) return 1;
    return 0;
}

void pick_line(unsigned char team)
{
    char* d = line;
    unsigned char q;
    d = add_str(d, team ? (players2 ? "P2 " : "CPU ") : "P1 ");
    for (q = 0; q < npick[team]; ++q) { if (q == 2) d = add_str(d, "GK:"); d = add_str(d, names[roster[team][q]]); d = add_str(d, " "); }
    while (d < line + 30) *d++ = ' ';
    *d = 0;
    vb_text(NTADR(1, team ? 28 : 26), line);
}

const unsigned char down_map[4] = { 4, 4, 5, 6 };
const unsigned char up_map[3] = { 1, 2, 3 };

void select_screen(void)
{
    unsigned char cur[2], t, team, p, pn, s, mikecnt, prev_unlock, nslot, cpu_t, ready, q, pal, fr;
    gstate_pub = G_SELECT;
    ppu_off();
    bank_set(3);
    vram_adr(0x2000); vram_unrle_far(nt_select);
    pal_load(pal_select);
    for (s = 0; s < 7; ++s) {
        if (s == 6 && !unlock_flag) put_str((slot_x[s] >> 3) - 1, (slot_y[s] >> 3) + 1, "???");
        else put_str((slot_x[s] >> 3) - (slen(names[s]) >> 1), (slot_y[s] >> 3) + 1, names[s]);
    }
    put_str(2, 24, "A PICK B UNDO  3RD PICK = GK");
    reset_scroll();
    npick[0] = npick[1] = 0;
    cur[0] = 0; cur[1] = 1;
    ppu_on();
    pick_line(0); pick_line(1);
    music_play(SONG_SELECT);
    mikecnt = 0; prev_unlock = unlock_flag; cpu_t = 0; ready = 0; t = 0;
    while (1) {
        ++t;
        nslot = unlock_flag ? 7 : 6;
        if (unlock_flag && !prev_unlock) {
            prev_unlock = 1;
            sfx_play(SFX_UNLOCK);
            vb_text(NTADR((slot_x[6] >> 3) - 4, (slot_y[6] >> 3) + 1), "MICHELLE");
        }
        for (team = 0; team < 2; ++team) {
            if (npick[team] >= 3) continue;
            if (!human(team)) {
                if (npick[0] < 3) continue;
                if (++cpu_t >= 24) {
                    cpu_t = 0;
                    do { s = rand8() % nslot; } while (picked(0, s) || picked(1, s));
                    cur[1] = s;
                    roster[1][npick[1]++] = s;
                    sfx_play(SFX_PICK);
                    pick_line(1);
                }
                continue;
            }
            p = pad[team]; pn = padnew[team];
            s = cur[team];
            if (pn & PAD_RIGHT) { s = (s + 1) % nslot; }
            if (pn & PAD_LEFT) { s = s ? s - 1 : nslot - 1; }
            if (pn & (PAD_DOWN | PAD_UP)) {
                if (s < 4) { s = down_map[s]; if (s >= nslot) s = 5; }
                else s = up_map[s - 4];
            }
            if (s != cur[team]) { cur[team] = s; sfx_play(SFX_BEEP); if (team == 0) mikecnt = 0; }
            if (team == 0 && (pn & PAD_SELECT) && cur[0] == 0) {
                ++mikecnt; sfx_play(SFX_BEEP);
                if (mikecnt >= 10 && !unlock_flag) unlock_flag = 1;
            }
            if (pn & (PAD_A | PAD_START)) {
                if (!picked(0, cur[team]) && !picked(1, cur[team])) {
                    roster[team][npick[team]++] = cur[team];
                    sfx_play(SFX_PICK);
                    pick_line(team);
                }
            } else if ((pn & PAD_B) && npick[team]) {
                --npick[team]; sfx_play(SFX_BEEP); pick_line(team);
            }
        }
        if (npick[0] >= 3 && npick[1] >= 3) {
            if (!ready) { ready = 1; vb_text(NTADR(2, 24), "READY! PRESS START          "); t = 0; }
            else if (t > 20 && (padnew[0] & PAD_START)) break;
        }
        /* draw */
        for (s = 0; s < nslot; ++s) {
            pal = 2; fr = FR_STAND;
            if (picked(0, s)) { pal = (npick[0] == 3 && roster[0][2] == s) ? 3 : 0; fr = FR_CELEB; if (pal == 3) spr_alt = 0; }
            else if (picked(1, s)) { pal = (npick[1] == 3 && roster[1][2] == s) ? 3 : 1; fr = FR_CELEB; if (pal == 3) spr_alt = 1; }
            draw_char(slot_x[s], slot_y[s], s, fr, 0, pal);
            spr_alt = 3;
        }
        for (team = 0; team < 2; ++team) {
            if (npick[team] >= 3 && team == 1 && !players2) continue;
            q = slot_x[cur[team]] - 8 + (team << 3);
            if ((t & 16) || npick[team] >= 3) {
                spr_char(q, slot_y[cur[team]] - 51, team ? '2' : '1', team);   /* kept clear of the head rows */
                spr_x = q + 4; spr_y = slot_y[cur[team]] - 43; spr_ptr = ms_arrow; spr_attr = team; oam_meta();
            }
        }
        wait_frame();
    }
    sfx_play(SFX_PICK);
}

#pragma code-name (pop)
#pragma code-name (push, "BANK0")
/* ------------------------------------------------------------ match logic */
void set_face(unsigned char e, signed char mx, signed char my)
{
    pfx[e] = mx; pfy[e] = my;
    if (mx < 0) pdir[e] = D_LEFT;
    else if (mx > 0) pdir[e] = D_RIGHT;
    else if (my < 0) pdir[e] = D_UP;
    else pdir[e] = D_DOWN;
}

void move_dir(unsigned char e, signed char mx, signed char my, unsigned char spd)
{
    mv_e = e; mv_mx = mx; mv_my = my; mv_spd = spd; move_dir_g();
}
void move_to(unsigned char e, unsigned char tx, unsigned int ty, unsigned char spd)
{
    mv_e = e; mv_tx = tx; mv_ty = ty; mv_spd = spd; move_to_g();
}

void kick_to(unsigned char tx, unsigned int ty, unsigned char spd)
{
    int dx, dy, ax, ay, len;
    dx = (int)tx - (int)bpx;
    dy = (int)ty - (int)bpy;
    while (dx > 127 || dx < -127 || dy > 127 || dy < -127) { dx /= 2; dy /= 2; }
    ax = dx < 0 ? -dx : dx;
    ay = dy < 0 ? -dy : dy;
    len = ax > ay ? ax + (ay >> 1) : ay + (ax >> 1);
    if (!len) len = 1;
    ax = spd;
    bvx = dx * ax / len;
    bvy = dy * ax / len;
}

void release_ball(unsigned char e)
{
    owner = NONE; last_touch = e; pnopick[e] = 18;
    if (e < 6) { pst[e] = S_KICK; ptm[e] = 10; }
}

void do_pass(unsigned char e, signed char mx, signed char my)
{
    unsigned char team, base, best, q;
    int sc, bestsc, dx, dy;
    team = TEAM[e]; base = team * 3; best = NONE; bestsc = -32000;
    if (!mx && !my) { mx = pfx[e]; my = pfy[e]; }
    for (q = base; q < base + 3; ++q) {
        if (q == e || pst[q] == S_PEN || pst[q] == S_HIDE || pst[q] == S_OFF) continue;
        dx = (int)px[q] - (int)px[e];
        dy = (int)py[q] - (int)py[e];
        sc = mx * dx + my * dy;
        sc -= ((dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy)) >> 2;
        if (sc > bestsc) { bestsc = sc; best = q; }
    }
    if (best == NONE) return;
    kick_to(px[best], py[best], 54);
    if (!human(team)) { bvx += (int)(rand8() & 15) - 8; }
    bvz = 0;
    release_ball(e);
    sfx_play(SFX_KICK);
    chaser[team] = best; chase_lock = 40;
    if (human(team)) ctrl[team] = best;
}

void do_shoot(unsigned char e, unsigned char ch, signed char aim)
{
    unsigned char team, spd, tx;
    unsigned int gy;
    team = TEAM[e];
    gy = team == 0 ? 16 : 464;
    {
        int err; unsigned int dist;
        dist = ad16(py[e], gy);
        err = ((int)(rand8() & 63) - 32) * (int)(dist >> 3) / 32;   /* +-(dist/8) px */
        if (!human(team)) err += err >> 1;
        err += 128 + aim * 22;
        if (err < 24) err = 24; if (err > 232) err = 232;
        tx = err;
    }
    if (ch > 60) ch = 60;
    spd = 40 + ch + cshot[pstyle[e]] * 2;
    if (spd > 112) spd = 112;
    kick_to(tx, gy, spd);
    bvz = 4 + (ch >> 2);
    ball_power = ch >= 40;
    release_ball(e);
    pnopick[e] = 24;
    sfx_play(ball_power ? SFX_POWER : SFX_KICK);
}

void start_slide(unsigned char e)
{
    if (pcool[e] || pst[e] != S_NORM) return;
    pst[e] = S_SLIDE; ptm[e] = 16; pcool[e] = 34;
    if (!pfx[e] && !pfy[e]) pfy[e] = TEAM[e] ? 1 : -1;
    sfx_play(SFX_KICK);
}

void try_steal(unsigned char e)
{
    unsigned char o;
    o = owner;
    if (pcool[e]) return;
    pcool[e] = 22;
    if (o >= 6 || TEAM[o] == TEAM[e]) return;
    if (AD8(px[o], px[e]) < 15 && ad16(py[o], py[e]) < 13) {
        fight_x = px[o]; fight_y = py[o];
        if (rand8() < (human(TEAM[e]) ? csteal[pstyle[e]] : csteal[pstyle[e]] - 45)) {
            owner = e; last_touch = e; pnopick[o] = 30; charging[TEAM[o]] = 0;
            if (human(TEAM[e])) ctrl[TEAM[e]] = e;
            heat += 1;
            sfx_play(SFX_STEAL);
        } else {
            heat += 2;
            sfx_play(SFX_PUNCH);
        }
    }
}

void calc_chasers(void)
{
    unsigned char t, q, best, base;
    unsigned int d, bd;
    for (t = 0; t < 2; ++t) {
        base = t * 3; best = base; bd = 0xFFFF;
        for (q = base; q < base + 3; ++q) {
            if (pst[q] == S_PEN || pst[q] == S_HIDE || pst[q] == S_ESCORT || pst[q] == S_OFF) continue;
            d = AD8(px[q], bpx) + ad16(py[q], bpy);
            if (d < bd) { bd = d; best = q; }
        }
        chaser[t] = best;
        if (human(t) && (owner == NONE || TEAM[owner] != t) && pst[ctrl[t]] != S_SLIDE) ctrl[t] = best;
    }
}

void human_ctrl(unsigned char team)
{
    unsigned char e, p, pn, spd;
    signed char mx = 0, my = 0;
    e = ctrl[team]; p = pad[team]; pn = padnew[team];
    if (pst[e] != S_NORM) { charging[team] = 0; return; }
    if (p & PAD_LEFT) mx = -1; else if (p & PAD_RIGHT) mx = 1;
    if (p & PAD_UP) my = -1; else if (p & PAD_DOWN) my = 1;
    spd = cspeed[pstyle[e]];
    if (owner == e) spd -= 2;
    if (charging[team]) spd -= 5;
    move_dir(e, mx, my, spd);
    if (owner == e) {
        if (pn & PAD_A) { charging[team] = 0; do_pass(e, mx, my); }
        else if (pn & PAD_B) { charging[team] = 1; charge[team] = 0; }
        else if (charging[team]) {
            if (p & PAD_B) {
                if (charge[team] < 63) ++charge[team];
                if (charge[team] == 40) sfx_play(SFX_POWER);
            } else { charging[team] = 0; do_shoot(e, charge[team], mx); }
        }
    } else {
        charging[team] = 0;
        if (pn & PAD_A) start_slide(e);
        else if (pn & PAD_B) try_steal(e);
    }
}

unsigned char opp_near(unsigned char e)
{
    unsigned char q, base;
    base = TEAM[e] ? 0 : 3;
    for (q = base; q < base + 3; ++q)
        if (pst[q] == S_NORM && AD8(px[q], px[e]) < 22 && ad16(py[q], py[e]) < 22) return 1;
    return 0;
}

void cpu_carry(unsigned char e)
{
    unsigned char t, r, tx;
    unsigned int gy, dist;
    t = TEAM[e];
    gy = t == 0 ? 30 : 450;
    dist = ad16(py[e], gy);
    r = rand8();
    if (dist < 125 && r < 5) { do_shoot(e, 6 + (rand8() & 31) + (rand8() < 44 ? 22 : 0), (signed char)(rand8() % 3) - 1); return; }
    if (r < 2 || (r < 10 && opp_near(e))) { do_pass(e, 0, t == 0 ? -1 : 1); return; }
    if (r >= 254 && opp_near(e)) {          /* heavy touch: loses the ball */
        owner = NONE; last_touch = e; pnopick[e] = 30;
        bvx = (int)(rand8() & 31) - 16; bvy = t == 0 ? -20 : 20;
        return;
    }
    tx = 96 + (((e * 29) + (fc >> 4)) & 63);
    move_to(e, tx, gy, cspeed[pstyle[e]] - 6);
}

unsigned int clampy(int y) { if (y < 48) return 48; if (y > 432) return 432; return y; }

unsigned char ptx[6];
unsigned int pty[6];
void ai(unsigned char e)
{
    unsigned char t, ot, spd, tx, r;
    unsigned int ty;
    t = TEAM[e];
    spd = cspeed[pstyle[e]] - (human(t) ? 2 : 4);
    if (owner != e && ((e != chaser[t] && ((fc + e) & 7)) || (!human(t) && cpu_react) || (e == chaser[t] && ((fc + e) & 1)))) {
        mv_e = e; mv_tx = ptx[e]; mv_ty = pty[e]; mv_spd = spd; move_to_g(); return;
    }
    ot = owner == NONE ? 2 : TEAM[owner];
    if (owner == GK0 || owner == GK1) {      /* keeper has it: clear the box */
        tx = lane_x[SLOT[e]];
        ty = owner == GK0 ? 330 - SLOT[e] * 20 : 150 + SLOT[e] * 20;
        if (TEAM[owner] == t) ty = owner == GK0 ? 280 - SLOT[e] * 40 : 200 + SLOT[e] * 40;
        ptx[e] = tx; pty[e] = ty;
        mv_e = e; mv_tx = tx; mv_ty = ty; mv_spd = spd; move_to_g(); return;
    }
    if (owner == e) { cpu_carry(e); return; }
    if (ot == t) {
        if (SLOT[e] == 0) tx = px[owner] < 128 ? px[owner] + 56 : px[owner] - 56;
        else tx = lane_x[SLOT[e]];
        ty = clampy(t == 0 ? (int)py[owner] - 56 : (int)py[owner] + 56);
    } else if (e == chaser[t]) {
        tx = bpx; ty = bpy; spd += 1;
        if (!human(t)) { tx += (rand8() & 15) - 8; ty += (rand8() & 15) - 8; }
        if (ot != 2 && owner < 6 && !human(t) &&
            AD8(px[owner], px[e]) < 14 && ad16(py[owner], py[e]) < 12) {
            r = rand8();
            if (r < 5) try_steal(e);
            else if (r < 8 && !pcool[e]) {
                set_face(e, px[owner] < px[e] ? -1 : px[owner] > px[e] ? 1 : 0,
                         py[owner] < py[e] ? -1 : 1);
                start_slide(e);
                return;
            }
        }
    } else {
        tx = (lane_x[SLOT[e]] + bpx) >> 1;
        ty = clampy(t == 0 ? (int)bpy + 64 : (int)bpy - 64);
    }
    if (!human(t) && e != chaser[t]) { tx += (rand8() & 31) - 16; ty += (rand8() & 31) - 16; }
    if (tx < 24) tx = 24;
    if (tx > 232) tx = 232;
    ptx[e] = tx; pty[e] = ty;
    mv_e = e; mv_tx = tx; mv_ty = ty; mv_spd = spd; move_to_g();
}

void update_players(void)
{
    unsigned char e, q, base;
    for (e = 0; e < 6; ++e) {
        if (pnopick[e]) --pnopick[e];
        if (pcool[e]) --pcool[e];
        switch (pst[e]) {
        case S_SLIDE:
            pmove[e] = 1;
            if (pfx[e] < 0 && px[e] > 23) px[e] -= 3;
            if (pfx[e] > 0 && px[e] < 233) px[e] += 3;
            if (pfy[e] < 0 && py[e] > 43) py[e] -= 3;
            if (pfy[e] > 0 && py[e] < 441) py[e] += 3;
            base = TEAM[e] ? 0 : 3;
            for (q = base; q < base + 3; ++q) {
                if ((pst[q] == S_NORM || pst[q] == S_KICK) && AD8(px[q], px[e]) < 11 && ad16(py[q], py[e]) < 9) {
                    pst[q] = S_FALL; ptm[q] = 45; pnopick[q] = 50;
                    fight_x = px[q]; fight_y = py[q];
                    sfx_play(SFX_TACKLE);
                    if (owner == q) {
                        owner = NONE; bvx = pfx[e] * 22; bvy = pfy[e] * 22; last_touch = e;
                        charging[TEAM[q]] = 0;
                        heat += 2;
                    } else heat += 4;
                }
            }
            if (--ptm[e] == 0) { pst[e] = S_GETUP; ptm[e] = 12; }
            break;
        case S_GETUP: case S_FALL: case S_KICK:
            pmove[e] = 0;
            if (--ptm[e] == 0) pst[e] = S_NORM;
            break;
        case S_PEN:
            if ((fc & 1) && --pent[e] == 0) { pst[e] = S_NORM; px[e] = 44; }
            continue;
        case S_HIDE: case S_ESCORT: case S_OFF:
            continue;
        }
        if (owner == NONE && !pnopick[e] && (pst[e] == S_NORM || pst[e] == S_SLIDE) && bz < 12 * 16 &&
            AD8(px[e], bpx) < 8 && ad16(py[e], bpy) < 7) {
            owner = e; last_touch = e; ball_power = 0; bvx = bvy = 0;
            if (human(TEAM[e])) ctrl[TEAM[e]] = e;
        }
    }
}

void update_goalies(void)
{
    unsigned char g, gt, tx, q, n, cand[3];
    unsigned int gy;
    for (g = GK0; g <= GK1; ++g) {
        gt = TEAM[g];
        gy = g == GK0 ? 436 : 44;
        if (pnopick[g]) --pnopick[g];
        if (owner == g) {
            pmove[g] = 0;
            if (--gk_hold == 0) {
                n = 0;
                for (q = gt * 3; q < gt * 3 + 3; ++q) {
                    unsigned char o, open_;
                    if (pst[q] != S_NORM) continue;
                    open_ = 1;
                    for (o = (1 - gt) * 3; o < (1 - gt) * 3 + 2; ++o)
                        if (pst[o] == S_NORM && AD8(px[o], px[q]) < 40 && ad16(py[o], py[q]) < 40) open_ = 0;
                    if (open_) cand[n++] = q;
                }
                if (n) {
                    q = cand[rand8() % n];
                    kick_to(px[q], py[q], 84);
                } else {                      /* nobody open: boot it long up the court */
                    bvx = (int)(rand8() & 63) - 32; bvy = gt ? 96 : -96;
                }
                bvz = 40;
                release_ball(g);
                pnopick[g] = 10;
                sfx_play(SFX_KICK);
            }
            continue;
        }
        if (pst[g] == S_FALL) { if (--ptm[g] == 0) pst[g] = S_NORM; continue; }
        {
            int pred, dy, fr;
            pred = bpx;
            dy = (int)gy - (int)bpy;
            if (owner == NONE && bvy && ((dy < 0) == (bvy < 0))) {
                fr = (dy << 4) / bvy;
                if (fr > 60) fr = 60;
                pred += (bvx * fr) >> 4;
            }
            tx = pred < 102 ? 102 : pred > 154 ? 154 : pred;
        }
        move_to(g, tx, gy, 20);
        pdir[g] = g == GK0 ? D_UP : D_DOWN; pfx[g] = 0; pfy[g] = g == GK0 ? -1 : 1;
        if (owner == NONE && !pnopick[g] && bz < 26 * 16 && AD8(bpx, px[g]) < 15 && ad16(bpy, py[g]) < 12) {
            if (ball_power && rand8() < 110) {
                pst[g] = S_FALL; ptm[g] = 40; pnopick[g] = 40;
            } else {
                owner = g; gk_hold = 50; ball_power = 0; bvx = bvy = 0; last_touch = g;
                sfx_play(SFX_CATCH);
            }
        }
    }
}

int fric(int v)
{
    if (v > 0) { v -= (v >> 5) + 1; if (v < 0) v = 0; }
    else if (v < 0) { v += ((-v) >> 5) + 1; if (v > 0) v = 0; }
    return v;
}

void fence_hit(void)
{
    if (bvx > 12 || bvx < -12 || bvy > 12 || bvy < -12) sfx_play(SFX_FENCE);
}

void update_ball(void)
{
    if (owner != NONE) {
        unsigned char ph, push, ox;
        unsigned int oy;
        ph = pmove[owner] ? ((fc >> 2) & 3) : 0;
        push = ph == 3 ? 1 : ph;                       /* 0,1,2,1 dribble touch */
        ox = px[owner]; oy = py[owner];
        if (pfy[owner] > 0) { oy += 10 + push; ox += pfx[owner] * 6; }
        else if (pfy[owner] < 0) { oy -= 1; ox += pfx[owner] < 0 ? -13 - push : 13 + push; }
        else { ox += pfx[owner] * (13 + push); oy += 1; }
        if (ox < 20) ox = 20; if (ox > 236) ox = 236;
        if (oy < 36) oy = 36; if (oy > 444) oy = 444;
        bx = (unsigned int)ox << 4;
        by = oy << 4;
        bz = 0; bvz = 0; bvx = bvy = 0;
    } else {
        bx += bvx; by += bvy;
        if (bz || bvz > 0) {
            bz += bvz; bvz -= 3;
            if (bz <= 0) { bz = 0; if (bvz < -18) bvz = (-bvz) >> 1; else bvz = 0; }
        }
        if (!bz) { bvx = fric(bvx); bvy = fric(bvy); }
        else if (fc & 1) { bvx = fric(bvx); bvy = fric(bvy); }
        if (bx < 20 * 16) { bx = 20 * 16; fence_hit(); bvx = -bvx; bvx -= bvx >> 2; }
        else if (bx > 236 * 16) { bx = 236 * 16; fence_hit(); bvx = -bvx; bvx -= bvx >> 2; }
        if (by < 34 * 16) {
            if (bx >= 99 * 16 && bx <= 157 * 16 && bz < 22 * 16) goal_flag = 1;
            else { by = 34 * 16; fence_hit(); bvy = -bvy; bvy -= bvy >> 2; }
        } else if (by > 446 * 16) {
            if (bx >= 99 * 16 && bx <= 157 * 16 && bz < 22 * 16) goal_flag = 2;
            else { by = 446 * 16; fence_hit(); bvy = -bvy; bvy -= bvy >> 2; }
        }
    }
    bpx = bx >> 4; bpy = by >> 4;
}

void clock_digits(void)
{
    clk_m = clock_sec / 60;
    clk_s10 = (clock_sec % 60) / 10;
    clk_s1 = clock_sec % 10;
}

void kickoff(unsigned char team)
{
    unsigned char e, k;
    for (e = 0; e < 6; ++e) {
        if (SLOT[e] == 2) { pst[e] = S_OFF; continue; }
        if (pst[e] == S_PEN) continue;
        pst[e] = S_NORM; pnopick[e] = 0; pcool[e] = 0; pmove[e] = 0;
        px[e] = lane_x[SLOT[e]];
        if (TEAM[e] == 0) { py[e] = SLOT[e] == 0 ? 262 : 300; set_face(e, 0, -1); }
        else { py[e] = SLOT[e] == 0 ? 218 : 180; set_face(e, 0, 1); }
    }
    px[GK0] = 128; py[GK0] = 436; px[GK1] = 128; py[GK1] = 44;
    pst[GK0] = pst[GK1] = S_NORM; set_face(GK0, 0, -1); set_face(GK1, 0, 1);
    pnopick[GK0] = pnopick[GK1] = 0;
    pst[REF] = S_HIDE;
    k = team * 3;
    if (pst[k] != S_NORM) ++k;
    if (pst[k] != S_NORM) k = team ? GK1 : GK0;      /* nobody left: keeper restarts */
    else { px[k] = 128; py[k] = team ? 230 : 250; }
    owner = k; last_touch = k;
    bvx = bvy = bz = bvz = 0; ball_power = 0; goal_flag = 0;
    bx = 128 * 16; by = 240 * 16; bpx = 128; bpy = 240;
    ctrl[team] = k < 6 ? k : team * 3 + (pst[team * 3] != S_NORM);
    ctrl[1 - team] = (1 - team) * 3 + (pst[(1 - team) * 3] != S_NORM);
    charging[0] = charging[1] = 0;
    cam_y = 120; set_scroll();
    update_ball();
    kpause = 80; cpu_react = 40;
}

#pragma code-name (push, "CODE")   /* fixed bank: BANK0 is full; called while BANK0 is mapped */
void goal_scene(unsigned char team)
{
    unsigned char t, q, e, hx, sc, x, fr, view;
    int bxs, bys, sy;
    char* d;
    gstate_pub = G_GOAL;
    ++score[team];
    music_play(SONG_GOAL);
    for (t = 0; t < 40; ++t) {
        draw_all(); follow_cam(bpy); wait_frame();
    }
    ppu_off();
    bank_set(2);
    vram_adr(0x2000); vram_unrle_far(nt_goal);
    pal_load(pal_goal);
    sc = (last_touch < 6 && TEAM[last_touch] == team) ? last_touch : NONE;
    if (sc != NONE) { d = add_str(line, names[pstyle[sc]]); add_str(d, " SCORES!"); }
    else add_str(line, team ? "OWN GOAL! BLUE +1" : "OWN GOAL! RED +1");
    put_strc(11, line);
    score_line(score[0], score[1]);
    put_strc(13, line);
    reset_scroll();
    ppu_on();
    hx = 84 + (rand8() & 63) + (rand8() & 15);
    for (t = 0; t < 250; ++t) {
        /* flashing GOAL!! after impact */
        if (t >= 22) {
            q = (t >> 2) & 3;
            pal_buf[5] = q == 0 ? 0x16 : q == 1 ? 0x27 : q == 2 ? 0x28 : 0x30;
            pal_buf[6] = q == 0 ? 0x27 : q == 1 ? 0x28 : q == 2 ? 0x30 : 0x16;
            pal_dirty = 1;
        }
        /* ball: flies in, hits the taped goal, fence rattles, ball drops */
        if (t < 22) {
            bxs = 128 + (((int)hx - 128) * (int)t) / 22;
            bys = 236 - (int)t * 4;
        } else if (t < 54) {
            bxs = hx; bys = 148;
            if (t == 22) sfx_play(SFX_FENCE);
            if (t == 38) sfx_play(SFX_FENCE);
            scroll_x = (t & 2) ? (t < 40 ? 3 : 1) : (t < 40 ? 253 : 255);
        } else {
            scroll_x = 0;
            bxs = hx;
            bys = 148 + ((int)t - 54) * 3;
            if (bys > 206) bys = 206;
        }
        spr_x = bxs; spr_y = bys; spr_ptr = ms_bigball; spr_attr = 3; oam_meta();
        /* scorer + teammates run in and celebrate */
        if (t >= 50) {
            for (q = 0; q < 3; ++q) {
                e = team * 3 + q;
                if (sc != NONE && q == 0) e = sc;
                else if (sc != NONE && e == sc) e = team * 3;
                x = q == 0 ? 128 : q == 1 ? 84 : 172;
                sy = 222;
                if (t < 110) {
                    int run = (int)(t - 50) * 3;
                    if (q == 2) { x = (int)248 - run < (int)x ? x : 248 - run; view = 2; }
                    else { x = run < (int)x ? (unsigned char)(run + 4) : x; view = 3; }
                    if (t < 108) fr = (t & 4) ? FR_SRUN1 : FR_SRUN2; else fr = FR_SSTAND;
                } else {
                    sy = 222 - jtab[(t + q * 11) & 31];
                    fr = FR_CELEB; view = 0;
                }
                draw_char(x, sy, pstyle[e], fr, view, team);
            }
        }
        if (t >= 22 && t < 40) {
            spr_x = bxs - 14 + (t & 2); spr_y = bys - 16; spr_ptr = ms_star; spr_attr = 3; oam_meta();
            spr_x = bxs + 10 - (t & 2); spr_y = bys + 2; spr_ptr = ms_star; spr_attr = 3; oam_meta();
        }
        wait_frame();
        if (t > 60 && (padnew[0] & PAD_START)) break;
    }
    scroll_x = 0;
    load_field();
}

#pragma code-name (pop)
const signed char ring_x[6] = { -14, 0, 14, -10, 10, 0 };
const signed char ring_y[6] = { -6, -12, -6, 8, 8, 14 };

void fight(void)
{
    unsigned char t, q, c0, c1, w, l, p, n, fx, cand[3];
    unsigned int fy, peny;
    int tug;
    gstate_pub = G_FIGHT;
    sfx_play(SFX_WHISTLE);
    heat = 0;
    owner = NONE; bvx = bvy = 0; bz = bvz = 0;
    fx = fight_x < 48 ? 48 : fight_x > 208 ? 208 : fight_x;
    fy = fight_y < 80 ? 80 : fight_y > 400 ? 400 : fight_y;
    for (t = 0; t < 50; ++t) {
        for (q = 0; q < 6; ++q) {
            if (pst[q] == S_PEN || pst[q] == S_OFF) continue;
            pst[q] = S_NORM;
            move_to(q, fx, fy, 40);
        }
        follow_cam(fy);
        draw_all();
        spr_text(92, 40, "FIGHT!", 0);
        wait_frame();
    }
    for (q = 0; q < 6; ++q) if (pst[q] != S_PEN && pst[q] != S_OFF) pst[q] = S_HIDE;
    c0 = c1 = 0;
    for (t = 0; t < 240; ++t) {
        if (padnew[0] & PAD_A) ++c0;
        if (padnew[0] & PAD_B) ++c0;
        if (players2) { if (padnew[1] & PAD_A) ++c1; if (padnew[1] & PAD_B) ++c1; }
        else if (rand8() < 46) ++c1;
        if (c0 > 250) c0 = 250;
        if (c1 > 250) c1 = 250;
        tug = (int)c1 - (int)c0;
        if (tug > 30) tug = 30;
        if (tug < -30) tug = -30;
        if ((t & 7) == 0) sfx_play(SFX_PUNCH);
        spr_text(96, 40, "MASH A+B", 3);
        spr_char(96, 52, '0' + c0 / 100, 0); spr_char(104, 52, '0' + (c0 / 10) % 10, 0); spr_char(112, 52, '0' + c0 % 10, 0);
        spr_char(136, 52, '0' + c1 / 100, 1); spr_char(144, 52, '0' + (c1 / 10) % 10, 1); spr_char(152, 52, '0' + c1 % 10, 1);
        spr_x = fx + tug; spr_y = (int)fy - cam_y - 8; spr_ptr = ms_cloud; spr_attr = (t & 4) ? 3 : 2; oam_meta();
        q = rand8();
        spr_x = fx + tug + (q & 31) - 16; spr_y = (int)fy - cam_y - 8 + ((q >> 3) & 31) - 16;
        spr_ptr = (q & 1) ? ms_fist : (q & 2) ? ms_foot : ms_star; spr_attr = (q & 3) ? 2 : 3; oam_meta();
        if ((t & 15) < 6) {
            q = (t >> 4) % 6;
            draw_char(fx + tug + ((t & 32) ? 18 : -18), (int)fy - cam_y - 2, pstyle[q], FR_FALL, (t & 32) ? 3 : 2, q < 3 ? 0 : 1);
        }
        draw_ent(GK0); draw_ent(GK1);
        draw_hud();
        wait_frame();
    }
    w = c0 > c1 ? 0 : c1 > c0 ? 1 : (rand8() & 1);
    l = 1 - w;
    n = 0;
    for (q = 0; q < 6; ++q) {
        if (pst[q] != S_HIDE) continue;
        pst[q] = S_NORM;
        px[q] = fx + ring_x[q]; py[q] = fy + ring_y[q];
        if (TEAM[q] == l) cand[n++] = q;
    }
    p = n ? cand[rand8() % n] : NONE;
    if (p != NONE) { pst[p] = S_FALL; ptm[p] = 250; }
    sfx_play(SFX_WHISTLE);
    for (t = 0; t < 70; ++t) {
        draw_all();
        spr_text(w ? 112 : 116, 40, tname[w], w);
        spr_text(108, 52, "WINS!", 3);
        wait_frame();
    }
    if (p != NONE) {
        peny = pen_y[l];
        px[REF] = 22; py[REF] = py[p]; pst[REF] = S_NORM; pstyle[REF] = ST_REF;
        for (t = 0; t < 250; ++t) {
            move_to(REF, px[p] > 40 ? px[p] - 14 : 24, py[p], 30);
            if (!pmove[REF]) break;
            follow_cam(py[REF]); draw_all();
            spr_text(100, 40, "REFEREE", 3);
            wait_frame();
        }
        pst[p] = S_ESCORT;
        for (t = 0; t < 250; ++t) {
            move_to(REF, 42, peny - 6, 22);
            move_to(p, 24, peny, 22);
            if (!pmove[REF] && !pmove[p]) break;
            follow_cam(py[REF]); draw_all();
            spr_text(96, 40, "PENALTY!", 3);
            wait_frame();
        }
        pst[p] = S_PEN; pent[p] = 240; px[p] = 24; py[p] = peny;
        for (t = 0; t < 40; ++t) {
            move_to(REF, 8, py[REF], 26);
            follow_cam(py[REF]); draw_all();
            wait_frame();
        }
        pst[REF] = S_HIDE;
    }
    /* winner restarts with the ball */
    q = w * 3; n = NONE;
    for (t = q; t < q + 3; ++t) if (pst[t] == S_NORM) { n = t; break; }
    if (n != NONE) { owner = n; last_touch = n; if (human(w)) ctrl[w] = n; }
    calc_chasers();
    gstate_pub = G_PLAY;
}

unsigned char lastfc;
unsigned int lagtotal, playframes;
void play_loop(void)
{
    unsigned char t;
    while (1) {
        gstate_pub = G_PLAY;
        if ((unsigned char)(fc - lastfc) > 1) ++lagtotal;
        lastfc = fc; ++playframes;
        if (debug_cmd) {
            if (debug_cmd == 1) { clock_sec = 3; clock_digits(); }
            else if (debug_cmd == 2) { heat = 40; fight_x = px[ctrl[0]]; fight_y = py[ctrl[0]]; }
            else if (debug_cmd == 3) { goal_flag = 1; last_touch = 0; }
            else if (debug_cmd == 4) { score[1] = score[0]; clock_sec = 2; clock_digits(); }
            else if (debug_cmd == 5) { goal_flag = 2; last_touch = 3; }
            debug_cmd = 0;
        }
        if (kpause) {
            if (--kpause == 0) sfx_play(SFX_WHISTLE);
            follow_cam(bpy);
            draw_all();
            if (kpause & 16) spr_text(92, 206, "KICK OFF", 3);
            wait_frame();
            continue;
        }
        if (owner != prev_owner) { prev_owner = owner; cpu_react = 10 + (rand8() & 7); }
        if (cpu_react) --cpu_react;
        if (chase_lock) --chase_lock;
        else if ((fc & 7) == 0) calc_chasers();
        for (t = 0; t < 2; ++t) if (human(t)) human_ctrl(t);
        for (t = 0; t < 6; ++t) {
            if (pst[t] != S_NORM) continue;
            if (human(TEAM[t]) && ctrl[TEAM[t]] == t) continue;
            ai(t);
        }
        update_players();
        update_goalies();
        update_ball();
        if (goal_flag) {
            t = goal_flag - 1;
            goal_scene(t);
            kickoff(1 - t);
            ppu_on();
            music_play(SONG_GAME);
            continue;
        }
        if (heat >= 10 && owner < 6) { fight(); continue; }
        if (++heat_div >= 64) { heat_div = 0; if (heat) --heat; }
        if (++clk_div >= TICK) {
            clk_div = 0;
            if (clock_sec) --clock_sec;
            clock_digits();
            if (!clock_sec) return;
        }
        follow_cam(bpy);
        draw_all();
        wait_frame();
    }
}

void intro(void)
{
    unsigned char t;
    gstate_pub = G_INTRO;
    music_stop();
    banner("WELCOME TO", "BARKHAMSTED,", "CONNECTICUT");
    wait_frames(20);
    voice_play(0);
    for (t = 0; t < 250; ++t) {
        wait_frame();
        if (t > 60 && !voice_busy()) break;
    }
    wait_frames(40);
}

void halftime(void)
{
    gstate_pub = G_HALF;
    sfx_play(SFX_WHISTLE);
    wait_frames(50);
    score_line(score[0], score[1]);
    banner("HALF TIME", line, "");
    music_play(SONG_SELECT);
    wait_or_start(200, 40);
}

void reset_pen(void)
{
    unsigned char q;
    for (q = 0; q < 6; ++q) { pst[q] = SLOT[q] == 2 ? S_OFF : S_NORM; pent[q] = 0; }
}

void start_half(unsigned char team)
{
    load_field();
    clock_sec = HALF_SECS; clk_div = 0; clock_digits();
    kickoff(team);
    ppu_on();
    music_play(SONG_GAME);
    sfx_play(SFX_WHISTLE);
}

unsigned char shootout(void)
{
    unsigned char kicks[2], kt, sh, shot, t, res, win, decided, keeper_h;
    signed char a, g;
    gstate_pub = G_SHOOT;
    banner("SHOOTOUT!", "FIVE KICKS EACH", "SUDDEN DEATH AFTER");
    music_play(SONG_TITLE);
    wait_or_start(150, 40);
    load_field();
    reset_pen();
    cam_y = 0; set_scroll();
    for (t = 0; t < NE; ++t) pst[t] = S_HIDE;
    so[0] = so[1] = 0; kicks[0] = kicks[1] = 0; kt = 0; win = 0; decided = 0;
    hud_mode = 1;
    ppu_on();
    while (!decided) {
        gstate_pub = G_SHOOT;
        sh = kt * 3 + (kicks[kt] & 1);
        pstyle[GK1] = roster[1 - kt][2];
        pst[sh] = S_NORM; px[sh] = 128; py[sh] = 152; set_face(sh, 0, -1); pmove[sh] = 0;
        pst[GK1] = S_NORM; px[GK1] = 128; py[GK1] = 46; set_face(GK1, 0, 1); pmove[GK1] = 0;
        owner = NONE; bx = 128 * 16; by = 142 * 16; bpx = 128; bpy = 142; bz = bvz = bvx = bvy = 0; ball_power = 0;
        a = 0; g = 0; shot = 0; t = 0;
        keeper_h = human(1 - kt);
        while (!shot) {
            if (human(kt)) {
                if (pad[kt] & PAD_LEFT) a = -1; else if (pad[kt] & PAD_RIGHT) a = 1;
                else if (pad[kt] & (PAD_UP | PAD_DOWN)) a = 0;
                if (padnew[kt] & PAD_B) shot = 1;
            } else if (t == 60) { a = (signed char)(rand8() % 3) - 1; shot = 1; }
            if (keeper_h) {
                if (pad[1 - kt] & PAD_LEFT) g = -1; else if (pad[1 - kt] & PAD_RIGHT) g = 1;
                else if (pad[1 - kt] & (PAD_UP | PAD_DOWN)) g = 0;
            }
            if (++t >= 250) shot = 1;
            draw_all();
            if (human(kt)) {
                spr_x = 128 + a * 30; spr_y = 22; spr_ptr = ms_arrow; spr_attr = kt; oam_meta();
                spr_text(88, 196, "AIM + B", 3);
            }
            spr_text(kt ? 104 : 108, 186, tname[kt], kt);
            wait_frame();
        }
        if (!keeper_h) g = (signed char)(rand8() % 3) - 1;
        kick_to(128 + a * 30, 26, 120);
        sfx_play(SFX_KICK);
        pst[sh] = S_KICK; ptm[sh] = 12;
        res = 2;
        for (t = 0; t < 80; ++t) {
            bx += bvx; by += bvy; bpx = bx >> 4; bpy = by >> 4;
            if (bpy < 30 && res == 1) { bvx = bvy = 0; }
            if (bpy > 200) { bvx = bvy = 0; }
            if (t > 3) {
                move_to(GK1, 128 + g * 28, 46, 48);
                if (g) { pst[GK1] = S_SLIDE; pfx[GK1] = g; pfy[GK1] = 0; pdir[GK1] = g < 0 ? D_LEFT : D_RIGHT; }
            }
            if (res == 2 && bpy <= 52) {
                if (g == a) { res = 0; bvy = -bvy / 3; bvx = (signed char)((rand8() & 31) - 16); sfx_play(SFX_CATCH); }
                else { res = 1; sfx_play(SFX_FENCE); }
            }
            if (pst[sh] == S_KICK && --ptm[sh] == 0) pst[sh] = S_NORM;
            draw_all();
            if (t > 20) spr_text(108, 100, res ? "GOAL!" : "SAVED", res ? 0 : 3);
            wait_frame();
        }
        if (res == 2) res = 1;
        so[kt] += res; ++kicks[kt];
        pst[sh] = S_HIDE;
        if (kicks[0] <= 5 && kicks[1] <= 5 && !(kicks[0] == 5 && kicks[1] == 5)) {
            if (so[0] > so[1] + (5 - kicks[1])) { decided = 1; win = 0; }
            else if (so[1] > so[0] + (5 - kicks[0])) { decided = 1; win = 1; }
        } else if (kicks[0] == kicks[1] && so[0] != so[1]) { decided = 1; win = so[0] > so[1] ? 0 : 1; }
        kt ^= 1;
    }
    pstyle[GK1] = roster[1][2];
    sfx_play(SFX_WHISTLE);
    wait_frames(60);
    hud_mode = 0;
    so_done = 1;
    return win;
}

#pragma code-name (pop)
#pragma code-name (push, "BANK1")
void victory(unsigned char w)
{
    int rx[3], ry[3], rvy[3];
    unsigned char rst[3], rt[3], q, t, all, said, e, after;
    gstate_pub = G_VICTORY;
    music_stop();
    ppu_off();
    bank_set(2);
    vram_adr(0x2000); vram_unrle_far(nt_bridge);
    pal_load(pal_bridge);
    pal_buf[19] = kitcol[w];
    score_line(score[0], score[1]);
    put_strc(2, line);
    if (so_done) {
        char* d = add_str(line, "SHOOTOUT ");
        d = add_num(d, so[0]); d = add_str(d, " - "); add_num(d, so[1]);
        put_strc(3, line);
    }
    reset_scroll();
    ppu_mask_v = 0x1A;
    ppu_on();
    music_play(SONG_VICTORY);
    for (q = 0; q < 3; ++q) { rx[q] = -(int)q * 40; ry[q] = 130 << 4; rst[q] = 1; rt[q] = 0; rvy[q] = 0; }
    said = 0; after = 0; t = 0;
    while (1) {
        ++t;
        all = 1;
        for (q = 0; q < 3; ++q) {
            e = roster[w][q];
            switch (rst[q]) {
            case 1:
                rx[q] += 2;
                if (rx[q] >= 146 + q * 30) { rst[q] = 2; rvy[q] = -44; }
                break;
            case 2:
                ++rx[q]; ry[q] += rvy[q]; rvy[q] += 3;
                if (ry[q] >= (186 << 4)) { rst[q] = 3; rt[q] = 0; sfx_play(SFX_SPLASH); }
                break;
            case 3:
                if (++rt[q] >= 28) rst[q] = 4;
                break;
            }
            if (rst[q] != 4) all = 0;
            if (rx[q] < 8 || rx[q] > 247) continue;
            if (rst[q] == 1) draw_char(rx[q], 130, e, (t & 4) ? FR_SRUN1 : FR_SRUN2, 3, 0);
            else if (rst[q] == 2) draw_char(rx[q], ry[q] >> 4, e, rvy[q] < 0 ? FR_CELEB : FR_DIVE, rvy[q] < 0 ? 0 : 3, 0);
            else if (rst[q] == 3) {
                spr_x = rx[q]; spr_y = 170; spr_ptr = (rt[q] & 8) ? ms_splash1 : ms_splash0; spr_attr = 1; oam_meta();
            } else {
                spr_x = rx[q]; spr_y = 166 + ((t >> 4) + q & 1); spr_ptr = head_meta[(e << 2)];
                spr_attr = style_pal[e] | 0x20; oam_meta();
            }
        }
        if (all && !said) {
            if (++after > 30) {
                said = 1; after = 0;
                music_stop();
                voice_play(1);
                vb_text(NTADR(9, 5), "WINNER IS YOU!");
            }
        } else if (said) {
            if (after < 255) ++after;
            if (after == 90) music_play(SONG_VICTORY);
            if (after > 60 && (padnew[0] & PAD_START)) break;
        }
        wait_frame();
    }
    ppu_mask_v = 0x1E;
}

#pragma code-name (pop)
#pragma code-name (push, "BANK0")
unsigned char match(void)
{
    unsigned char q, w;
    for (q = 0; q < 3; ++q) { pstyle[q] = roster[0][q]; pstyle[q + 3] = roster[1][q]; }
    pstyle[GK0] = roster[0][2]; pstyle[GK1] = roster[1][2]; pstyle[REF] = ST_REF;
    score[0] = score[1] = 0; heat = 0; hud_mode = 0; so_done = 0;
    reset_pen();
    intro();
    half = 1;
    start_half(0);
    play_loop();
    halftime();
    reset_pen();
    half = 2;
    start_half(1);
    play_loop();
    gstate_pub = G_HALF;
    sfx_play(SFX_WHISTLE);
    for (q = 0; q < 70; ++q) { draw_all(); wait_frame(); }
    if (score[0] == score[1]) w = shootout();
    else w = score[0] > score[1] ? 0 : 1;
    return w;
}

#pragma code-name (pop)
void main(void)
{
    unsigned char w;
    spr_alt = 3;
    depth_init();
    ppu_mask_v = 0x1E;
    while (1) {
        prg_bank(1);
        title_screen();
        select_screen();
        prg_bank(0);
        w = match();
        music_stop();
        prg_bank(1);
        victory(w);
    }
}
