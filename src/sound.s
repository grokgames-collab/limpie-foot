; Limpie Foot - tiny music/SFX/DPCM engine (runs from NMI)
.setcpu "6502"
.export snd_init, snd_update, _music_play, _music_stop, _sfx_play, _voice_play, _voice_busy
.import _song_table, _sfx_table, _period_lo, _period_hi, _voice_addr, _voice_len, _voice_rate

.segment "ZEROPAGE"
sptr:  .res 2
sptr2: .res 2
.segment "BSS"
mptl:  .res 4
mpth:  .res 4
mlpl:  .res 4
mlph:  .res 4
mtim:  .res 4
mvol:  .res 4
menv:  .res 4
mdec:  .res 4
mdut:  .res 4
mact:  .res 4
mrest: .res 4
mperl: .res 4
mperh: .res 4
mlast: .res 4
mnew:  .res 4
sfxl:  .res 4
sfxh:  .res 4
sfxn:  .res 4      ; frames remaining (index by channel; only 1 and 3 used)
sfx_pending: .res 1
mus_on: .res 1
mus_req: .res 1    ; $FF = none
voc_req: .res 1    ; $FF = none
sfx_q:  .res 4
sfx_w:  .res 1      ; written only by main
sfx_r:  .res 1      ; written only by NMI
cur_song: .res 1

.segment "CODE"
snd_init:
  lda #$FF
  sta mus_req
  sta voc_req
  lda #0
  sta sfx_w
  sta sfx_r
  lda #$0F
  sta $4015
  lda #$08
  sta $4001
  sta $4005
  lda #$30
  sta $4000
  sta $4004
  sta $400C
  lda #$80
  sta $4008
  lda #0
  sta mus_on
  ldx #3
@c: sta mact,x
  sta sfxn,x
  dex
  bpl @c
  rts

_music_stop:
  lda #0
  sta mus_on
  ldx #3
@c: sta mact,x
  dex
  bpl @c
silence:
  lda #$30
  sta $4000
  sta $4004
  sta $400C
  lda #$80
  sta $4008
  sta $400B
  rts

; ---- main-loop API: just queue the request (NMI-safe) ----
_music_play:
  sta mus_req
  rts
_sfx_play:
  ldx sfx_w
  sta sfx_q,x
  inx
  txa
  and #3
  cmp sfx_r
  beq @full           ; queue full: drop
  sta sfx_w
@full:
  rts
_voice_play:
  sta voc_req
  rts
_voice_busy:
  lda voc_req
  cmp #$FF
  bne @busy
  lda $4015
  and #$10
  ldx #0
  rts
@busy:
  lda #1
  ldx #0
  rts

; ---- the real work, called from snd_update (NMI) only ----
; A = song number
do_music_play:
  pha
  lda #0
  sta mus_on
  jsr silence
  pla
  asl a
  tax
  lda _song_table,x
  sta sptr2
  lda _song_table+1,x
  sta sptr2+1
  ldx #0
  ldy #0
@ch:
  lda (sptr2),y
  sta mptl,x
  sta mlpl,x
  iny
  lda (sptr2),y
  sta mpth,x
  sta mlph,x
  iny
  lda (sptr2),y
  sta mdut,x
  iny
  lda (sptr2),y
  sta mdec,x
  iny
  lda #1
  sta mtim,x
  sta mact,x
  lda #0
  sta mvol,x
  sta mrest,x
  lda #$FF
  sta mlast,x
  inx
  cpx #4
  bne @ch
  lda #1
  sta mus_on
  rts

; A = sfx number
do_sfx_play:
  asl a
  tax
  lda _sfx_table,x
  sta sptr2
  lda _sfx_table+1,x
  sta sptr2+1
  ldy #0
  lda (sptr2),y     ; channel
  tax
  iny
  lda (sptr2),y     ; frames
  sta sfxn,x
  lda sptr2
  clc
  adc #2
  sta sfxl,x
  lda sptr2+1
  adc #0
  sta sfxh,x
  lda #$FF
  sta mlast,x
  rts

; A = voice number
do_voice_play:
  tax
  lda #$0F
  sta $4015
  lda _voice_rate,x
  sta $4010
  lda #$40
  sta $4011
  lda _voice_addr,x
  sta $4012
  lda _voice_len,x
  sta $4013
  lda #$1F
  sta $4015
  rts



snd_update:
  lda mus_req
  cmp #$FF
  beq @nomus
  ldx #$FF
  stx mus_req
  jsr do_music_play
@nomus:
  lda voc_req
  cmp #$FF
  beq @novoc
  ldx #$FF
  stx voc_req
  jsr do_voice_play
@novoc:
  ldx sfx_r
  cpx sfx_w
  beq @nosfx
  lda sfx_q,x
  pha
  inx
  txa
  and #3
  sta sfx_r
  pla
  jsr do_sfx_play
  jmp @novoc
@nosfx:
  lda mus_on
  beq @sfx
  ldx #0
@chl:
  jsr chan_tick
  inx
  cpx #4
  bne @chl
