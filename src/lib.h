#ifndef LIB_H
#define LIB_H
#define PAD_A      0x80
#define PAD_B      0x40
#define PAD_SELECT 0x20
#define PAD_START  0x10
#define PAD_UP     0x08
#define PAD_DOWN   0x04
#define PAD_LEFT   0x02
#define PAD_RIGHT  0x01

extern unsigned char fc, scroll_x, scroll_y, ppu_ctrl_v, ppu_mask_v;
#pragma zpsym("fc")
#pragma zpsym("scroll_x")
#pragma zpsym("scroll_y")
#pragma zpsym("ppu_ctrl_v")
#pragma zpsym("ppu_mask_v")
extern unsigned char spr_x, spr_attr, spr_tile, oam_i;
extern int spr_y;
extern const unsigned char* spr_ptr;
#pragma zpsym("spr_x")
#pragma zpsym("spr_y")
#pragma zpsym("spr_ptr")
#pragma zpsym("spr_attr")
extern unsigned char spr_alt;
#pragma zpsym("spr_alt")
#pragma zpsym("spr_tile")
#pragma zpsym("oam_i")
extern unsigned char dc_x, dc_style, dc_fr, dc_view, dc_pal;
extern int dc_y;
#pragma zpsym("dc_x")
#pragma zpsym("dc_y")
#pragma zpsym("dc_style")
#pragma zpsym("dc_fr")
#pragma zpsym("dc_view")
#pragma zpsym("dc_pal")
void draw_char_g(void);
extern unsigned char mv_e, mv_tx, mv_spd;
extern signed char mv_mx, mv_my;
extern unsigned int mv_ty;
#pragma zpsym("mv_e")
#pragma zpsym("mv_tx")
#pragma zpsym("mv_spd")
#pragma zpsym("mv_mx")
#pragma zpsym("mv_my")
#pragma zpsym("mv_ty")
void move_to_g(void);
void move_dir_g(void);
extern unsigned char pad[2], padnew[2];
extern unsigned char vbuf[96], vbuf_len, vbuf_lock;
extern unsigned char pal_buf[32], pal_dirty;
extern unsigned char unlock_flag, gstate_pub, debug_cmd;

void ppu_wait_nmi(void);
void ppu_off(void);
void ppu_on(void);
void __fastcall__ vram_adr(unsigned int a);
void __fastcall__ vram_put(unsigned char v);
void __fastcall__ vram_unrle(const unsigned char* p);
void __fastcall__ vram_unrle_far(const unsigned char* p);
void __fastcall__ vram_str(const char* s);
void __fastcall__ pal_load(const unsigned char* p);
void pad_poll_all(void);
void oam_meta(void);
void oam_spr(void);
void oam_clear(void);
void oam_hide_rest(void);
void __fastcall__ bank_set(unsigned char b);
void __fastcall__ prg_bank(unsigned char b);
unsigned char rand8(void);
void __fastcall__ seed_rng(unsigned char s);
void __fastcall__ music_play(unsigned char s);
void music_stop(void);
void __fastcall__ sfx_play(unsigned char s);
void __fastcall__ voice_play(unsigned char v);
unsigned char voice_busy(void);
#define NTADR(x,y) (0x2000 + ((unsigned int)(y) << 5) + (x))
#endif
