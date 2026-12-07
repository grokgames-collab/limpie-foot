; Limpie Foot - startup, NMI, PPU/pad/OAM helpers (ca65)
.setcpu "6502"
.export __STARTUP__ : absolute = 1
.export _unlock_flag, _gstate_pub, _debug_cmd
_unlock_flag = $0300
_gstate_pub  = $0301
_debug_cmd   = $0302

.importzp sp
.import _main, copydata, snd_init, snd_update
.import __RAM_START__

.exportzp _fc, _scroll_x, _scroll_y, _ppu_ctrl_v, _ppu_mask_v
.exportzp _dc_x, _dc_y, _dc_style, _dc_fr, _dc_view, _dc_pal
.export _draw_char_g, _move_to_g, _move_dir_g
.exportzp _mv_e, _mv_tx, _mv_ty, _mv_spd, _mv_mx, _mv_my
.import _px, _py, _pacc, _pmove, _pfx, _pfy, _pdir
.import _frame_hdx, _frame_hdy, _head_meta, _style_pal, _body_meta
.exportzp _spr_x, _spr_y, _spr_ptr, _spr_attr, _spr_tile, _oam_i, _spr_alt
.export _pad, _padnew, _vbuf, _vbuf_len, _vbuf_lock, _pal_buf, _pal_dirty
.export _ppu_wait_nmi, _ppu_off, _ppu_on, _vram_adr, _vram_put, _vram_unrle, _vram_str
.export _vram_unrle_far, _prg_bank, _pad_poll_all, _oam_meta, _oam_spr, _oam_clear, _oam_hide_rest, _bank_set, _rand8, _pal_load, _seed_rng

.segment "ZEROPAGE"
_fc:        .res 1
_scroll_x:  .res 1
_scroll_y:  .res 1
_ppu_ctrl_v: .res 1
_ppu_mask_v: .res 1
_spr_x:     .res 1
_spr_y:     .res 2
_spr_ptr:   .res 2
_spr_attr:  .res 1
_spr_alt:   .res 1   ; palette for metasprite entries flagged with attr bit 2 (shorts/socks)
mattr:      .res 1
wait_fc:    .res 1
oam_ready:  .res 1
_spr_tile:  .res 1
_oam_i:     .res 1
oam_full:   .res 1
ppu_on_flag: .res 1
rle_ptr:    .res 2
mty:        .res 1
mtx:        .res 1
mdx:        .res 1
p0t:        .res 1
p1t:        .res 1
p0s:        .res 1
p1s:        .res 1
rng:        .res 2
_dc_x: .res 1
_mv_e: .res 1
_mv_tx: .res 1
_mv_ty: .res 2
_mv_spd: .res 1
_mv_mx: .res 1
_mv_my: .res 1
mst: .res 1
mtmp: .res 2
_dc_y: .res 2
_dc_style: .res 1
_dc_fr: .res 1
_dc_view: .res 1
_dc_pal: .res 1
cur_prg:    .res 1

.segment "BSS"
_pad:       .res 2
_padnew:    .res 2
_vbuf:      .res 96
_vbuf_len:  .res 1
_vbuf_lock: .res 1
_pal_buf:   .res 32
_pal_dirty: .res 1

.segment "HEADER"
  .byte "NES", $1A
  .byte 8          ; 128KB PRG
  .byte 4          ; 32KB CHR
  .byte $10        ; mapper 1 (MMC1 / SKROM-style); mirroring set by MMC1 control
  .byte $00
  .byte 0,0,0,0,0,0,0,0

.segment "STARTUP"
reset:
  sei
  cld
  ldx #$40
  stx $4017
  ldx #$FF
  txs
  inx
  stx $2000
  stx $2001
  stx $4010
  bit $2002
@v1: bit $2002
  bpl @v1
  lda #0
  tax
@clr:
  sta $00,x
  sta $0100,x
  sta $0300,x
  sta $0400,x
  sta $0500,x
  sta $0600,x
  sta $0700,x
  inx
  bne @clr
  lda #$F0
@clro: sta $0200,x
  inx
  bne @clro
@v2: bit $2002
  bpl @v2
  ; MMC1: reset, control = horizontal mirroring, fix $C000, 8KB CHR
  lda #$80
  sta $8000
  lda #$0F
  jsr mmc1_ctrl
  lda #0
  jsr _bank_set
  lda #0
  jsr _prg_bank
  lda #$E1
  sta rng
  lda #$AC
  sta rng+1
  lda #<$0800
  sta sp
  lda #>$0800
  sta sp+1
  jsr copydata
  jsr snd_init
  lda #$88
  sta _ppu_ctrl_v
  sta $2000
  lda #$1E
  sta _ppu_mask_v
  jmp _main

nmi:
  pha
  txa
  pha
  tya
  pha
  lda ppu_on_flag
  beq @sound
  lda oam_ready          ; only DMA a finished OAM page: a lag frame keeps the last complete one
  beq @nodma
  lda #0
  sta $2003
  lda #2
  sta $4014
  lda #0
  sta oam_ready
@nodma:
  lda _vbuf_lock
  bne @novb
  ldx #0
@vbl:
  lda _vbuf,x
  beq @vbdone
  tay
  inx
  lda _vbuf,x
  sta $2006
  inx
  lda _vbuf,x
  sta $2006
  inx
@vbc:
  lda _vbuf,x
  sta $2007
  inx
  dey
  bne @vbc
  jmp @vbl
@vbdone:
  lda #0
  sta _vbuf
  sta _vbuf_len
@novb:
  lda _pal_dirty
  beq @nopal
  lda #$3F
  sta $2006
  lda #0
  sta $2006
  ldx #0
@pl:
  lda _pal_buf,x
  sta $2007
  inx
  cpx #32
  bne @pl
  lda #0
  sta _pal_dirty
@nopal:
  lda _ppu_ctrl_v
  sta $2000
  lda _scroll_x
  sta $2005
  lda _scroll_y
  sta $2005
  lda _ppu_mask_v
  sta $2001
@sound:
  jsr snd_update
  inc _fc
  pla
  tay
  pla
  tax
  pla
irq:
  rti

.segment "CODE"
_ppu_wait_nmi:          ; also counts lag: main loop took more than one frame since the last wait
  lda _fc
  cmp wait_fc
  beq @ok
  inc $0304              ; lag frame counter (debug/verification)
@ok:
  inc $0303              ; frames completed by the main loop
  ldx #1
  stx oam_ready
@w: cmp _fc
  beq @w
  lda _fc
  sta wait_fc
  rts

_ppu_off:
  lda #0
  sta ppu_on_flag
  jsr _ppu_wait_nmi
  lda #0
  sta $2001
  rts

_ppu_on:
  lda #1
  sta ppu_on_flag
  jmp _ppu_wait_nmi

; void __fastcall__ vram_adr(unsigned int)
_vram_adr:
  bit $2002
  stx $2006
  sta $2006
  rts

_vram_put:
  sta $2007
  rts

; void __fastcall__ vram_str(const char*)
_vram_str:
  sta rle_ptr
  stx rle_ptr+1
  ldy #0
@l: lda (rle_ptr),y
  beq @d
  sta $2007
  iny
  bne @l
@d: rts

; void __fastcall__ vram_unrle(const unsigned char*)
_vram_unrle:
  sta rle_ptr
  stx rle_ptr+1
  ldy #0
@loop:
  lda (rle_ptr),y
  jsr incp
  cmp #0
  beq @done
  bmi @run
  tax
@lit:
  lda (rle_ptr),y
  sta $2007
  jsr incp
  dex
  bne @lit
  jmp @loop
@run:
  and #$7F
  tax
  inx
  lda (rle_ptr),y
  jsr incp
@rp:
  sta $2007
  dex
  bne @rp
  jmp @loop
@done:
  rts
incp:
  inc rle_ptr
  bne @n
  inc rle_ptr+1
@n: rts

; void __fastcall__ pal_load(const unsigned char*)
_pal_load:
  sta rle_ptr
  stx rle_ptr+1
  ldy #31
@l: lda (rle_ptr),y
  sta _pal_buf,y
  dey
  bpl @l
  lda #1
  sta _pal_dirty
  rts

read_pads:
  lda #1
  sta $4016
  lda #0
  sta $4016
  ldx #8
@l:
  lda $4016
  and #3
  cmp #1
  rol p0t
  lda $4017
  and #3
  cmp #1
  rol p1t
  dex
  bne @l
  rts

_pad_poll_all:
  jsr read_pads
  ldy #4
@retry:
  lda p0t
  sta p0s
  lda p1t
  sta p1s
  jsr read_pads
  lda p0t
  cmp p0s
  bne @again
  lda p1t
  cmp p1s
  beq @ok
@again:
  dey
  bne @retry
@ok:
  lda _pad
  eor #$FF
  and p0t
  sta _padnew
  lda p0t
  sta _pad
  lda _pad+1
  eor #$FF
  and p1t
  sta _padnew+1
  lda p1t
  sta _pad+1
  rts

_oam_clear:
  lda #0
  sta _oam_i
  sta oam_full
  rts

_oam_hide_rest:
  lda oam_full
  bne @d
  ldx _oam_i
  lda #$F0
@l: sta $0200,x
  inx
  inx
  inx
  inx
  bne @l
@d: rts

; single sprite: spr_x, spr_y (low byte = screen y), spr_tile, spr_attr
_oam_spr:
  lda oam_full
  bne @d
  ldx _oam_i
  lda _spr_y
  sec
  sbc #1
  sta $0200,x
  lda _spr_tile
  sta $0201,x
  lda _spr_attr
  sta $0202,x
  lda _spr_x
  sta $0203,x
  txa
  clc
  adc #4
  sta _oam_i
  bne @d
  lda #1
  sta oam_full
@d: rts

; metasprite: spr_x (u8 centre), spr_y (s16 screen), spr_ptr, spr_attr (OR)
_oam_meta:
  lda oam_full
  beq @go
  rts
@go:
  lda _spr_y+1
  bne @slow
  lda _spr_y
  cmp #16
  bcc @slow
  cmp #216
  bcs @slow
  sbc #0             ; carry clear here -> A = y-1
  sta mty
  lda _spr_x
  cmp #16
  bcc @slow
  cmp #240
  bcs @slow
  ldy #0
  ldx _oam_i
@fl:
  lda (_spr_ptr),y
  cmp #$80
  beq @fdone
  clc
  adc _spr_x
  sta $0203,x
  iny
  lda (_spr_ptr),y
  clc
  adc mty
  sta $0200,x
  iny
  lda (_spr_ptr),y
  sta $0201,x
  iny
  jsr meta_attr
  sta $0202,x
  iny
  inx
  inx
  inx
  inx
  bne @fl
  lda #1
  sta oam_full
@fdone:
  stx _oam_i
  rts
@slow:
  ldy #0
@loop:
  lda (_spr_ptr),y
  cmp #$80
  beq @done
  sta mdx
  iny
  lda (_spr_ptr),y
  ldx #0
  cmp #$80
  bcc @pos
  ldx #$FF
@pos:
  clc
  adc _spr_y
  sta mty
  txa
  adc _spr_y+1
  bne @skip
  lda mty
  cmp #239
  bcs @skip
  lda mdx
  ldx #0
  cmp #$80
  bcc @pos2
  ldx #$FF
@pos2:
  clc
  adc _spr_x
  sta mtx
  txa
  adc #0
  bne @skip
  iny
  ldx _oam_i
  lda mty
  sec
  sbc #1
  sta $0200,x
  lda (_spr_ptr),y
  sta $0201,x
  iny
  jsr meta_attr
  sta $0202,x
  iny
  lda mtx
  sta $0203,x
  txa
  clc
  adc #4
  sta _oam_i
  bne @loop
  lda #1
  sta oam_full
@done:
  rts
@skip:
  iny
  iny
  iny
  jmp @loop

; entry attr -> OAM attr.  Bit 2 set: use spr_alt as the palette (keeps flip bits and spr_attr priority)
meta_attr:
  lda (_spr_ptr),y
  and #$04
  bne @alt
  lda (_spr_ptr),y
  ora _spr_attr
  rts
@alt:
  lda (_spr_ptr),y
  and #$C0
  ora _spr_alt
  sta mattr
  lda _spr_attr
  and #$20
  ora mattr
  rts

; ---- depth order for the 9 match entities (front-most = lowest on screen first) ----
; key = py>>1 | 1 (0 = hidden/off); one bubble pass per frame; dnum = visible count;
; dcrowd = 1 when 5 visible entities fall within 32px vertically (more than 8 sprites on a line)
.export _depth_sort, _dord, _dnum, _dcrowd
.import _py, _pst
.segment "BSS"
_dord:   .res 9
_dnum:   .res 1
_dcrowd: .res 1
dkey:    .res 9
dtmp:    .res 1
.segment "CODE"
_depth_init:
.export _depth_init
  ldx #8
@i: txa
  sta _dord,x
  dex
  bpl @i
  rts
_depth_sort:
  ldx #8
@k: lda _pst,x
  cmp #6
  beq @z
  cmp #9
  beq @z
  txa
  asl a
  tay
  lda _py+1,y
  lsr a
  lda _py,y
  ror a
  ora #1
  sta dkey,x
  jmp @n
@z: lda #0
  sta dkey,x
@n: dex
  bpl @k
  ldx #0
@b: ldy _dord,x
  lda dkey,y
  sta dtmp
  ldy _dord+1,x
  lda dkey,y
  cmp dtmp
  bcc @nx
  beq @nx
  lda _dord,x
  sta dtmp
  tya
  sta _dord,x
  lda dtmp
  sta _dord+1,x
@nx: inx
  cpx #8
  bne @b
  ldx #0
@c: ldy _dord,x
  lda dkey,y
  beq @cd
  inx
  cpx #9
  bne @c
@cd: stx _dnum
  lda #0
  sta _dcrowd
  ldx #0
@cr: txa
  clc
  adc #4
  cmp _dnum
  bcs @done
  ldy _dord,x
  lda dkey,y
  sta dtmp
  ldy _dord+4,x
  lda dkey,y
  eor #$FF
  sec
  adc dtmp
  cmp #16
  bcs @nc
  lda #1
  sta _dcrowd
  rts
@nc: inx
  jmp @cr
@done:
  rts

_draw_char_g:
  ldx _dc_fr
  lda _frame_hdx,x
  ldy _dc_view
  cpy #3
  bne @nf
  eor #$FF
  clc
  adc #1
@nf:
  clc
  adc _dc_x
  sta _spr_x
  lda _frame_hdy,x
  sec
  sbc #32
  clc
  adc _dc_y
  sta _spr_y
  lda _dc_y+1
  adc #$FF
  sta _spr_y+1
  lda _dc_style
  asl a
  asl a
  clc
  adc _dc_view
  asl a
  tay
  lda _head_meta,y
  sta _spr_ptr
  lda _head_meta+1,y
  sta _spr_ptr+1
  ldy _dc_style
  lda _style_pal,y
  sta _spr_attr
  jsr _oam_meta
  lda _dc_x
  sta _spr_x
  lda _dc_y
  sec
  sbc #16
  sta _spr_y
  lda _dc_y+1
  sbc #0
  sta _spr_y+1
  lda _dc_fr
  asl a
  ldx _dc_view
  cpx #3
  bne @b
  ora #1
@b:
  asl a
  tay
  lda _body_meta,y
  sta _spr_ptr
  lda _body_meta+1,y
  sta _spr_ptr+1
  lda _dc_pal
  sta _spr_attr
  jmp _oam_meta

_move_to_g:
  ldx _mv_e
  lda #0
  sta _mv_mx
  sta _mv_my
  lda _px,x
  clc
  adc #3
  bcs @x2
  cmp _mv_tx
  bcs @x2
  lda #1
  sta _mv_mx
  jmp @ydo
@x2:
  lda _mv_tx
  clc
  adc #3
  bcs @ydo
  cmp _px,x
  bcs @ydo
  lda #$FF
  sta _mv_mx
@ydo:
  txa
  asl a
  tay
  lda _py,y
  clc
  adc #3
  sta mtmp
  lda _py+1,y
  adc #0
  sta mtmp+1
  lda mtmp
  cmp _mv_ty
  lda mtmp+1
  sbc _mv_ty+1
  bcs @y2
  lda #1
  sta _mv_my
  jmp _move_dir_g
@y2:
  lda _mv_ty
  clc
  adc #3
  sta mtmp
  lda _mv_ty+1
  adc #0
  sta mtmp+1
  lda mtmp
  cmp _py,y
  lda mtmp+1
  sbc _py+1,y
  bcs @yd
  lda #$FF
  sta _mv_my
@yd:
  jmp _move_dir_g

_move_dir_g:
  ldx _mv_e
  lda #0
  sta _pmove,x
  lda _mv_mx
  ora _mv_my
  bne @go
  rts
@go:
  lda _pacc,x
  clc
  adc _mv_spd
  pha
  and #15
  sta _pacc,x
  pla
  lsr a
  lsr a
  lsr a
  lsr a
  sta mst
  lda #1
  sta _pmove,x
  lda _mv_mx
  sta _pfx,x
  lda _mv_my
  sta _pfy,x
  lda _mv_mx
  beq @vert
  bmi @left
  lda #3
  sta _pdir,x
  lda #236
  sec
  sbc mst
  cmp _px,x
  bcc @ydir
  beq @ydir
  lda _px,x
  clc
  adc mst
  sta _px,x
  jmp @ydir
@left:
  lda #2
  sta _pdir,x
  lda #20
  clc
  adc mst
  cmp _px,x
  bcs @ydir
  lda _px,x
  sec
  sbc mst
  sta _px,x
  jmp @ydir
@vert:
  lda _mv_my
  bmi @up
  lda #0
  sta _pdir,x
  jmp @ydir
@up:
  lda #1
  sta _pdir,x
@ydir:
  txa
  asl a
  tay
  lda _mv_my
  beq @done
  bmi @yup
  lda #<444
  sec
  sbc mst
  sta mtmp
  lda #>444
  sbc #0
  sta mtmp+1
  lda _py,y
  cmp mtmp
  lda _py+1,y
  sbc mtmp+1
  bcs @done
  lda _py,y
  clc
  adc mst
  sta _py,y
  lda _py+1,y
  adc #0
  sta _py+1,y
  rts
@yup:
  lda #40
  clc
  adc mst
  cmp _py,y
  lda #0
  sbc _py+1,y
  bcs @done
  lda _py,y
  sec
  sbc mst
  sta _py,y
  lda _py+1,y
  sbc #0
  sta _py+1,y
@done:
  rts

_bank_set:          ; CHR 8KB bank (written as 4KB index*2)
  asl a
  sta $A000
  lsr a
  sta $A000
  lsr a
  sta $A000
  lsr a
  sta $A000
  lsr a
  sta $A000
  rts
; nametable data lives in PRG bank 2: map it, decode, map the caller's bank back
_vram_unrle_far:
  pha
  txa
  pha
  lda cur_prg
  pha
  lda #2
  jsr prg_raw
  pla
  sta cur_prg
  pla
  tax
  pla
  jsr _vram_unrle
  lda cur_prg
  jmp prg_raw
_prg_bank:          ; 16KB bank at $8000
  sta cur_prg
prg_raw:
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  lsr a
  sta $E000
  rts
mmc1_ctrl:
  sta $8000
  lsr a
  sta $8000
  lsr a
  sta $8000
  lsr a
  sta $8000
  lsr a
  sta $8000
  rts

_rand8:
  ldy #8
  lda rng
@l: asl a
  rol rng+1
  bcc @n
  eor #$39
@n: dey
  bne @l
  sta rng
  ldx #0
  rts

_seed_rng:
  eor rng+1
  sta rng+1
  bne @ok
  inc rng+1
@ok: rts

.segment "VECTORS"
  .word nmi, reset, irq