@sfx:
  ldx #1
  jsr sfx_tick
  ldx #3
  jsr sfx_tick
  rts

; ---- music channel X
chan_tick:
  lda mact,x
  bne @a
  rts
@a:
  dec mtim,x
  beq @read
  jmp @env
@read:
  lda mptl,x
  sta sptr
  lda mpth,x
  sta sptr+1
  ldy #0
  lda (sptr),y
  cmp #$FF
  bne @nl
  lda mlpl,x
  sta mptl,x
  lda mlph,x
  sta mpth,x
  jmp @read
@nl:
  cmp #$FE
  bne @note
  lda #0
  sta mact,x
  jmp mute_ch
@note:
  pha
  iny
  lda (sptr),y
  sta mtim,x
  lda mptl,x
  clc
  adc #2
  sta mptl,x
  bcc @nc
  inc mpth,x
@nc:
  pla
  cmp #$60
  bne @on
  lda #1
  sta mrest,x
  lda #0
  sta mvol,x
  jmp @write
@on:
  pha
  lda #0
  sta mrest,x
  pla
  cpx #3
  beq @noise
  tay
  lda _period_lo,y
  sta mperl,x
  lda _period_hi,y
  sta mperh,x
  lda mdut,x
  and #$0F
  sta mvol,x
  jmp @newn
@noise:
  pha
  and #$0F
  sta mperl,x
  pla
  lsr a
  lsr a
  lsr a
  lsr a
  sta mvol,x
@newn:
  lda #1
  sta mnew,x
  lda mdec,x
  and #$0F
  sta menv,x
  jmp @write
@env:
  lda mdec,x
  and #$0F
  beq @write
  dec menv,x
  bne @write
  sta menv,x
  lda mdec,x
  lsr a
  lsr a
  lsr a
  lsr a
  sta sptr          ; min volume
  lda mvol,x
  cmp sptr
  beq @write
  bcc @write
  dec mvol,x
@write:
  lda sfxn,x
  beq @w2
  lda #0
  sta mnew,x
  rts
@w2:
  cpx #0
  bne @n1
  ; square 1
  lda mdut,x
  and #$C0
  ora #$30
  ora mvol,x
  sta $4000
  lda mperl,x
  sta $4002
  lda mperh,x
  cmp mlast,x
  beq @s1d
  sta mlast,x
  ora #$08
  sta $4003
@s1d:
  lda #0
  sta mnew,x
  rts
@n1:
  cpx #1
  bne @n2
  lda mdut,x
  and #$C0
  ora #$30
  ora mvol,x
  sta $4004
  lda mperl,x
  sta $4006
  lda mperh,x
  cmp mlast,x
  beq @s2d
  sta mlast,x
  ora #$08
  sta $4007
@s2d:
  lda #0
  sta mnew,x
  rts
@n2:
  cpx #2
  bne @n3
  lda mrest,x
  bne @tmute
  lda #$FF
  sta $4008
  lda mperl,x
  sta $400A
  lda mnew,x
  beq @td
  lda mperh,x
  ora #$08
  sta $400B
@td:
  lda #0
  sta mnew,x
  rts
@tmute:
  lda #$80
  sta $4008
  lda mnew,x
  beq @td
  sta $400B
  jmp @td
@n3:
  lda mvol,x
  ora #$30
  sta $400C
  lda mperl,x
  sta $400E
  lda mnew,x
  beq @nd
  lda #$08
  sta $400F
@nd:
  lda #0
  sta mnew,x
  rts

mute_ch:
  cpx #0
  bne @m1
  lda #$30
  sta $4000
  rts
@m1:
  cpx #1
  bne @m2
  lda #$30
  sta $4004
  rts
@m2:
  cpx #2
  bne @m3
  lda #$80
  sta $4008
  sta $400B
  rts
@m3:
  lda #$30
  sta $400C
  rts

; ---- sfx on channel X (1 = square2, 3 = noise)
sfx_tick:
  lda sfxn,x
  bne @go
  rts
@go:
  lda sfxl,x
  sta sptr
  lda sfxh,x
  sta sptr+1
  ldy #0
  cpx #1
  bne @nz
  lda (sptr),y
  sta $4004
  iny
  lda (sptr),y
  sta $4006
  iny
  lda (sptr),y
  cmp mlast,x
  beq @adv
  sta mlast,x
  sta $4007
  jmp @adv
@nz:
  lda (sptr),y
  sta $400C
  iny
  lda (sptr),y
  sta $400E
  iny
  lda mlast,x
  cmp #$FF
  bne @adv
  lda #$08
  sta $400F
  lda #0
  sta mlast,x
@adv:
  lda sfxl,x
  clc
  adc #3
  sta sfxl,x
  bcc @c
  inc sfxh,x
@c:
  dec sfxn,x
  bne @r
  ; finished: silence, force music to rewrite
  lda #$FF
  sta mlast,x
  lda #1
  sta mnew,x
  jsr mute_ch
@r:
  rts
