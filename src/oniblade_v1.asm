; =====================================================================
;  BLADE OF THE NINE ONI
;  A top-down action adventure for the TI-84 Plus / TI-84 Plus Silver
;  Edition (also TI-83 Plus).  No shell needed:  Asm(prgmONIBLADE)
;
;  Assembler: pasmo (raw binary), packaged to .8xp by tools/build.py
; =====================================================================

GBUF        equ $9340           ; plotSScreen, 768 bytes, our draw buffer
VARS        equ $9872           ; appBackUpScreen, 768 bytes free RAM

; ---- OS entry points (bcall = rst 28h + address)
_ClrLCDFull equ $4540
_GrBufClr   equ $4BD0
_HomeUp     equ $4558

; ---- key bits returned by read_keys
K_DOWN      equ 0
K_LEFT      equ 1
K_RIGHT     equ 2
K_UP        equ 3
K_2ND       equ 4
K_ALPHA     equ 5
K_MODE      equ 6
K_CLEAR     equ 7

; ---- tiles
T_BUSH      equ 4
T_DOOR      equ 5
T_WALL      equ 6
T_SHRINE    equ 12

; ---- entity types
E_SLIME     equ 1           ; kappa
E_BAT       equ 2           ; hitodama
E_BOSS      equ 3
E_PUFF      equ 4
E_HEART     equ 5
E_GEM       equ 6
E_KEY       equ 7
E_VESSEL    equ 8
E_SEAL      equ 9
E_SHURI     equ 10

NENTS       equ 8
BOSS_ROOM   equ 1
START_ROOMX equ 1
START_ROOMY equ 2
START_X     equ 40
START_Y     equ 32

; ---- RAM layout
room        equ VARS            ; 84 bytes, current room tiles 12x7
ents        equ VARS+84         ; NENTS * 8 bytes
                                ; +0 type +1 x +2 y +3 dir +4 timer
                                ; +5 hp +6 hurt +7 aux
px          equ VARS+150
py          equ VARS+151
pdir        equ VARS+152
php         equ VARS+153
pmaxhp      equ VARS+154
pkeys       equ VARS+155
pgems       equ VARS+156
pinv        equ VARS+157
patk        equ VARS+158
pknock      equ VARS+159
pkdir       equ VARS+160
pwalk       equ VARS+161
roomx       equ VARS+162
roomy       equ VARS+163
keys        equ VARS+164
keysprev    equ VARS+165
frame       equ VARS+166
rng         equ VARS+167        ; 2 bytes
f_key       equ VARS+169
f_door      equ VARS+170
f_boss      equ VARS+171
f_seal      equ VARS+172
f_vessel    equ VARS+173
f_shut      equ VARS+174
boxa        equ VARS+175        ; x,y,w,h
boxb        equ VARS+179        ; x,y,w,h
ps_ptr      equ VARS+183        ; 2
ps_rows     equ VARS+185
ps_nr       equ VARS+186
ps_shift    equ VARS+187
savesp      equ VARS+188        ; 2
ds_x0       equ VARS+190
roomidx     equ VARS+191
bf_tab      equ VARS+192        ; 2
bf_base     equ VARS+194        ; 2 (y, x)
hit_dir     equ VARS+196
cp_room     equ VARS+197        ; checkpoint: room index, x, y
cp_x        equ VARS+198
cp_y        equ VARS+199
on_shrine   equ VARS+200
dummytile   equ VARS+201
tmp1        equ VARS+202
tmp2        equ VARS+203
newkeys     equ VARS+204
in_game     equ VARS+205
keys2       equ VARS+206        ; bit 0 GRAPH (map), bit 1 ENTER (pause)
keys2prev   equ VARS+207
newkeys2    equ VARS+208
visited     equ VARS+209        ; 9 bytes, 1 = room seen
mp_x        equ VARS+218        ; map drawing scratch
mp_y        equ VARS+219
mp_i        equ VARS+220

            org $9D93
            db $BB,$6D          ; AsmPrgm token

start:
            di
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

; ===================================================================== title
title:
            xor a
            ld (in_game),a
            call clr_gbuf
            ld hl,title_logo        ; big "BLADE" logo, 12 rows
            ld de,GBUF+12*4
            ld bc,12*12
            ldir
            call draw_border
            ld hl,txt_title2
            ld de,$1212             ; x=18 y=18
            call draw_str
            ; little scene: Jenkin + a shrine bell
            ld hl,player_0
            ld a,36
            ld e,26
            call putspr
            ld hl,seal
            ld a,52
            ld e,26
            call putspr
            ld hl,txt_seals
            ld de,$1A23             ; x=26 y=35
            call draw_str
            ld a,(save_seals)
            ld de,$3623             ; x=54
            call draw_num1
            ld hl,txt_title3
            ld de,$062B             ; x=6 y=43
            call draw_str
            ld hl,txt_title4
            ld de,$0632
            call draw_str
            ld hl,txt_title5
            ld de,$0639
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
title_play:
            ld a,(save_valid)
            or a
            jr z,title_new
            call load_game
            jr game_start
title_new:
            xor a
            ld (save_valid),a
            call new_game
            ld hl,txt_intro1
            call msg_screen
            ld hl,txt_intro2
            call msg_screen
            ld hl,txt_intro3
            call msg_screen
game_start:
            ld a,1
            ld (in_game),a
            call load_room
            ld a,1
            ld (on_shrine),a

; ===================================================================== main loop
main_loop:
            call read_keys
            ld a,(newkeys)
            bit K_MODE,a
            call nz,status_screen
            ld a,(newkeys2)
            bit 0,a
            call nz,map_screen
            ld a,(newkeys2)
            bit 1,a
            call nz,pause_screen
            ld hl,frame
            inc (hl)
            call update_player
            call update_ents
            call check_shutter
            call check_shrine
            call render
            call frame_delay
            ld a,(f_seal)
            or a
            jp nz,stage_clear
            ld a,(php)
            or a
            jp z,game_over
            jr main_loop

; ---------------------------------------------------------------------
new_game:
            ld a,3
            ld (php),a
            ld (pmaxhp),a
            xor a
            ld (pkeys),a
            ld (pgems),a
            ld (f_key),a
            ld (f_door),a
            ld (f_boss),a
            ld (f_seal),a
            ld (f_vessel),a
            ld hl,visited
            ld b,9
ng_vis:     ld (hl),a
            inc hl
            djnz ng_vis
            ld a,START_ROOMY*3+START_ROOMX
            ld (cp_room),a
            ld a,START_X
            ld (cp_x),a
            ld a,START_Y
            ld (cp_y),a
            ; fall through
respawn:                            ; put Jenkin at the checkpoint
            ld a,(pmaxhp)
            ld (php),a
            xor a
            ld (pinv),a
            ld (patk),a
            ld (pknock),a
            ld (pwalk),a
            ld (f_seal),a
            ld a,1
            ld (pdir),a
            ld a,(cp_x)
            ld (px),a
            ld a,(cp_y)
            ld (py),a
            ld a,(cp_room)          ; room index -> roomx, roomy
            ld b,0
rs_div:     cp 3
            jr c,rs_done
            sub 3
            inc b
            jr rs_div
rs_done:    ld (roomx),a
            ld a,b
            ld (roomy),a
            ret

game_over:
            ld hl,txt_over
            call msg_screen
            call respawn
            jp game_start

stage_clear:
            ld a,(save_seals)
            or a
            jr nz,sc_have
            ld a,1
            ld (save_seals),a
sc_have:
            xor a
            ld (save_valid),a       ; stage 2 is not built yet
            ld hl,txt_clear
            call msg_screen
            ld hl,txt_tbc
            call msg_screen
            jp title

; save / load the checkpoint into the program itself (write-back)
save_game:
            ld a,1
            ld (save_valid),a
            ld a,(cp_room)
            ld (save_room),a
            ld a,(cp_x)
            ld (save_x),a
            ld a,(cp_y)
            ld (save_y),a
            ld a,(pmaxhp)
            ld (save_maxhp),a
            ld a,(pgems)
            ld (save_gems),a
            ld a,(pkeys)
            ld (save_keys),a
            ld a,(f_key)
            ld (save_fkey),a
            ld a,(f_door)
            ld (save_fdoor),a
            ld a,(f_vessel)
            ld (save_fvessel),a
            ld hl,visited
            ld de,save_visited
            ld bc,9
            ldir
            ret

load_game:
            call new_game
            ld a,(save_room)
            ld (cp_room),a
            ld a,(save_x)
            ld (cp_x),a
            ld a,(save_y)
            ld (cp_y),a
            ld a,(save_maxhp)
            ld (pmaxhp),a
            ld a,(save_gems)
            ld (pgems),a
            ld a,(save_keys)
            ld (pkeys),a
            ld a,(save_fkey)
            ld (f_key),a
            ld a,(save_fdoor)
            ld (f_door),a
            ld a,(save_fvessel)
            ld (f_vessel),a
            ld hl,save_visited
            ld de,visited
            ld bc,9
            ldir
            jp respawn

; ---------------------------------------------------------------------
quit_save:                          ; CLEAR during play: save and quit
            call save_game
quit:
            ld sp,(savesp)
            ld a,$FF
            out ($01),a
            im 1
            ei
            rst $28
            dw _GrBufClr
            rst $28
            dw _ClrLCDFull
            rst $28
            dw _HomeUp
            set 0,(iy+3)            ; graph screen needs redraw
            res 4,(iy+9)            ; clear ON-key break flag
            ret

; ===================================================================== player
update_player:
            ld a,(pinv)
            or a
            jr z,up_noinv
            dec a
            ld (pinv),a
up_noinv:
            ld a,(pknock)
            or a
            jr z,up_noknock
            dec a
            ld (pknock),a
            ld a,(pkdir)
            call player_step
            ld a,(pkdir)
            jp player_step
up_noknock:
            ld a,(patk)
            or a
            jr z,up_noatk
            dec a
            ld (patk),a
            ret z
            call sword_bush
            jp sword_hits
up_noatk:
            ld a,(newkeys)
            bit K_2ND,a
            jr z,up_noswing
            ld a,13
            ld (patk),a
            ret
up_noswing:
            bit K_ALPHA,a
            call nz,throw_shuriken
            ld a,(keys)
            ld c,1
            bit K_UP,a
            jr nz,up_go
            ld c,0
            bit K_DOWN,a
            jr nz,up_go
            ld c,2
            bit K_LEFT,a
            jr nz,up_go
            ld c,3
            bit K_RIGHT,a
            ret z
up_go:
            ld a,c
            ld (pdir),a
            ld hl,pwalk
            inc (hl)
            ; walking off an edge?
            or a
            jr nz,up_g1
            ld a,(py)               ; down
            cp 56
            jr z,room_down
            jr up_step
up_g1:      dec a
            jr nz,up_g2
            ld a,(py)               ; up
            cp 8
            jr z,room_up
            jr up_step
up_g2:      dec a
            jr nz,up_g3
            ld a,(px)               ; left
            or a
            jr z,room_left
            jr up_step
up_g3:      ld a,(px)               ; right
            cp 88
            jr z,room_right
up_step:
            ld a,(pdir)
            call player_step
            ret nc
            ; blocked: corner help and the locked gate
            call try_door
            jp corner_assist

room_left:  ld hl,roomx
            dec (hl)
            ld a,88
            ld (px),a
            jp load_room
room_right: ld hl,roomx
            inc (hl)
            xor a
            ld (px),a
            jp load_room
room_up:    ld hl,roomy
            dec (hl)
            ld a,56
            ld (py),a
            jp load_room
room_down:  ld hl,roomy
            inc (hl)
            ld a,8
            ld (py),a
            jp load_room

; a = dir. moves the player 1 px if free. carry = blocked
player_step:
            call dir_delta          ; d = dx, e = dy
            ld a,(px)
            add a,d
            ld b,a
            ld a,(py)
            add a,e
            ld c,a
            ld hl,offs_small
            call box_free
            ret c
            ld a,b
            ld (px),a
            ld a,c
            ld (py),a
            ret

; a = dir -> d = dx, e = dy
dir_delta:
            push hl
            add a,a
            ld hl,dir_tab
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld d,(hl)
            inc hl
            ld e,(hl)
            pop hl
            ret
dir_tab:    db 0,1, 0,-1, -1,0, 1,0

; when walking into a wall edge, slide around the corner (2 px slack)
corner_assist:
            ld a,(pdir)
            cp 2
            jr nc,ca_horiz
            ; vertical move blocked: try shifting x by -1 or +1
            call dir_delta
            ld a,(py)
            add a,e
            ld c,a
            ld a,(px)
            and 7
            cp 4
            ld a,(px)
            jr c,ca_v_left
            add a,2
            ld b,a
            ld hl,offs_small
            call box_free
            ret c
            ld hl,px
            inc (hl)
            ret
ca_v_left:  sub 2
            ld b,a
            ld hl,offs_small
            call box_free
            ret c
            ld hl,px
            dec (hl)
            ret
ca_horiz:
            call dir_delta
            ld a,(px)
            add a,d
            ld b,a
            ld a,(py)
            and 7
            cp 4
            ld a,(py)
            jr c,ca_h_up
            add a,2
            ld c,a
            ld hl,offs_small
            call box_free
            ret c
            ld hl,py
            inc (hl)
            ret
ca_h_up:    sub 2
            ld c,a
            ld hl,offs_small
            call box_free
            ret c
            ld hl,py
            dec (hl)
            ret

; open the stone gate if we hold a key and are pushing into it
try_door:
            ld a,(pkeys)
            or a
            ret z
            ld a,(pdir)
            call dir_delta
            ld a,(px)
            add a,4
            add a,d
            add a,d
            add a,d
            add a,d
            ld b,a
            ld a,(py)
            add a,4
            add a,e
            add a,e
            add a,e
            add a,e
            ld c,a
            call tile_at
            cp T_DOOR
            ret nz
            ld hl,pkeys
            dec (hl)
            ld a,1
            ld (f_door),a
            jp open_doors

open_doors:
            ld hl,room
            ld b,84
od_loop:    ld a,(hl)
            cp T_DOOR
            jr nz,od_next
            ld (hl),0
od_next:    inc hl
            djnz od_loop
            ret

throw_shuriken:
            push af
            ld ix,ents              ; only one shuriken at a time
            ld b,NENTS
            ld de,8
ts_find:    ld a,(ix+0)
            cp E_SHURI
            jr z,ts_none
            add ix,de
            djnz ts_find
            ld a,(px)
            ld d,a
            ld a,(py)
            ld e,a
            ld a,E_SHURI
            call spawn
            jr c,ts_none
            ld a,(pdir)
            ld (ix+3),a
            ld (ix+4),36            ; range in frames
ts_none:    pop af
            ret

; --- sword
; returns hl -> current swing entry (7 bytes: spr, sx, sy, bx, by, bw, bh)
sword_entry:
            ld a,(patk)
            ld c,0
            cp 10
            jr nc,se_ph
            inc c
            cp 7
            jr nc,se_ph
            inc c
se_ph:      ld a,(pdir)
            ld b,a
            add a,a
            add a,b                 ; dir*3
            add a,c                 ; + phase
            ld b,a
            add a,a
            add a,a
            add a,a
            sub b                   ; *7
            ld hl,swing_tab
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ret

swing_tab:
            ; facing down: right -> down-right -> down
            db 3, 8, 0,   7, 2, 8, 4
            db 7, 6, 6,   6, 6, 7, 7
            db 0, 0, 8,   2, 7, 4, 8
            ; facing up: left -> up-left -> up
            db 2,-8, 0,  -7, 2, 8, 4
            db 4,-6,-6,  -5,-5, 7, 7
            db 1, 0,-8,   2,-7, 4, 8
            ; facing left: up -> up-left -> left
            db 1, 0,-8,   2,-7, 4, 8
            db 4,-6,-6,  -5,-5, 7, 7
            db 2,-8, 0,  -7, 2, 8, 4
            ; facing right: up -> up-right -> right
            db 1, 0,-8,   2,-7, 4, 8
            db 5, 6,-6,   6,-5, 7, 7
            db 3, 8, 0,   7, 2, 8, 4

; sword box -> boxa
sword_box:
            call sword_entry
            inc hl
            inc hl
            inc hl
            ld a,(px)
            add a,(hl)
            ld (boxa),a
            inc hl
            ld a,(py)
            add a,(hl)
            ld (boxa+1),a
            inc hl
            ld a,(hl)
            ld (boxa+2),a
            inc hl
            ld a,(hl)
            ld (boxa+3),a
            ret

sword_hits:
            call sword_box
            ld a,(pdir)
            ld (hit_dir),a
            jp hit_enemies

; cut a bush at the centre of the blade
sword_bush:
            call sword_box
            ld a,(boxa+2)
            srl a
            ld hl,boxa
            add a,(hl)
            ld b,a
            ld a,(boxa+3)
            srl a
            ld hl,boxa+1
            add a,(hl)
            ld c,a
            call tile_at
            cp T_BUSH
            ret nz
            ld (hl),0
            call rand
            and 3
            ret nz                  ; 1 in 4 bushes hides something
            ld a,b
            and $F8
            ld d,a
            ld a,c
            sub 8
            and $F8
            add a,8
            ld e,a
            call rand
            and 1
            add a,E_HEART           ; heart or gem
            jp spawn

; enemies hit by boxa take 1 damage. carry = something was hit
hit_enemies:
            push ix
            ld ix,ents
            ld b,NENTS
            ld c,0                  ; hit count
he_loop:    push bc
            ld a,(ix+0)
            cp E_SLIME
            jr c,he_next
            cp E_PUFF
            jr nc,he_next
            ld a,(ix+6)
            or a
            jr nz,he_next
            call ent_box
            call box_overlap
            jr nc,he_next
            pop bc
            inc c
            push bc
            ld a,(ix+0)
            cp E_BOSS
            jr z,he_boss
            ld a,(hit_dir)
            ld (ix+7),a
            ld (ix+6),10
            jr he_dmg
he_boss:    ld (ix+6),24
            ld (ix+7),2             ; boss recoils (stunned)
            ld (ix+4),20
he_dmg:     dec (ix+5)
            call z,ent_kill
he_next:    ld de,8
            add ix,de
            pop bc
            djnz he_loop
            pop ix
            ld a,c
            cp 1                    ; carry if c == 0
            ccf
            ret

ent_kill:
            ld a,(ix+0)
            cp E_BOSS
            jr z,ek_boss
            call rand
            and 7
            ld c,E_HEART
            cp 1
            jr c,ek_set             ; 1/8 heart
            ld c,E_GEM
            cp 4
            jr c,ek_set             ; 3/8 gem
            ld c,0
ek_set:     ld (ix+7),c
            jr ek_puff
ek_boss:    ld a,1
            ld (f_boss),a
            ld (ix+7),E_SEAL
            xor a                   ; open the arena again
            ld (room+77),a
            ld (room+78),a
            ld a,(ix+1)
            add a,4
            ld (ix+1),a
            ld a,(ix+2)
            add a,4
            ld (ix+2),a
ek_puff:    ld (ix+0),E_PUFF
            ld (ix+4),12
            ld (ix+6),0
            ret

; ---------------------------------------------------------------------
check_shutter:
            ld a,(roomidx)
            cp BOSS_ROOM
            ret nz
            ld a,(f_boss)
            or a
            ret nz
            ld a,(f_shut)
            or a
            ret nz
            ld a,(py)
            cp 41
            ret nc
            ld a,1
            ld (f_shut),a
            ld a,T_WALL
            ld (room+77),a
            ld (room+78),a
            ld hl,txt_boss
            jp msg_screen

check_shrine:
            ld a,(px)
            add a,4
            ld b,a
            ld a,(py)
            add a,4
            ld c,a
            call tile_at
            cp T_SHRINE
            jr z,cs_on
            xor a
            ld (on_shrine),a
            ret
cs_on:      ld a,(on_shrine)
            or a
            ret nz
            inc a
            ld (on_shrine),a
            ld a,(roomidx)
            ld (cp_room),a
            ld a,b
            and $F8
            ld (cp_x),a
            ld a,c
            sub 8
            and $F8
            add a,8
            ld (cp_y),a
            ld a,(pmaxhp)
            ld (php),a
            call save_game
            ld hl,txt_shrine
            jp msg_screen

; ===================================================================== rooms
load_room:
            ld a,(roomy)
            ld b,a
            add a,a
            add a,b
            ld b,a
            ld a,(roomx)
            add a,b
            ld (roomidx),a
            ld hl,visited           ; remember this room for the map
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld (hl),1
            ld a,(roomidx)
            ld l,a
            ld h,0
            add hl,hl               ; 2i
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl               ; 8i
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl               ; 32i
            add hl,bc
            add hl,de               ; 42i
            ld de,stage1_rooms
            add hl,de
            ld de,room
            ld b,42
lr_unpack:  ld a,(hl)
            rrca
            rrca
            rrca
            rrca
            and $0F
            ld (de),a
            inc de
            ld a,(hl)
            and $0F
            ld (de),a
            inc de
            inc hl
            djnz lr_unpack
            ld a,(f_door)
            or a
            call nz,open_doors
            xor a
            ld (f_shut),a
            ld hl,ents
            ld b,NENTS*8
lr_clr:     ld (hl),a
            inc hl
            djnz lr_clr
            ld a,(roomidx)
            add a,a
            ld l,a
            ld h,0
            ld de,stage1_ents
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,(hl)
            inc hl
            or a
            ret z
            ld b,a
lr_spawn:   push bc
            ld a,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld e,(hl)
            inc hl
            push hl
            call spawn_tile
            pop hl
            pop bc
            djnz lr_spawn
            ret

; a = type, d = tile x, e = tile y
spawn_tile:
            cp E_KEY
            jr nz,st_1
            ld c,a
            ld a,(f_key)
            or a
            ret nz
            ld a,c
st_1:       cp E_VESSEL
            jr nz,st_2
            ld c,a
            ld a,(f_vessel)
            or a
            ret nz
            ld a,c
st_2:       cp E_BOSS
            jr nz,st_3
            ld c,a
            ld a,(f_boss)
            or a
            ret nz
            ld a,c
st_3:       ld c,a
            ld a,d
            add a,a
            add a,a
            add a,a
            ld d,a
            ld a,e
            add a,a
            add a,a
            add a,a
            add a,8
            ld e,a
            ld a,c
            ; fall into spawn

; a = type, d = x, e = y. -> ix = new entity, carry if no free slot
spawn:
            push hl
            push bc
            ld c,a
            ld ix,ents
            ld b,NENTS
sp_find:    ld a,(ix+0)
            or a
            jr z,sp_got
            push de
            ld de,8
            add ix,de
            pop de
            djnz sp_find
            pop bc
            pop hl
            scf
            ret
sp_got:     ld (ix+0),c
            ld (ix+1),d
            ld (ix+2),e
            call rand
            and 3
            ld (ix+3),a
            call rand
            and 31
            add a,8
            ld (ix+4),a
            ld hl,hp_tab
            ld a,c
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            ld (ix+5),a
            xor a
            ld (ix+6),a
            ld (ix+7),a
            ld a,c
            cp E_BOSS
            jr nz,sp_done
            ld (ix+4),60
sp_done:    pop bc
            pop hl
            or a
            ret
hp_tab:     db 0,2,1,8,1,1,1,1,1,1,1

; ===================================================================== entities
update_ents:
            ld ix,ents
            ld b,NENTS
ue_loop:    push bc
            ld a,(ix+0)
            or a
            call nz,ue_dispatch
            ld de,8
            add ix,de
            pop bc
            djnz ue_loop
            ret

ue_dispatch:
            dec a
            jp z,ai_kappa
            dec a
            jp z,ai_hitodama
            dec a
            jp z,ai_boss
            dec a
            jp z,ai_puff
            cp E_SHURI-4
            jp z,ai_shuri
            jp ai_pickup

ai_kappa:
            call ent_hurt
            jr c,ai_touch
            dec (ix+4)
            jr nz,as_move
            call dir_to_player      ; kappa lean toward Jenkin
            ld c,a
            call rand
            and 3
            cp 2
            ld a,c
            jr c,as_set
            call rand
            and 3
as_set:     ld (ix+3),a
            call rand
            and 31
            add a,10
            ld (ix+4),a
as_move:    ld a,(frame)            ; kappa hop: 8 frames moving, 8 resting
            and 8
            jr nz,ai_touch
            ld a,(ix+3)
            call ent_step
            jr nc,ai_touch
            ld (ix+4),1
ai_touch:   jp ent_touch

ai_hitodama:
            call ent_hurt
            jr c,ai_touch
            dec (ix+4)
            jr nz,ab_move
            call rand
            and 3
            ld (ix+3),a
            call rand
            and 63
            add a,20
            ld (ix+4),a
ab_move:    ld a,(frame)            ; hover 16 frames, then drift 16
            and 16
            jr nz,ai_touch
            ld a,(frame)            ; drifting: 1 px every other frame
            and 1
            jr nz,ai_touch
            ld a,(ix+3)
            and 1
            ld a,3
            jr z,ab_x
            ld a,2
ab_x:       call ent_step
            jr nc,ab_y
            ld a,(ix+3)
            xor 1
            ld (ix+3),a
ab_y:       ld a,(ix+3)
            and 2
            ld a,0
            jr z,ab_y2
            ld a,1
ab_y2:      call ent_step
            jr nc,ai_touch
            ld a,(ix+3)
            xor 2
            ld (ix+3),a
            jr ai_touch

; Thornback: stalks, then charges at Jenkin; stunned when it hits a wall
ai_boss:
            ld a,(ix+6)
            or a
            jr z,bo_nohurt
            dec (ix+6)
bo_nohurt:  ld a,(ix+7)
            or a
            jr z,bo_stalk
            dec a
            jr z,bo_charge
            dec (ix+4)              ; stunned
            jr nz,bo_touch
            ld (ix+7),0
            call rand
            and 31
            add a,40
            ld (ix+4),a
            jr bo_touch
bo_stalk:   dec (ix+4)
            jr z,bo_start
            ld a,(frame)
            and 1
            jr nz,bo_touch
            call dir_to_player
            ld (ix+3),a
            call ent_step
            jr bo_touch
bo_start:   call dir_to_player
            ld (ix+3),a
            ld (ix+7),1
            jr bo_touch
bo_charge:  ld a,(ix+3)
            call ent_step
            jr c,bo_wall
            ld a,(ix+3)
            call ent_step
            jr c,bo_wall
            ld a,(ix+3)
            call ent_step
            jr nc,bo_touch
bo_wall:    ld (ix+7),2
            ld (ix+4),36
bo_touch:   jp ent_touch

ai_puff:
            dec (ix+4)
            ret nz
            ld a,(ix+7)
            ld (ix+0),a
            ld (ix+6),0
            ret

ai_shuri:
            dec (ix+4)
            jr z,sh_gone
            ld b,2
sh_mv:      push bc
            ld a,(ix+3)
            call ent_step
            pop bc
            jr c,sh_gone
            djnz sh_mv
            ld a,(ix+1)
            inc a
            ld (boxa),a
            ld a,(ix+2)
            inc a
            ld (boxa+1),a
            ld a,6
            ld (boxa+2),a
            ld (boxa+3),a
            ld a,(ix+3)
            ld (hit_dir),a
            call hit_enemies
            ret nc
sh_gone:    ld (ix+0),0
            ret

ai_pickup:
            call player_box
            call ent_box
            call box_overlap
            ret nc
            ld a,(ix+0)
            ld (ix+0),0
            cp E_HEART
            jr nz,pk_1
            ld a,(pmaxhp)
            ld b,a
            ld a,(php)
            cp b
            ret nc
            inc a
            ld (php),a
            ret
pk_1:       cp E_GEM
            jr nz,pk_2
            ld a,(pgems)
            cp 99
            ret nc
            inc a
            ld (pgems),a
            ret
pk_2:       cp E_KEY
            jr nz,pk_3
            ld hl,pkeys
            inc (hl)
            ld a,1
            ld (f_key),a
            ld hl,txt_key
            jp msg_screen
pk_3:       cp E_VESSEL
            jr nz,pk_4
            ld hl,pmaxhp
            inc (hl)
            ld a,(hl)
            ld (php),a
            ld a,1
            ld (f_vessel),a
            ld hl,txt_vessel
            jp msg_screen
pk_4:       ld a,1                  ; shrine bell
            ld (f_seal),a
            ret

; knockback while hurt. carry = entity is busy being hurt
ent_hurt:
            ld a,(ix+6)
            or a
            ret z
            dec (ix+6)
            ld a,(ix+6)
            cp 4
            jr c,eh_done
            ld a,(ix+7)
            call ent_step
            ld a,(ix+7)
            call ent_step
eh_done:    scf
            ret

; a = dir. move the entity 1 px if free. carry = blocked
ent_step:
            call dir_delta
            ld a,(ix+1)
            add a,d
            ld b,a
            ld a,(ix+2)
            add a,e
            ld c,a
            ld hl,offs_small
            ld a,(ix+0)
            cp E_BOSS
            jr nz,es_1
            ld hl,offs_big
es_1:       cp E_SHURI
            jr nz,es_2
            ld hl,offs_tiny
es_2:       call box_free
            ret c
            ld (ix+1),b
            ld (ix+2),c
            ret

offs_small: db 1,6,$FF
offs_big:   db 1,8,14,$FF
offs_tiny:  db 3,4,$FF

; a = direction from entity toward Jenkin (major axis)
dir_to_player:
            ld a,(px)
            sub (ix+1)
            ld d,a
            ld a,(py)
            sub (ix+2)
            ld e,a
            ld a,(ix+0)
            cp E_BOSS
            jr nz,dtp_1
            ld a,d
            sub 4
            ld d,a
            ld a,e
            sub 4
            ld e,a
dtp_1:      ld a,d
            call abs_a
            ld h,a
            ld a,e
            call abs_a
            cp h
            jr nc,dtp_v
            ld a,3
            bit 7,d
            ret z
            dec a
            ret
dtp_v:      xor a
            bit 7,e
            ret z
            inc a
            ret
abs_a:      bit 7,a
            ret z
            neg
            ret

ent_touch:
            ld a,(pinv)
            or a
            ret nz
            call player_box
            call ent_box
            call box_overlap
            ret nc
            ld hl,php
            dec (hl)
            ld a,40
            ld (pinv),a
            ld a,6
            ld (pknock),a
            xor a
            ld (patk),a
            call dir_to_player
            ld (pkdir),a
            ret

player_box:
            ld a,(px)
            inc a
            ld (boxa),a
            ld a,(py)
            inc a
            ld (boxa+1),a
            ld a,6
            ld (boxa+2),a
            ld (boxa+3),a
            ret

ent_box:
            ld a,(ix+1)
            inc a
            ld (boxb),a
            ld a,(ix+2)
            inc a
            ld (boxb+1),a
            ld a,6
            ld c,a
            ld a,(ix+0)
            cp E_BOSS
            jr nz,eb_1
            ld c,14
eb_1:       ld a,c
            ld (boxb+2),a
            ld (boxb+3),a
            ret

; carry if boxa and boxb overlap
box_overlap:
            push bc
            ld a,(boxb)
            ld b,a
            ld a,(boxb+2)
            add a,b
            ld b,a
            ld a,(boxa)
            cp b
            jr nc,bo_no
            ld a,(boxa)
            ld b,a
            ld a,(boxa+2)
            add a,b
            ld b,a
            ld a,(boxb)
            cp b
            jr nc,bo_no
            ld a,(boxb+1)
            ld b,a
            ld a,(boxb+3)
            add a,b
            ld b,a
            ld a,(boxa+1)
            cp b
            jr nc,bo_no
            ld a,(boxa+1)
            ld b,a
            ld a,(boxa+3)
            add a,b
            ld b,a
            ld a,(boxb+1)
            cp b
bo_no:      pop bc
            ret                     ; carry set only by the last cp

; ===================================================================== map tests
; b = x, c = y (screen pixels) -> a = tile, hl = pointer. keeps bc, de
tile_at:
            ld a,b
            cp 96
            jr nc,ta_out
            ld a,c
            sub 8
            jr c,ta_out
            cp 56
            jr nc,ta_out
            and $F8
            ld l,a
            rrca
            add a,l
            ld l,a
            ld a,b
            rrca
            rrca
            rrca
            and $1F
            add a,l
            ld hl,room
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            ret
ta_out:     ld hl,dummytile
            ld a,15
            ret

; b = x, c = y. nz if solid. keeps bc, de
solid_at:
            call tile_at
            ld hl,tile_solid
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            or a
            ret

; b = x, c = y of an 8x8 (or 16x16) box, hl = offset list.
; carry if any test point is solid. keeps bc
box_free:
            push bc
            push de
            ld (bf_tab),hl
            ld (bf_base),bc         ; (bf_base) = y, (bf_base+1) = x
            ex de,hl
bf_y:       ld a,(de)
            cp $FF
            jr z,bf_ok
            ld hl,bf_base
            add a,(hl)
            ld c,a
            ld hl,(bf_tab)
bf_x:       ld a,(hl)
            cp $FF
            jr z,bf_yn
            push hl
            ld hl,bf_base+1
            add a,(hl)
            ld b,a
            call solid_at
            pop hl
            jr nz,bf_hit
            inc hl
            jr bf_x
bf_yn:      inc de
            jr bf_y
bf_ok:      pop de
            pop bc
            or a
            ret
bf_hit:     pop de
            pop bc
            scf
            ret

; ===================================================================== drawing
render:
            call draw_tiles
            call draw_hud
            call draw_ents
            call draw_player
            jp lcd_copy

draw_tiles:
            ld hl,room
            ld de,GBUF+96
            ld c,7
dt_row:     ld b,12
dt_col:     push bc
            ld a,(hl)
            inc hl
            push hl
            add a,a
            add a,a
            add a,a
            ld l,a
            ld h,0
            ld bc,tile_gfx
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

draw_hud:
            ld hl,GBUF
            ld b,96
            xor a
dh_clr:     ld (hl),a
            inc hl
            djnz dh_clr
            ; hearts
            ld a,(pmaxhp)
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
            ; gems
            ld hl,gem
            ld a,64
            ld e,0
            call putspr
            ld a,(pgems)
            ld de,$4802             ; x=72 y=2
            call draw_num2
            ; keys
            ld hl,key
            ld a,81
            ld e,0
            call putspr
            ld a,(pkeys)
            ld de,$5B02             ; x=91 y=2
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
            ld a,(ix+6)
            or a
            jr z,de_vis
            ld a,(frame)
            and 4
            jr nz,de_next           ; flash when hurt (slow, so the LCD keeps up)
de_vis:     ld a,(ix+0)
            dec a
            add a,a
            add a,a                 ; 4 bytes per type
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
            ld e,(ix+2)
            ld a,(ix+0)
            cp E_BOSS
            ld a,(ix+1)
            jr z,de_big
            call putspr
            jr de_next
de_big:     call putspr16
de_next:    ld de,8
            add ix,de
            pop bc
            djnz de_loop
            ret

ent_gfx:    dw kappa0,kappa1, hitodama0,hitodama1, boss0,boss1, puff,puff
            dw heart,heart, gem,gem, key,key, vessel,vessel
            dw seal,seal, shuri0,shuri1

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

status_screen:
            call clr_gbuf
            call draw_border
            ld hl,txt_status
            ld de,$0404
            call draw_str
            ld hl,txt_st_key
            ld de,$0412
            call draw_str
            ld a,(pkeys)
            or a
            ld hl,txt_yes
            jr nz,ss_1
            ld hl,txt_no
ss_1:       ld de,$3012
            call draw_str
            ld hl,txt_st_gate
            ld de,$0419
            call draw_str
            ld a,(f_door)
            or a
            ld hl,txt_open
            jr nz,ss_2
            ld hl,txt_shut
ss_2:       ld de,$3019
            call draw_str
            ld hl,txt_st_boss
            ld de,$0420
            call draw_str
            ld a,(f_boss)
            or a
            ld hl,txt_beaten
            jr nz,ss_3
            ld hl,txt_awake
ss_3:       ld de,$3020
            call draw_str
            ld hl,txt_st_gems
            ld de,$0427
            call draw_str
            ld a,(pgems)
            ld de,$3027
            call draw_num2
            ld hl,txt_seals
            ld de,$042E
            call draw_str
            ld a,(save_seals)
            ld de,$202E
            call draw_num1
            ld hl,txt_press
            ld de,$4237
            call draw_str
            call lcd_copy
            jp wait_2nd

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

; GRAPH: map of the stage. Rooms you have visited, Jenkin's spot,
; the paths between rooms and the boss room
MAP_X0      equ 17
MAP_Y0      equ 12
map_screen:
            call clr_gbuf
            call draw_border
            ld hl,txt_map
            ld de,$0303
            call draw_str
            xor a
            ld (mp_i),a
mp_room:    ld a,(mp_i)
            ld hl,visited
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            or a
            jp z,mp_next
            call mp_origin          ; mp_x, mp_y = room's corner
            ld a,(mp_x)
            ld b,a
            ld a,(mp_y)
            ld c,a
            ld d,18
            ld e,11
            call rect
            ; path to the east (tile 47 = row 3, column 11)
            ld a,(mp_i)
            ld c,a
            ld e,47
            call room_open
            jr z,mp_noe
            ld a,(mp_x)
            add a,18
            ld b,a
            ld a,(mp_y)
            add a,5
            ld c,a
            ld d,4
            call hline
mp_noe:     ; path to the south (tile 77 = row 6, column 5)
            ld a,(mp_i)
            ld c,a
            ld e,77
            call room_open
            jr z,mp_nos
            ld a,(mp_x)
            add a,8
            ld b,a
            ld a,(mp_y)
            add a,11
            ld c,a
            ld d,4
            call vline
            inc b
            call vline
mp_nos:     ; path to the west (tile 36 = row 3, column 0)
            ld a,(mp_i)
            ld c,a
            ld e,36
            call room_open
            jr z,mp_now
            ld a,(mp_x)
            sub 4
            ld b,a
            ld a,(mp_y)
            add a,5
            ld c,a
            ld d,4
            call hline
mp_now:     ; path to the north (tile 5 = row 0, column 5)
            ld a,(mp_i)
            ld c,a
            ld e,5
            call room_open
            jr z,mp_non
            ld a,(mp_x)
            add a,8
            ld b,a
            ld a,(mp_y)
            sub 4
            ld c,a
            ld d,4
            call vline
            inc b
            call vline
mp_non:     ; boss room still guarded: draw a '!'
            ld a,(mp_i)
            cp BOSS_ROOM
            jr nz,mp_nob
            ld a,(f_boss)
            or a
            jr nz,mp_nob
            ld a,(mp_x)
            add a,8
            ld d,a
            ld a,(mp_y)
            add a,3
            ld e,a
            ld a,37                 ; '!'
            call draw_char
mp_nob:     ; Jenkin's room: a dot where he stands
            ld a,(roomidx)
            ld b,a
            ld a,(mp_i)
            cp b
            jr nz,mp_next
            ld hl,player_0          ; little Jenkin in the middle of the box
            ld a,(mp_x)
            add a,5
            ld b,a
            ld a,(mp_y)
            add a,2
            ld e,a
            ld a,b
            call putspr
mp_next:    ld hl,mp_i
            inc (hl)
            ld a,(hl)
            cp 9
            jp c,mp_room
            ld hl,txt_press
            ld de,$4237
            call draw_str
            call lcd_copy
            call read_keys
mp_wait:    call frame_delay
            call read_keys
            ld a,(newkeys2)
            and 1                   ; GRAPH again
            jp nz,pz_done
            ld a,(newkeys)
            bit K_2ND,a
            jr z,mp_wait
            jp pz_done

; room (mp_i) -> mp_x, mp_y (top-left of its box on the map)
mp_origin:
            ld a,(mp_i)
            ld b,0
mo_div:     cp 3
            jr c,mo_done
            sub 3
            inc b
            jr mo_div
mo_done:    ld c,a                  ; c = column, b = row
            add a,a
            ld d,a                  ; 2c
            add a,a
            ld e,a                  ; 4c
            add a,a
            add a,a                 ; 16c
            add a,e
            add a,d                 ; 22c
            add a,MAP_X0
            ld (mp_x),a
            ld a,b
            ld c,a
            add a,a
            add a,a
            add a,a
            add a,a                 ; 16r
            sub c                   ; 15r
            add a,MAP_Y0
            ld (mp_y),a
            ret

; a / 6 -> a
div6:       ld c,0
d6_l:       cp 6
            jr c,d6_d
            sub 6
            inc c
            jr d6_l
d6_d:       ld a,c
            ret

; c = room, e = tile index. nz if that tile of the room is passable
; (the stone gate counts as a path too)
room_open:
            ld a,e
            ld (tmp1),a
            ld l,c
            ld h,0
            add hl,hl
            ld b,h
            ld c,l                  ; 2i
            add hl,hl
            add hl,hl               ; 8i
            ld d,h
            ld e,l
            add hl,hl
            add hl,hl               ; 32i
            add hl,de
            add hl,bc               ; 42i
            ld de,stage1_rooms
            add hl,de
            ld a,(tmp1)
            srl a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            ld a,(tmp1)
            and 1
            ld a,e
            jr nz,ro_low
            rrca
            rrca
            rrca
            rrca
ro_low:     and $0F
            cp T_DOOR
            jr z,ro_yes
            ld hl,tile_solid
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            xor 1                   ; z if solid
            ret
ro_yes:     or a
            ret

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
pset:       push bc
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

; reads the keypad into (keys); (newkeys) = keys pressed this frame
read_keys:
            ld a,(keys)
            ld (keysprev),a
            ld a,(keys2)
            ld (keys2prev),a
            ld c,0
            ld a,$FE                ; arrows
            call key_group
            and $0F
            ld b,a
            ld a,$BF                ; 2nd (bit 5), MODE (bit 6)
            call key_group
            bit 5,a
            jr z,rk_1
            set K_2ND,b
rk_1:       bit 6,a
            jr z,rk_1b
            set K_MODE,b
rk_1b:      bit 0,a                 ; GRAPH = map
            jr z,rk_2
            set 0,c
rk_2:       ld a,$DF                ; ALPHA (bit 7)
            call key_group
            bit 7,a
            jr z,rk_3
            set K_ALPHA,b
rk_3:       ld a,$FD                ; CLEAR (bit 6)
            call key_group
            bit 0,a                 ; ENTER = pause
            jr z,rk_3b
            set 1,c
rk_3b:      bit 6,a
            jr z,rk_4
            set K_CLEAR,b
rk_4:       ld a,c
            ld (keys2),a
            ld a,(keys2prev)
            cpl
            and c
            ld (newkeys2),a
            ld a,b
            ld (keys),a
            ld a,(keysprev)
            cpl
            and b
            ld (newkeys),a
            bit K_CLEAR,a
            ret z
            ld a,(in_game)          ; quit; keep the checkpoint if mid-game
            or a
            jp z,quit
            jp quit_save

key_group:                          ; a = group mask -> a = pressed bits
            push bc
            ld c,a
            ld a,$FF
            out ($01),a
            ld b,8
kg_1:       djnz kg_1
            ld a,c
            out ($01),a
            ld b,8
kg_2:       djnz kg_2
            in a,($01)
            cpl
            pop bc
            ret

frame_delay:
            ld bc,FRAME_WAIT
fd_l:       dec bc
            ld a,b
            or c
            jr nz,fd_l
            ret
FRAME_WAIT  equ 4000

; xorshift 16 (7,9,8). returns a; keeps everything else
rand:
            push hl
            ld hl,(rng)
            ld a,h
            rra
            ld a,l
            rra
            xor h
            ld h,a
            ld a,l
            rra
            ld a,h
            rra
            xor l
            ld l,a
            xor h
            ld h,a
            ld (rng),hl
            pop hl
            ret

; ===================================================================== save data
; lives inside the program, so it is kept after you quit (program in RAM)
save_valid:   db 0
save_seals:   db 0
save_room:    db 0
save_x:       db 0
save_y:       db 0
save_maxhp:   db 3
save_gems:    db 0
save_keys:    db 0
save_fkey:    db 0
save_fdoor:   db 0
save_fvessel: db 0
save_visited: db 0,0,0,0,0,0,0,0,0

            include "data.inc"

prog_end:
