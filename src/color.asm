; =====================================================================
;  BLADE OF THE NINE ONI, color version
;  For the TI-84 Plus C Silver Edition:  Asm(prgmONICOLOR)
;
;  Same game rules as the monochrome version (the shared .inc files);
;  this file holds what the color calculator does differently: 15 MHz,
;  a 320x240 color LCD (ILI9335), other OS addresses and less room for
;  code. One game pixel is a 3x3 block, so the 96x64 game screen covers
;  288x192 pixels in the middle of the LCD.
;
;  The game draws straight to the LCD, 8x8 cell by 8x8 cell. Each frame
;  only the cells whose tile or sprites changed are put together in a
;  64-byte buffer and sent out, so nothing flickers.
;
;  Files: ONICDATA (art, text, the title picture and the overlays),
;  ONICST1..9 (stages), ONICSAVE (the save), ONICTMP (work space).
;
;  Assembler: pasmo, by tools/build_color.py
; =====================================================================

COLOR       equ 1
KEYWAIT     equ 20              ; keypad settling time at 15 MHz

; ---- RAM of the TI-84 Plus C SE (its OS moved everything)
VARS        equ $8798           ; saveSScreen, 768 bytes free RAM
DRAWCODE    equ $987C           ; plotSScreen, 768 bytes: the drawing code
OVL         equ $8C1C           ; statVars, 531 bytes: overlays run here
OVL_SIZE    equ 531
PAL         equ $8000           ; appData, 256 bytes: color of each index,
CBUF        equ $8080           ;   the 8x8 cell being drawn,
LINE        equ $80C0           ;   and the colors of one row of it
OP1         equ $84AE

; ---- OS entry points of the TI-84 Plus C SE
_ClrScrnFull equ $453D
_HomeUp     equ $454F
_ChkFindSym equ $42E8
_CreateAppVar equ $4E4F
_DelVarArc  equ $4FAB
_MemChk     equ $42DC
_PutS       equ $4501
_NewLine    equ $4525
_DrawStatusBar equ $54F4
_DelRes     equ $4A0B           ; statVars no longer hold statistics

; ---- colors, RRRRRGGGGGGBBBBB
C_BLACK     equ $0000
C_NIGHT     equ $0843           ; around the game screen
C_PANEL     equ $10C8           ; message screens
C_ROOM      equ $2A52           ; rooms on the map
C_GOLD      equ $FE27
C_CREAM     equ $FFBC
C_RED       equ $F9E6
C_GROUND    equ $1065           ; foot of the title picture

            include "vars.inc"

; ---- RAM only the color version uses
cv          equ VARS+410
NDL         equ 18              ; sprites on the screen: x, y, bank, gfx
DLE         equ 5
dl_cur      equ cv              ; what is drawn this frame
dl_old      equ cv+90           ; what the last frame drew
shown       equ cv+180          ; 84: what each cell shows, $FF = redraw
txtbuf      equ cv              ; 256: borrowed by text and title screens
cw          equ cv+264
redraw      equ cw+0            ; the whole screen must be drawn again
hud_old     equ cw+1            ; 5: hp, max hp, gems (2), keys as shown
gbase       equ cw+6            ; 2: engine art (in ONICTMP)
txt_fg      equ cw+8            ; 2
txt_bg      equ cw+10           ; 2
pen         equ cw+12           ; 2: color of fill, lines and boxes
spsave      equ cw+14           ; 2
dl_ptr      equ cw+16           ; 2
celly       equ cw+18           ; the cell being drawn (bc order: y, x)
cellx       equ cw+19
rd_ptr      equ cw+20           ; 2
rd_page     equ cw+22           ; 0 = the file is in RAM
fl_high     equ cw+23
inited      equ cw+24
sprbank     equ cw+25
picleft     equ cw+28
fl_was      equ cw+30           ; 2

; art in ONICTMP behind the stage: 32 bytes per 8x8 sprite, 4 bits a pixel
MAXSTAGE_C  equ 2560
G_PLAYER    equ 0
G_SWORD     equ 8*32
G_ENT       equ 16*32           ; same order as ent_map below
G_HEART     equ 29*32
G_NOHEART   equ 30*32
G_WINDH     equ 31*32
G_WINDV     equ 32*32
G_GEM       equ G_ENT+2*32
G_KEY       equ G_ENT+3*32
G_BELL      equ G_ENT+5*32
G_PAL       equ 33*32
G_FONT      equ G_PAL+32
G_SIZE      equ G_FONT+46*5
TMP_SIZE    equ MAXSTAGE_C+G_SIZE

            include "cdata.inc" ; where things are in ONICDATA

; Code only runs below $C000, and programs load at $A60B on this
; calculator: too little room. So this part, the drawing, is kept in
; ONICDATA and copied to plotSScreen when the game starts.
            org DRAWCODE
; ===================================================================== drawing
render:
            ld a,(redraw)
            or a
            call nz,draw_frame
            ld hl,dl_cur            ; this frame's list becomes the old one
            ld de,dl_old
            ld bc,NDL*DLE
            ldir
            ld hl,dl_cur
            ld (dl_ptr),hl
            ld b,NDL*DLE
            xor a
rn_clr:     ld (hl),a
            inc hl
            djnz rn_clr
            call draw_ents
            call draw_player
            call draw_wind
            call mark_moved
            call draw_cells
            call draw_hud
lcd_copy:   ret                     ; (the test tools count frames here)

; everything again: after messages, menus and at the start of a stage
draw_frame:
            xor a
            ld (redraw),a
            ld hl,dl_cur
            ld b,NDL*DLE
df_l:       ld (hl),a
            inc hl
            djnz df_l
            ld hl,shown
            ld b,84
df_l2:      ld (hl),$FF
            inc hl
            djnz df_l2
            ld a,$FF
            ld (hud_old),a
            ld hl,C_NIGHT
            ld (txt_bg),hl
            ld (pen),hl
            ld bc,0                 ; behind the hearts
            ld de,$6008
            call fill
            ld hl,(stg_tname)
            ld de,$0642             ; under the game screen
            jp draw_str

; one sprite for this frame: hl = art, a = x, e = y, c = color bank
dl_add:
            cp 96
            ret nc
            ld d,a
            ld a,e
            cp 8
            ret c
            cp 64
            ret nc
            push hl
            ld hl,(dl_ptr)
            ld (hl),d
            inc hl
            ld (hl),e
            inc hl
            ld (hl),c
            inc hl
            pop de
            ld (hl),e
            inc hl
            ld (hl),d
            inc hl
            ld (dl_ptr),hl
            ret

; cells under sprites that came, went, moved or changed: draw them again
mark_moved:
            ld hl,dl_cur
            ld de,dl_old
            ld b,NDL
mm_l:       push bc
            push hl
            push de
            ld b,DLE
mm_c:       ld a,(de)
            cp (hl)
            jr nz,mm_diff
            inc de
            inc hl
            djnz mm_c
            jr mm_n
mm_diff:    pop hl
            push hl
            call mark
            pop de
            pop hl
            push hl
            push de
            call mark
mm_n:       pop hl
            ld de,DLE
            add hl,de
            ex de,hl
            pop hl
            ld bc,DLE
            add hl,bc
            pop bc
            djnz mm_l
            ret

; hl = list entry: mark the cells it touches
mark:
            ld b,(hl)               ; x
            inc hl
            ld a,(hl)               ; y, 0 = no sprite
            sub 8
            ret c
            ld c,a
            call mark_row
            ld a,c
            and 7
            ret z
            ld a,c
            add a,8
            cp 56
            ret nc
            ld c,a
mark_row:   ld a,c                  ; cells of row c / 8 at x and x + 7
            and $F8
            ld l,a
            rrca
            add a,l
            ld l,a                  ; row * 12
            ld a,b
            rrca
            rrca
            rrca
            and $1F
            add a,l
            ld hl,shown
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld (hl),$FF
            ld a,b
            and 7
            ret z
            ld a,b
            cp 88
            ret nc
            inc hl
            ld (hl),$FF
            ret

; compare each cell with what it should show; draw the ones that differ
draw_cells:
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
dt_go:      ld de,room
            ld hl,shown
            ld c,8                  ; y
dc_y:       ld b,0                  ; x
dc_x:       push de
            ld a,(de)
            push hl
            ld hl,remap
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld e,(hl)
            pop hl
            ld a,(dark)
            or a
            call nz,dark_at
            ld a,e
            cp (hl)
            jr z,dc_same
            ld (hl),e
            push hl
            push bc
            call draw_cell
            pop bc
            pop hl
dc_same:    pop de
            inc hl
            inc de
            ld a,b
            add a,8
            ld b,a
            cp 96
            jr nz,dc_x
            ld a,c
            add a,8
            ld c,a
            cp 64
            jr nz,dc_y
            ret

; dark room: e = tile at b, c -> dimmed (+$30) at the rim of Jenkin's
; light, $40 = black outside it
dark_at:
            ld a,(px)
            sub b
            call abs_a
            ld d,a
            ld a,(py)
            sub c
            call abs_a
            add a,d
            cp 19
            ret c
            cp 33
            jr nc,dk_out
            ld a,e
            add a,$30
            ld e,a
            ret
dk_out:     ld e,$40
            ret

; draw the cell at b = x, c = y with tile e (see dark_at)
draw_cell:
            ld (celly),bc           ; and cellx
            ld a,e
            cp $40
            jr nz,dl_lit
            ld de,$0808
            ld hl,C_BLACK
            ld (pen),hl
            jp fill
dl_lit:     and $30
            ld b,a                  ; color bank of the tile
            ld a,e
            and 15
            ld l,a
            ld h,0
            call mul32
            ld de,(stg_tgfx)
            add hl,de
            ld de,CBUF
            ld c,32
dl_un:      ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 15
            or b
            ld (de),a
            inc e
            ld a,(hl)
            and 15
            or b
            ld (de),a
            inc e
            inc hl
            dec c
            jr nz,dl_un
            ld hl,dl_cur            ; then every sprite that touches it
            ld b,NDL
dl_sp:      push bc
            push hl
            ld a,(cellx)
            ld b,a
            ld a,(celly)
            ld c,a
            ld a,(hl)
            sub b
            add a,7
            cp 15
            jr nc,dl_no
            sub 7
            ld b,a                  ; sprite x - cell x, -7..7
            inc hl
            ld a,(hl)
            sub c
            add a,7
            cp 15
            jr nc,dl_no
            sub 7
            ld c,a
            inc hl
            ld a,(hl)
            ld (sprbank),a
            inc hl
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call overlay_spr
dl_no:      pop hl
            ld de,DLE
            add hl,de
            pop bc
            djnz dl_sp
cell_out:                           ; send CBUF to cellx, celly
            ld bc,(celly)
            ld de,$0808
            call lcd_window
            ld (spsave),sp
            ld de,CBUF
co_row:     ld hl,LINE              ; the row's 8 colors
co_col:     ld a,(de)
            inc e
            add a,a
            ld c,a
            ld b,PAL/256
            ld a,(bc)
            ld (hl),a
            inc l
            inc c
            ld a,(bc)
            ld (hl),a
            inc l
            bit 4,l
            jr z,co_col
            ex de,hl                ; three times three pixels each
            ld a,3
co_rep:     ld sp,LINE
            ld bc,$0811
co_px:      pop de
            out (c),d
            out (c),e
            out (c),d
            out (c),e
            out (c),d
            out (c),e
            djnz co_px
            dec a
            jr nz,co_rep
            ex de,hl
            ld a,e
            cp CBUF%256+64
            jr nz,co_row
            ld sp,(spsave)
            ret

mul32:      add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ret

; put a sprite over CBUF: hl = art, b, c = where in the cell (-7..7)
overlay_spr:
            ld a,c
            or a
            jp p,ov_down
            neg                     ; its first rows are above the cell
            ld e,a
            add a,a
            add a,a
            ld d,0
            push de
            ld e,a
            add hl,de
            pop de
            ld a,8
            sub e
            ld c,a                  ; rows
            ld de,CBUF
            jr ov_rows
ov_down:    add a,a
            add a,a
            add a,a
            add a,CBUF%256
            ld e,a
            ld d,CBUF/256
            ld a,8
            sub c
            ld c,a
ov_rows:    push de                 ; de = row of the cell, b = first x
            push bc
            ld c,b
            ld a,e                  ; may start left of the row
            add a,b
            ld e,a
            ld b,4
ov_b:       ld a,c
            cp 8
            jr nc,ov_h
            ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and 15
            call nz,ov_put
ov_h:       inc e
            inc c
            ld a,c
            cp 8
            jr nc,ov_l
            ld a,(hl)
            and 15
            call nz,ov_put
ov_l:       inc e
            inc c
            inc hl
            djnz ov_b
            pop bc
            pop de
            ld a,e
            add a,8
            ld e,a
            dec c
            jr nz,ov_rows
            ret
ov_put:     push hl
            ld hl,sprbank
            or (hl)
            pop hl
            ld (de),a
            ret

; hl = offset of engine art -> sprite at a = x, e = y in the list
add_eng:    push de
            ld de,(gbase)
            add hl,de
            pop de
            ld c,$10
            jp dl_add


; engine picture hl (offset) at a = x in the top row
icon:       ld (cellx),a
            xor a
            ld (celly),a
icon_at:    ld de,(gbase)
            add hl,de
            ld a,$10                ; index $10 is the color behind the row
            ld (sprbank),a
            ld de,CBUF
            ld b,64
ic_l:       ld (de),a
            inc e
            djnz ic_l
            ld bc,0
            call overlay_spr
            jp cell_out


draw_end:

            org $A609
            db $EF,$69          ; Asm84CPrgm token

start:
            di
            ld hl,VARS
            ld de,VARS+1
            ld bc,767
            ld (hl),0
            ldir
            ld (savesp),sp
            ld a,1
            out ($20),a         ; CPU at 15 MHz
            call lcd_setup
            ld a,r
            or 1
            ld l,a
            ld h,$5A
            ld (rng),hl
            ld hl,0             ; is the right ONICDATA here?
            ld de,scratch
            ld bc,4
            call data_read
            ld hl,(scratch)
            ld de,DATA_ID
            or a
            sbc hl,de
            jr nz,no_data
            ld hl,D_DRAW
            ld de,DRAWCODE
            ld bc,draw_end-DRAWCODE
            call data_read
title:
            xor a
            ld (in_game),a
            jr overlay          ; overlay 0 makes the files, shows the
                                ; title and jumps to title_play/title_new
no_data:    ld hl,os_nodata
            ld (osmsg),hl
            jp quit
os_nodata:  db "SEND ONICDATA TOO",0
os_lowram:  db "NEED MORE FREE RAM",0
os_unarc:   db "UNARCHIVE ONICSAVE",0

; screens that are seldom needed share one place in RAM
status_screen:
            ld a,1
            jr overlay
map_screen: ld a,2
            jr overlay
pause_screen:
            ld a,3
            jr overlay
load_stage: ld a,4
overlay:    ld hl,D_OVL         ; a = number: read it in and run it
            ld de,OVL_SIZE
            inc a
ov_find:    dec a
            jr z,ov_got
            add hl,de
            jr ov_find
ov_got:     ld b,d
            ld c,e
            ld de,OVL
            call data_read
            jp OVL

            include "flow.inc"

; ===================================================================== files
name_data:  db $15,"ONICDATA"
name_stage: db $15,"ONICST1",0
name_save:  db $15,"ONICSAVE"
name_tmp:   db $15,"ONICTMP",0

; hl = name (type byte + 8 bytes) -> OP1, then look it up
find_var:
            ld de,OP1
            ld bc,9
            ldir
            rst $28
            dw _ChkFindSym
            ret

; bc bytes at offset hl of ONICDATA -> de. (jumps to no_data if missing)
data_read:
            push bc
            push de
            push hl
            ld hl,name_data
            call find_var
            jp c,no_data        ; quit resets the stack
            call rd_open
            pop hl
            inc hl              ; past the size word
            inc hl
            call rd_skip
            pop de
            pop bc
            jr rd_bytes

; b, de from _ChkFindSym: get ready to read from the size word on
rd_open:
            ld (rd_ptr),de
            ld a,b
            ld (rd_page),a
            or a
            ret z
            ld de,scratch       ; archived: skip the header and the name
            ld bc,10
            call rd_bytes
            ld a,(scratch+9)
            ld l,a
            ld h,0
rd_skip:    ld de,(rd_ptr)      ; skip hl bytes
            add hl,de
            ld a,(rd_page)
            or a
            jr z,rs_set
rs_norm:    bit 7,h
            jr z,rs_set
            ld a,h
            sub $40
            ld h,a
            ld a,(rd_page)
            inc a
            ld (rd_page),a
            jr rs_norm
rs_set:     ld (rd_ptr),hl
            ret

; next bc bytes of the opened file -> de
rd_bytes:
            ld hl,(rd_ptr)
            ld a,(rd_page)
            or a
            jr nz,rb_fl
            ldir
            ld (rd_ptr),hl
            ret
rb_fl:      in a,($06)
            ld (fl_was),a
            in a,($0E)
            ld (fl_was+1),a
            call rb_page
rb_loop:    ldi
            bit 7,h
            jr nz,rb_next
rb_more:    ld a,b
            or c
            jr nz,rb_loop
            ld (rd_ptr),hl
            ld a,(fl_was)
            out ($06),a
            ld a,(fl_was+1)
            out ($0E),a
            ret
rb_next:    ld h,$40
            ld a,(rd_page)
            inc a
            ld (rd_page),a
            call rb_page
            jr rb_more
rb_page:    ld a,(rd_page)      ; 256 Flash pages: the top bit has its own port
            rlca
            and 1
            out ($0E),a
            ld a,(rd_page)
            and $7F
            out ($06),a
            ret

fatal:                          ; show a message, then leave
            call msg_screen
            jr quit

; ---------------------------------------------------------------------
quit_save:                      ; CLEAR during play: save and quit
            xor a
            ld (gs_rvalid),a
            ld a,(stg_broom)    ; not in a shut boss arena: lantern then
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
            xor a               ; stop our timer
            out ($30),a
            out ($31),a
            call lcd_setup      ; the OS wants the whole LCD as its window
            ld hl,name_tmp      ; give back the work AppVar
            call find_var
            jr c,q_1
            rst $28
            dw _DelVarArc
q_1:        im 1
            ei
            rst $28
            dw _ClrScrnFull
            rst $28
            dw _HomeUp
            rst $28
            dw _DrawStatusBar
            rst $28
            dw _DelRes
            set 0,(iy+3)        ; graph screen needs redraw
            res 4,(iy+9)        ; clear ON-key break flag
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
dp_f:       ld l,c
            ld h,0
            call mul32              ; G_PLAYER = 0
            ld a,(py)
            ld e,a
            ld a,(px)
            call add_eng
dp_sword:   ld a,(patk)
            or a
            ret z
            call sword_entry
            ld a,(px)
            ld d,a
            ld a,(py)
            ld e,a
            ld c,(hl)               ; sprite number
            inc hl
            ld a,d
            add a,(hl)
            ld d,a
            inc hl
            ld a,e
            add a,(hl)
            ld e,a
            ld l,c
            ld h,G_SWORD/32/256
            call mul32
            ld bc,G_SWORD
            add hl,bc
            ld a,d
            jp add_eng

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

de_one:     ld e,(ix+2)
            ld a,(frame)
            and 8
            ld d,a                  ; second picture?
            ld a,(ix+0)
            cp E_BOSS
            jr z,de_boss
            jr nc,de_eng
            dec a                   ; stage enemy: two pictures per kind
            add a,a
            ld l,a
            ld a,d
            or a
            jr z,de_e0
            inc l
de_e0:      ld h,0
            call mul32
            ld bc,(stg_egfx)
            add hl,bc
            ld a,(ix+1)
            ld c,$20
            jp dl_add
de_eng:     sub E_PUFF
            add a,a
            ld hl,ent_map
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,d
            or a
            jr z,de_f0
            inc hl
de_f0:      ld l,(hl)
            ld h,0
            call mul32
            ld bc,G_ENT
            add hl,bc
            ld a,(ix+1)
            jp add_eng
de_boss:    ld a,(b_hide)
            or a
            ret nz
            ld hl,(stg_bgfx)
            ld a,(b_stun)
            or d
            jr z,db_0
            ld bc,128
            add hl,bc
db_0:       ld b,(ix+1)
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
db_2:       call db_two             ; 16x16: two parts, and two below
            ld a,e
            add a,8
            ld e,a
db_two:     ld a,b
            call db_part
            ld a,b
            add a,8
db_part:    push hl
            push bc
            push de
            ld c,$20
            call dl_add
            pop de
            pop bc
            pop hl
            push de
            ld de,32
            add hl,de
            pop de
            ret

; puff heart gem key vessel bell shuriken orb boulder stash
ent_map:    db 0,0, 1,1, 2,2, 3,3, 4,4, 5,5, 6,7, 8,9, 10,11, 12,12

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
            ld a,e
            jr c,dw_v
            and 63
            add a,14
            ld b,a
            ld a,c
            add a,6
            ld e,a
            ld hl,G_WINDH
            jr dw_n
dw_v:       and 31
            add a,14
            ld e,a
            ld a,c
            add a,c
            add a,8
            ld b,a
            ld hl,G_WINDV
dw_n:       ld a,b
            call add_eng
            pop bc
            djnz dw_l
            ret

; hearts, gems and keys: only when one of them changed
draw_hud:
            ld hl,(gs_gems)
            ld (scratch+2),hl
            ld a,(php)
            ld (scratch),a
            ld a,(gs_maxhp)
            ld (scratch+1),a
            ld a,(gs_keys)
            ld (scratch+4),a
            ld hl,scratch
            ld de,hud_old
            ld b,5
            ld c,0
dh_cmp:     ld a,(de)
            cp (hl)
            jr z,dh_c1
            inc c
dh_c1:      ld a,(hl)
            ld (de),a
            inc hl
            inc de
            djnz dh_cmp
            ld a,c
            or a
            ret z
            ld hl,C_NIGHT
            ld (txt_bg),hl
            ld a,(gs_maxhp)
            ld b,a
            ld c,0                  ; heart number
            ld d,0                  ; x
dh_heart:   push bc
            push de
            ld a,(php)
            ld b,a
            ld hl,G_HEART
            ld a,c
            cp b
            jr c,dh_draw
            ld hl,G_NOHEART
dh_draw:    ld a,d
            call icon
            pop de
            pop bc
            ld a,d
            add a,7
            ld d,a
            inc c
            djnz dh_heart
            ld hl,G_GEM
            ld a,63
            call icon
            ld hl,(gs_gems)
            ld de,$4801             ; x=72 y=1
            call draw_num3
            ld hl,G_KEY
            ld a,84
            call icon
            ld a,(gs_keys)
            ld de,$5C01
            jr draw_num1

; ===================================================================== text
; hl = 0..999 at d, e (three digits)
draw_num3:
            ld b,0
            ld a,e
dn3_h:      ld e,a
            push de
            ld de,100
            or a
            sbc hl,de
            pop de
            jr c,dn3_t
            inc b
            jr dn3_h
dn3_t:      ld a,l                  ; went 100 too far
            add a,100
            ld l,a
            ld a,b
            call draw_num1
            ld a,d
            add a,4
            ld d,a
            ld a,l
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
            call draw_num1
            ld a,d
            add a,4
            ld d,a
            ld a,c
draw_num1:  push hl
            ld hl,C_CREAM
            ld (txt_fg),hl
            pop hl
            add a,26
; a = glyph, d = x, e = y. keeps bc, de, hl
draw_char:
            push bc
            push de
            push hl
            push af
            ld b,d
            ld c,e
            ld de,$0405
            call lcd_window
            pop af
            ld l,a
            ld h,0
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,G_FONT
            add hl,bc
            ld bc,(gbase)
            add hl,bc
            ld b,5
dch_row:    ld c,3                  ; each row three times
dch_rep:    push bc
            push hl
            ld a,(hl)
            ld c,$11
            ld b,4
dch_px:     ld hl,(txt_bg)
            add a,a
            jr nc,dch_o
            ld hl,(txt_fg)
dch_o:      out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            djnz dch_px
            pop hl
            pop bc
            dec c
            jr nz,dch_rep
            inc hl
            djnz dch_row
            pop hl
            pop de
            pop bc
            ret

; hl = string (below $4000: it is in ONICDATA), d = x, e = y.
; $FE = new line, $FF = end. The first line is gold, the rest cream
draw_str:
            ld a,d
            ld (ds_x0),a
            ld a,h
            cp $80
            jr nc,ds_go
            push de
            ld de,txtbuf
            push de
            ld bc,176
            call data_read
            ld a,1                  ; txtbuf is the sprite list too
            ld (redraw),a
            pop hl
            pop de
ds_go:      ld bc,C_GOLD
            ld (txt_fg),bc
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
            ld bc,C_CREAM
            ld (txt_fg),bc
            jr ds_loop
ds_ch:      call draw_char
            ld a,d
            add a,4
            ld d,a
            jr ds_loop

; full-screen message. hl = text. waits for 2nd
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

pz_done:    ld a,$FF                ; leaving the map or pause: swallow the key
            ld (keys),a
            ld (keys2),a
            ret

; an empty panel over the game screen
clr_gbuf:
            ld a,1
            ld (redraw),a
            ld hl,C_PANEL
            ld (txt_bg),hl
            ld (pen),hl
            ld bc,0
            ld de,$6040
            call fill
            ld hl,C_GOLD
            ld (pen),hl
            ret

draw_border:
            ld bc,0
            ld de,$6040
; outline: b = x, c = y, d = width, e = height. keeps bc, de
rect:       call hline              ; top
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
            push bc
            push de
            ld a,b
            add a,d
            dec a
            ld b,a
            ld d,e
            call vline              ; right
            pop de
            pop bc
            ret

; b = x, c = y, d = length. keep bc, de
vline:      push bc
            push de
            ld e,d
            ld d,1
            jr hl_f
hline:      push bc
            push de
            ld e,1
hl_f:       call fill
            pop de
            pop bc
            ret

; ===================================================================== hardware
; box of color (pen): b = x, c = y, d = width, e = height (game pixels)
fill:
            push de
            call lcd_window
            pop de
            ld hl,(pen)
            ld c,$11
fi_row:     ld b,d
fi_px:      out (c),h               ; one game pixel = 9 LCD pixels
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            out (c),h
            out (c),l
            djnz fi_px
            dec e
            jr nz,fi_row
            ret

; the box b, c, d, e (as for fill) becomes the LCD's window: what is sent
; to port $11 next fills it from left to right, top to bottom
lcd_window:
            ld a,c
            add a,a
            add a,c
            add a,24
            ld l,a
            add a,e
            add a,e
            add a,e
            dec a
            ld h,0
            push hl                 ; top
            ld l,a
            ld a,$51
            call lcd_reg            ; bottom
            pop hl
            ld a,$50
            call lcd_reg
            ld a,$20
            call lcd_reg            ; cursor row
            ld l,b
            ld h,0
            push de
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            ld e,16
            add hl,de
            pop de
            ld a,$52
            call lcd_reg            ; left
            ld a,$21
            call lcd_reg            ; cursor column
            ld e,d
            ld d,0
            add hl,de
            add hl,de
            add hl,de
            dec hl
            ld a,$53
            call lcd_reg            ; right
lcd_gram:   xor a
            out ($10),a
            ld a,$22
            out ($10),a
            ret

; LCD register a = hl. keeps bc, de, hl
lcd_reg:    push bc
            ld c,$10
            ld b,0
            out (c),b
            out (c),a
            inc c
            out (c),h
            out (c),l
            pop bc
            ret

; the whole LCD as the window, drawing left to right then down
lcd_setup:  ld a,$03
            ld hl,$1038
            call lcd_reg
            ld hl,0
            ld a,$50
            call lcd_reg
            ld a,$52
            call lcd_reg
            ld a,$20
            call lcd_reg
            ld a,$21
            call lcd_reg
            ld l,239
            ld a,$51
            call lcd_reg
            ld hl,319
            ld a,$53
            call lcd_reg
            jr lcd_gram

            include "keys.inc"

; wait until 47 ms have passed since the last call: 21 frames a second
frame_delay:
            ld bc,14000             ; never wait much longer than that
fd_l:       in a,($04)
            and 32                  ; crystal timer 1 ran out?
            jr nz,fd_go
            dec bc
            ld a,b
            or c
            jr nz,fd_l
fd_go:      ld a,$41                ; about 1000 ticks a second
            out ($30),a
            xor a
            out ($31),a             ; once, no interrupt
            ld a,47
            out ($32),a
            ret

            include "rand.inc"
code_end:
