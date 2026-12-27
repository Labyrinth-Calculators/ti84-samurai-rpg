; =====================================================================
;  BLADE OF THE NINE ONI
;  A top-down action adventure for the TI-84 Plus / TI-84 Plus Silver
;  Edition (also TI-83 Plus).  No shell needed:  Asm(prgmONIBLADE)
;
;  This program is the engine. Each stage lives in its own AppVar,
;  ONIST1 .. ONIST9 (they may sit in Archive). The game keeps its save
;  in the AppVar ONISAVE and borrows a work AppVar, ONITMP, while it runs.
;
;  Assembler: pasmo (raw binary), packaged to .8xp by tools/build.py
; =====================================================================

GBUF        equ $9340           ; plotSScreen, 768 bytes, our draw buffer
VARS        equ $9872           ; appBackUpScreen, 768 bytes free RAM
OP1         equ $8478
COLOR       equ 0               ; the shared .inc files are built for black and white
KEYWAIT     equ 8               ; keypad settling time at 6 MHz

; ---- OS entry points (bcall = rst 28h + address)
_ClrLCDFull equ $4540
_GrBufClr   equ $4BD0
_HomeUp     equ $4558
_ChkFindSym equ $42F1
_CreateAppVar equ $4E6A
_DelVarArc  equ $4FC6
_MemChk     equ $42E5
_InsertMem  equ $42F7
_PutS       equ $450A
_NewLine    equ $452E
asm_prgm_size equ $89EC         ; how much RAM Asm( gave this program

; Asm( runs at most 8 KB. The first SPLIT bytes go in the program; the
; rest (art and text) is the AppVar ONIDATA, copied in behind it at start.
SPLIT       equ 8100
DATA_AT     equ $9D95+SPLIT

            include "vars.inc"

            org $9D93
            db $BB,$6D          ; AsmPrgm token

start:
            di
            ld hl,VARS
            ld de,VARS+1
            ld bc,767
            ld (hl),0
            ldir
            ld (savesp),sp
            xor a
            out ($20),a         ; CPU at 6 MHz (SE / 84+); timing assumes it
            ld a,$01            ; LCD: 8-bit mode
            call lcd_cmd
            ld a,$05            ; LCD: auto-increment rows (X)
            call lcd_cmd
            ld a,r
            or 1
            ld l,a
            ld h,$5A
            ld (rng),hl
            call load_data
            call init_files
            ld hl,(savep)
            ld de,gs
            ld bc,GS_SIZE
            ldir

; ===================================================================== title
title:
            xor a
            ld (in_game),a
            call clr_gbuf
            ld hl,title_logo        ; big "BLADE" logo, 12 rows
            ld de,GBUF+12*3
            ld bc,12*12
            ldir
            call draw_border
            ld hl,txt_title2
            ld de,$1210             ; x=18 y=16
            call draw_str
            ld hl,player_0
            ld a,16
            ld e,24
            call putspr
            ld hl,bell
            ld a,74
            ld e,24
            call putspr
            ld hl,txt_bells
            ld de,$1F1A             ; x=31 y=26
            call draw_str
            ld a,(gs_bells)
            ld de,$3B1A             ; x=59
            call draw_num1
            ld hl,txt_gems
            ld de,$1F21             ; x=31 y=33
            call draw_str
            ld hl,(gs_gems)
            ld de,$3721             ; x=55
            call draw_num3
            ld hl,txt_title3
            ld de,$062A             ; x=6 y=42
            call draw_str
            ld hl,txt_title4
            ld de,$0631
            call draw_str
            ld hl,txt_title5
            ld de,$0638
            call draw_str
            call lcd_copy
            call read_keys
title_wait:
            call read_keys
            call frame_delay
            call rand               ; stir the random generator
            ld a,(newkeys)
            bit K_2ND,a
            jr nz,title_play
            bit K_MODE,a
            jr nz,title_new
            jr title_wait
            include "flow.inc"

; ===================================================================== files
; Find or make ONISAVE, make the work AppVar ONITMP
init_files:
            ld hl,name_tmp          ; left over from a crash? remove it
            call find_var
            jr c,if_1
            rst $28
            dw _DelVarArc
if_1:       ld hl,name_save
            call find_var
            jr nc,if_have
            ld hl,GS_SIZE
            call create_var
            inc de
            inc de
            ld (savep),de
            ld h,d
            ld l,e
            ld b,GS_SIZE
if_z:       ld (hl),0
            inc hl
            djnz if_z
            jr if_tmp
if_have:    ld a,b
            or a
            ld hl,txt_unarc
            jp nz,fatal
            ex de,hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            ld (savep),hl
            push hl
            ld hl,GS_SIZE-1
            or a
            sbc hl,bc
            pop hl
            jr c,if_tmp             ; full size: use it
            ld de,gs                ; an older, shorter save: copy it out,
            ldir                    ; make a new one and copy it back
            ld hl,name_save
            call find_var
            rst $28
            dw _DelVarArc
            ld hl,name_save
            call find_var
            ld hl,GS_SIZE
            call create_var
            inc de
            inc de
            ld (savep),de
            ld hl,gs
            ld bc,GS_SIZE
            ldir
if_tmp:     ld hl,name_tmp
            call find_var
            ld hl,MAXSTAGE
            call create_var
            inc de
            inc de
            ld (sbase),de
            ret

; hl = name (type byte + name + 0, 9 bytes) -> OP1, then look it up
find_var:
            ld de,OP1
            ld bc,9
            ldir
            rst $28
            dw _ChkFindSym
            ret

; hl = size, name in OP1. -> de = new variable (size word first)
create_var:
            push hl
            rst $28
            dw _MemChk
            pop de
            push de
            or a
            sbc hl,de
            jr c,cv_low
            ld de,200
            sbc hl,de
            jr c,cv_low
            pop hl
            rst $28
            dw _CreateAppVar
            ret
cv_low:     pop hl
            ld hl,txt_lowram
            ; fall into fatal

fatal:                              ; show a message, then leave
            call msg_screen
            jp quit

; copy the stage AppVar ONISTn (n = gs_stage) into ONITMP
load_stage:
            ld hl,name_stage
            ld de,OP1
            ld bc,9
            ldir
            ld a,(gs_stage)
            add a,'0'
            ld (OP1+6),a
            rst $28
            dw _ChkFindSym
            ld hl,txt_missing
            jp c,fatal
            ld a,b
            or a
            jr z,ls_ram
            ld (fl_page),a          ; archived: read it out of Flash
            ex de,hl
            ld de,scratch
            ld bc,10                ; flag, size, type, type2, ver, addr, page, len
            call fl_copy
            ld a,(scratch+9)        ; name length
            ld c,a
            ld b,0
            ld de,scratch
            call fl_copy            ; skip the name
            ld de,scratch
            ld bc,2
            call fl_copy            ; data size
            ld bc,(scratch)
            call ls_size
            ld de,(sbase)
            call fl_copy
            jr ls_reloc
ls_ram:     ex de,hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            call ls_size
            ld de,(sbase)
            ldir
ls_reloc:   ld ix,(sbase)           ; make the header pointers absolute
            ld a,(ix+0)
            cp 'O'
            ld hl,txt_missing
            jp nz,fatal
            ld de,40
            add ix,de
            ld b,NPTRS
lr_rel:     ld l,(ix+0)
            ld h,(ix+1)
            ld de,(sbase)
            add hl,de
            ld (ix+0),l
            ld (ix+1),h
            inc ix
            inc ix
            djnz lr_rel
            ld hl,(sbase)
            ld de,stg
            ld bc,SH_SIZE
            ldir
            xor a
            ld (pulse_st),a
            ret
ls_size:    push hl                 ; bc = size: must fit in ONITMP
            ld hl,MAXSTAGE
            or a
            sbc hl,bc
            pop hl
            ret nc
            ld hl,txt_missing
            jp fatal

; copy bc bytes from Flash page (fl_page), address hl ($4000-$7FFF), to de
; hl and fl_page move along, crossing into the next page when needed
fl_copy:
            ld a,b
            or c
            ret z
            in a,($06)
            ld (fl_save),a
            ld a,(fl_page)
            out ($06),a
fc_loop:    ld a,(hl)
            ld (de),a
            inc de
            inc hl
            bit 7,h
            jr z,fc_ok
            ld h,$40
            ld a,(fl_page)
            inc a
            ld (fl_page),a
            out ($06),a
fc_ok:      dec bc
            ld a,b
            or c
            jr nz,fc_loop
            ld a,(fl_save)
            out ($06),a
            ret

; Grow this program's RAM and copy the AppVar ONIDATA in at DATA_AT.
; The OS frees it all on exit, since asm_prgm_size covers it.
load_data:
            ld hl,(asm_prgm_size)
            ld de,SPLIT
            or a
            sbc hl,de
            ld hl,os_bad
            jp c,ld_fail            ; not run with Asm( as expected
            rst $28
            dw _MemChk
            ld de,DATA_LEN+400
            or a
            sbc hl,de
            ld hl,os_lowram
            jr c,ld_fail
            ld hl,name_data         ; find it before growing anything
            call find_var
            ld hl,os_nodata
            jr c,ld_fail
            ld hl,(asm_prgm_size)   ; insert right after what Asm( made
            ld de,$9D95
            add hl,de
            ex de,hl
            ld hl,DATA_LEN
            rst $28
            dw _InsertMem
            ld hl,(asm_prgm_size)
            ld de,DATA_LEN
            add hl,de
            ld (asm_prgm_size),hl
            ld hl,name_data         ; look again: the insert moved it
            call find_var
            ld a,b
            or a
            jr z,ld_ram
            ld (fl_page),a          ; archived
            ex de,hl
            ld de,scratch
            ld bc,10
            call fl_copy
            ld a,(scratch+9)
            ld c,a
            ld b,0
            ld de,scratch
            call fl_copy
            ld de,scratch
            ld bc,2
            call fl_copy
            call ld_chk
            ld de,DATA_AT
            jp fl_copy
ld_ram:     ex de,hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (scratch),de
            call ld_chk
            ld de,DATA_AT
            ldir
            ret
ld_chk:     ld bc,(scratch)         ; size must match this program
            push hl
            ld hl,DATA_LEN
            or a
            sbc hl,bc
            pop hl
            ret z
            ld hl,os_nodata
ld_fail:    ld (osmsg),hl
            jp quit

os_bad:     db "RUN WITH Asm(",0
os_lowram:  db "NEED MORE FREE RAM",0
os_nodata:  db "SEND ONIDATA TOO",0
name_data:  db $15,"ONIDATA",0

name_save:  db $15,"ONISAVE",0
name_tmp:   db $15,"ONITMP",0,0
name_stage: db $15,"ONIST1",0,0

; ---------------------------------------------------------------------
quit_save:                          ; CLEAR during play: save and quit
            xor a
            ld (gs_rvalid),a
            ld a,(stg_broom)        ; not in a shut boss arena: lantern then
            ld b,a
            ld a,(roomidx)
            cp b
            jr nz,qs_ok
            ld a,(f_shut)
            or a
            jr z,qs_ok
            ld a,(gs_boss)
            or a
            jr z,qs_sv
qs_ok:      ld a,1
            ld (gs_rvalid),a
            ld a,(roomidx)
            ld (gs_rroom),a
            ld a,(px)
            ld (gs_rx),a
            ld a,(py)
            ld (gs_ry),a
            ld a,(php)
            ld (gs_rhp),a
qs_sv:      call save_game
quit:
            ld sp,(savesp)
            ld a,$FF
            out ($01),a
            ld hl,name_tmp          ; give back the work AppVar
            call find_var
            jr c,q_1
            rst $28
            dw _DelVarArc
q_1:        im 1
            ei
            rst $28
            dw _GrBufClr
            rst $28
            dw _ClrLCDFull
            rst $28
            dw _HomeUp
            set 0,(iy+3)            ; graph screen needs redraw
            res 4,(iy+9)            ; clear ON-key break flag
            ld hl,(osmsg)
            ld a,h
            or l
            ret z
            rst $28
            dw _PutS
            rst $28
            dw _NewLine
            ret

            include "engine.inc"

; ===================================================================== drawing
render:
            call draw_tiles
            call draw_ents
            call draw_player
            call dark_cover
            call draw_hud
            call draw_wind
            jp lcd_copy

draw_tiles:
            ld hl,remap             ; tiles that are about to swap flicker
            xor a
dtr_l:      ld (hl),a
            inc hl
            inc a
            cp 16
            jr nz,dtr_l
            ld a,(stg_pulse)
            or a
            jr z,dt_go
            ld b,a
            ld a,(frame)
            add a,20
            and b
            cp 20
            jr nc,dt_go
            ld a,(frame)
            and 2
            jr z,dt_go
            ld a,12
            ld (remap+11),a
            dec a
            ld (remap+12),a
dt_go:      ld hl,room
            ld de,GBUF+96
            ld c,7
dt_row:     ld b,12
dt_col:     push bc
            ld a,(hl)
            inc hl
            push hl
            ld hl,remap
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld bc,(stg_tgfx)
            add hl,bc
            push de
            ld b,8
dt_px:      ld a,(hl)
            ld (de),a
            inc hl
            ld a,e
            add a,12
            ld e,a
            adc a,d
            sub e
            ld d,a
            djnz dt_px
            pop de
            inc de
            pop hl
            pop bc
            djnz dt_col
            push hl
            ld hl,84
            add hl,de
            ex de,hl
            pop hl
            dec c
            jr nz,dt_row
            ret

; dark rooms: black everywhere but a window around Jenkin
dark_cover:
            ld a,(dark)
            or a
            ret z
            ld a,(px)
            sub 12
            jr nc,dk_1
            xor a
dk_1:       rrca
            rrca
            rrca
            and $1F
            ld (dk_c0),a
            ld a,(px)
            add a,19
            rrca
            rrca
            rrca
            and $1F
            ld (dk_c1),a
            ld a,(py)
            sub 12
            jr nc,dk_2
            xor a
dk_2:       ld (dk_r0),a
            ld a,(py)
            add a,20
            ld (dk_r1),a
            ld hl,GBUF+96
            ld c,8                  ; y
dk_row:     ld e,0                  ; e = 1: this row is inside the light
            ld a,(dk_r0)
            ld d,a
            ld a,c
            cp d
            jr c,dk_rs
            ld a,(dk_r1)
            ld d,a
            ld a,c
            cp d
            jr nc,dk_rs
            inc e
dk_rs:      ld b,0                  ; column
dk_col:     ld a,e
            or a
            jr z,dk_fill
            ld a,(dk_c0)
            ld d,a
            ld a,b
            cp d
            jr c,dk_fill
            ld a,(dk_c1)
            ld d,a
            ld a,b
            cp d
            jr z,dk_skip
            jr c,dk_skip
dk_fill:    ld (hl),$FF
dk_skip:    inc hl
            inc b
            ld a,b
            cp 12
            jr nz,dk_col
            inc c
            ld a,c
            cp 64
            jr nz,dk_row
            ret

; streaks across the screen while a gust blows
draw_wind:
            ld a,(rprops)
            bit 5,a
            ret z
            ld a,(frame)
            and 127
            cp 48
            ret nc
            ld a,(rprops)
            rlca
            rlca
            and 3
            ld (tmp1),a
            ld b,3
dw_l:       push bc
            ld a,b
            add a,a
            add a,a
            add a,a
            add a,a                 ; 16 * k
            ld c,a
            ld a,(frame)
            add a,a
            add a,a
            ld e,a
            ld a,(tmp1)
            and 1                   ; up / left: the other way
            ld a,e
            jr z,dw_f
            neg
dw_f:       add a,c
            add a,c
            add a,c
            ld e,a                  ; moving position
            ld a,(tmp1)
            cp 2
            jr c,dw_v
            ld a,e                  ; sideways wind: horizontal dashes
            and 63
            add a,14
            ld b,a
            ld a,c
            add a,6
            ld c,a
            ld d,6
            call hline
            jr dw_n
dw_v:       ld a,c                  ; up/down wind: vertical dashes
            add a,c
            add a,8
            ld b,a
            ld a,e
            and 31
            add a,14
            ld c,a
            ld d,5
            call vline
dw_n:       pop bc
            djnz dw_l
            ret

draw_hud:
            ld hl,GBUF
            ld b,96
            xor a
dh_clr:     ld (hl),a
            inc hl
            djnz dh_clr
            ld a,(gs_maxhp)
            ld b,a
            ld c,0                  ; heart number
            ld d,0                  ; x
dh_heart:   push bc
            push de
            ld hl,php
            ld a,c
            cp (hl)
            ld hl,hud_full
            jr c,dh_draw
            ld hl,hud_empty
dh_draw:    ld a,d
            ld e,1
            call putspr
            pop de
            pop bc
            ld a,d
            add a,7
            ld d,a
            inc c
            djnz dh_heart
            ld hl,gem
            ld a,63
            ld e,1
            call putspr
            ld hl,(gs_gems)
            ld de,$4602             ; x=70 y=2
            call draw_num3
            ld hl,key
            ld a,82
            ld e,1
            call putspr
            ld a,(gs_keys)
            ld de,$5A02             ; x=90 y=2
            jp draw_num1

draw_player:
            ld a,(pinv)
            and 4
            jr nz,dp_sword          ; blink while invulnerable
            ld a,(pdir)
            add a,a
            ld c,a
            ld a,(patk)
            or a
            jr nz,dp_f
            ld a,(pwalk)
            rrca
            rrca
            rrca
            and 1
            add a,c
            ld c,a
dp_f:       ld a,c
            add a,a
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld de,player_gfx
            add hl,de
            ld a,(py)
            ld e,a
            ld a,(px)
            call putspr
dp_sword:   ld a,(patk)
            or a
            ret z
            call sword_entry
            ld a,(hl)               ; sprite number
            add a,a
            add a,a
            add a,a
            add a,a
            ld c,a
            inc hl
            ld a,(px)
            add a,(hl)
            ld b,a
            inc hl
            ld a,(py)
            add a,(hl)
            cp 8
            ret c
            cp 200
            ret nc
            ld e,a
            ld l,c
            ld h,0
            push de
            ld de,sword_gfx
            add hl,de
            pop de
            ld a,b
            jp putspr

draw_ents:
            ld ix,ents
            ld b,NENTS
de_loop:    push bc
            ld a,(ix+0)
            or a
            jr z,de_next
            ld a,(ix+8)
            bit 7,a
            jr nz,de_next           ; hidden
            ld a,(ix+6)
            or a
            jr z,de_vis
            ld a,(frame)
            and 4
            jr nz,de_next           ; flash when hurt
de_vis:     call de_one
de_next:    ld de,ES
            add ix,de
            pop bc
            djnz de_loop
            ret

de_one:     ld a,(ix+0)
            cp E_BOSS
            jr z,de_boss
            jr nc,de_eng
            dec a                   ; stage enemy: 32 bytes per kind
            rrca
            rrca
            rrca
            ld l,a
            ld h,0
            ld de,(stg_egfx)
            add hl,de
            ld a,(frame)
            and 8
            jr z,de_spr
            ld de,16
            add hl,de
            jr de_spr
de_eng:     sub E_PUFF
            add a,a
            add a,a
            ld hl,ent_gfx
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(frame)
            and 8
            jr z,de_f0
            inc hl
            inc hl
de_f0:      ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
de_spr:     ld e,(ix+2)
            ld a,(ix+1)
            jp putspr
de_boss:    ld a,(b_hide)
            or a
            ret nz
            ld hl,(stg_bgfx)
            ld a,(b_stun)
            or a
            jr nz,db_1
            ld a,(frame)
            and 8
            jr z,db_0
db_1:       ld de,64
            add hl,de
db_0:       ld e,(ix+2)
            ld a,(ix+1)
            ld b,a
            ld a,(b_pat)            ; shakes before a charge
            dec a
            jr nz,db_2
            ld a,(b_sub)
            or a
            jr nz,db_2
            ld a,(frame)
            and 2
            add a,b
            dec a
            ld b,a
db_2:       ld a,b
            ; fall into putspr16

; hl = 16x16 sprite (4 masked 8x8 parts), a = x, e = y
putspr16:
            ld b,a
            ld c,e
            push bc
            call putspr             ; top-left
            pop bc
            push bc
            ld a,b
            add a,8
            ld e,c
            call putspr             ; top-right
            pop bc
            push bc
            ld a,c
            add a,8
            ld e,a
            ld a,b
            call putspr             ; bottom-left
            pop bc
            ld a,c
            add a,8
            ld e,a
            ld a,b
            add a,8
            jp putspr               ; bottom-right

ent_gfx:    dw puff,puff, heart,heart, gem,gem, key,key, vessel,vessel
            dw bell,bell, shuri0,shuri1, orb0,orb1, boulder0,boulder1
            dw stash,stash

; masked 8x8 sprite. hl = sprite (8 mask + 8 image bytes), a = x, e = y
; returns hl advanced past the sprite (so 16x16 parts chain)
putspr:
            push hl
            ld bc,16
            add hl,bc
            ex (sp),hl              ; stack: next sprite; hl = this sprite
            cp 96
            jp nc,ps_out
            ld (ps_ptr),hl
            ld c,a
            ld a,e
            cp 64
            jp nc,ps_out
            ld a,64
            sub e
            cp 8
            jr c,ps_r
            ld a,8
ps_r:       ld (ps_rows),a
            ld a,c
            cp 89
            ld a,0
            jr c,ps_nr1
            inc a
ps_nr1:     ld (ps_nr),a
            ld a,c
            and 7
            ld (ps_shift),a
            call buf_addr
            ld de,(ps_ptr)
            ld a,(ps_rows)
            ld b,a
ps_row:     push bc
            push de
            ld a,(de)               ; mask
            ld c,a
            ld d,0
            ld a,(ps_shift)
            or a
            jr z,ps_m0
            ld b,a
ps_m1:      srl c
            rr d
            djnz ps_m1
ps_m0:      ld a,c
            cpl
            and (hl)
            ld (hl),a
            ld a,(ps_nr)
            or a
            jr nz,ps_m2
            inc hl
            ld a,d
            cpl
            and (hl)
            ld (hl),a
            dec hl
ps_m2:      pop de
            push de
            ld a,e
            add a,8
            ld e,a
            adc a,d
            sub e
            ld d,a
            ld a,(de)               ; image
            ld c,a
            ld d,0
            ld a,(ps_shift)
            or a
            jr z,ps_i0
            ld b,a
ps_i1:      srl c
            rr d
            djnz ps_i1
ps_i0:      ld a,c
            or (hl)
            ld (hl),a
            ld a,(ps_nr)
            or a
            jr nz,ps_i2
            inc hl
            ld a,d
            or (hl)
            ld (hl),a
            dec hl
ps_i2:      pop de
            inc de
            ld bc,12
            add hl,bc
            pop bc
            djnz ps_row
ps_out:     pop hl
            ret

; c = x, e = y -> hl = address in GBUF
buf_addr:
            ld l,e
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            ld a,c
            rrca
            rrca
            rrca
            and $1F
            ld e,a
            add hl,de
            ld de,GBUF
            add hl,de
            ret

clr_gbuf:
            ld hl,GBUF
            ld de,GBUF+1
            ld bc,767
            ld (hl),0
            ldir
            ret

draw_border:
            ld hl,GBUF
            ld b,12
db_top:     ld (hl),$FF
            inc hl
            djnz db_top
            ld b,62
            ld de,11
db_side:    set 7,(hl)
            add hl,de
            set 0,(hl)
            inc hl
            djnz db_side
            ld b,12
db_bot:     ld (hl),$FF
            inc hl
            djnz db_bot
            ret

; --- text (3x5 font, 4 px per character)
; a = glyph, d = x, e = y. keeps bc, de, hl
draw_char:
            push bc
            push de
            push hl
            push de
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            ex (sp),hl              ; stack: glyph ptr, hl = x/y
            ld c,h
            ld e,l
            call buf_addr
            ld a,c
            and 7
            ld (ps_shift),a
            pop de
            ld b,5
dc_row:     push bc
            ld a,(de)
            ld c,a
            ld a,(ps_shift)
            ld b,a
            xor a
            inc b
            dec b
            jr z,dc_0
dc_1:       srl c
            rra
            djnz dc_1
dc_0:       ld b,a
            ld a,c
            or (hl)
            ld (hl),a
            ld a,b
            or a
            jr z,dc_2
            inc hl
            or (hl)
            ld (hl),a
            dec hl
dc_2:       inc de
            ld bc,12
            add hl,bc
            pop bc
            djnz dc_row
            pop hl
            pop de
            pop bc
            ret

; hl = string, d = x, e = y.  $FE = new line, $FF = end
draw_str:
            ld a,d
            ld (ds_x0),a
ds_loop:    ld a,(hl)
            inc hl
            cp $FF
            ret z
            cp $FE
            jr nz,ds_ch
            ld a,(ds_x0)
            ld d,a
            ld a,e
            add a,7
            ld e,a
            jr ds_loop
ds_ch:      call draw_char
            ld a,d
            add a,4
            ld d,a
            jr ds_loop

; hl = 0..999 at d, e (three digits)
draw_num3:
            ld b,0
dn3_h:      push hl
            push de
            ld de,100
            or a
            sbc hl,de
            pop de
            jr c,dn3_t
            inc sp
            inc sp
            inc b
            jr dn3_h
dn3_t:      pop hl
            ld a,b
            add a,26
            call draw_char
            ld a,d
            add a,4
            ld d,a
            ld a,l
            ; fall into draw_num2
; a = 0..99 at d, e
draw_num2:
            ld b,0
dn_10:      cp 10
            jr c,dn_1
            sub 10
            inc b
            jr dn_10
dn_1:       ld c,a
            ld a,b
            add a,26
            call draw_char
            ld a,d
            add a,4
            ld d,a
            ld a,c
draw_num1:  add a,26
            jp draw_char

; full-screen message box. hl = text. waits for 2nd
msg_screen:
            push ix
            push hl
            call clr_gbuf
            call draw_border
            pop hl
            ld de,$0304
            call draw_str
            ld hl,txt_press
            ld de,$4237             ; x=66 y=55
            call draw_str
            call lcd_copy
            call wait_2nd
            pop ix
            ret

wait_2nd:
            call read_keys
w2_loop:    call frame_delay
            call read_keys
            ld a,(newkeys)
            bit K_2ND,a
            jr z,w2_loop
            ld a,$FF                ; swallow the press
            ld (keys),a
            ret

            include "status.inc"

; ---------------------------------------------------------------------
; ENTER: pause. Freezes the game under a small PAUSED box
pause_screen:
            ld hl,GBUF+12*25+3      ; clear a box 48 x 15 px in the middle
            ld c,15
pz_row:     ld b,6
            push hl
pz_col:     ld (hl),0
            inc hl
            djnz pz_col
            pop hl
            ld de,12
            add hl,de
            dec c
            jr nz,pz_row
            ld b,24                 ; box outline
            ld c,25
            ld d,48
            ld e,15
            call rect
            ld hl,txt_paused
            ld de,$241E             ; x=36 y=30
            call draw_str
            call lcd_copy
            call read_keys
pz_wait:    call frame_delay
            call read_keys
            ld a,(newkeys2)
            and 2                   ; ENTER again
            jr nz,pz_done
            ld a,(newkeys)
            bit K_2ND,a
            jr z,pz_wait
pz_done:    ld a,$FF                ; swallow the press
            ld (keys),a
            ld (keys2),a
            ret

            include "map.inc"

; b = x, c = y, d = length
hline:      push bc
            push de
hl_l:       call pset
            inc b
            dec d
            jr nz,hl_l
            pop de
            pop bc
            ret
vline:      push bc
            push de
vl_l:       call pset
            inc c
            dec d
            jr nz,vl_l
            pop de
            pop bc
            ret
; outline: b = x, c = y, d = width, e = height
rect:       push bc
            push de
            call hline              ; top
            push de
            ld d,e
            call vline              ; left
            pop de
            push bc
            ld a,c
            add a,e
            dec a
            ld c,a
            call hline              ; bottom
            pop bc
            ld a,b
            add a,d
            dec a
            ld b,a
            ld d,e
            call vline              ; right
            pop de
            pop bc
            ret
; set pixel b = x, c = y. keeps bc, de
pset:       ld a,b
            cp 96
            ret nc
            ld a,c
            cp 64
            ret nc
            push bc
            push de
            push hl
            ld e,c
            ld c,b
            call buf_addr
            ld a,c
            and 7
            ld b,a
            ld a,$80
            inc b
ps_sh:      dec b
            jr z,ps_set
            rrca
            jr ps_sh
ps_set:     or (hl)
            ld (hl),a
            pop hl
            pop de
            pop bc
            ret

; ===================================================================== hardware
lcd_cmd:
            call lcd_wait
            out ($10),a
            ret

lcd_wait:                           ; ~100 T-states between LCD commands
            push bc
            ld b,5
lw_l:       djnz lw_l
            pop bc
            ret

lcd_copy:
            ld hl,GBUF
            ld c,$20
lc_col:     ld a,$80
            call lcd_cmd
            ld a,c
            call lcd_cmd
            push hl
            ld b,64
            ld de,12
            call lcd_wait
lc_row:     ld a,(hl)
            out ($11),a
            add hl,de
            ex (sp),hl
            ex (sp),hl
            djnz lc_row
            pop hl
            inc hl
            inc c
            ld a,c
            cp $2C
            jr nz,lc_col
            ret

            include "keys.inc"

frame_delay:
            ld bc,FRAME_WAIT
fd_l:       dec bc
            ld a,b
            or c
            jr nz,fd_l
            ret
FRAME_WAIT  equ 4000

            include "rand.inc"

code_end:
            include "data.inc"

prog_end:
DATA_LEN    equ prog_end-DATA_AT
