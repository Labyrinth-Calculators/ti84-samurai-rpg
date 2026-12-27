; Game rules: player, enemies, bosses, rooms, collisions.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

; ===================================================================== bits
; hl = bit array, a = index -> hl = byte, a = mask
bit_ptr:
            push bc
            ld c,a
            rrca
            rrca
            rrca
            and $1F
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,c
            and 7
            ld b,a
            ld a,1
            jr z,bp_d
bp_l:       add a,a
            djnz bp_l
bp_d:       pop bc
            ret
test_bit:   call bit_ptr            ; nz if set
            and (hl)
            ret
set_bit:    call bit_ptr
            or (hl)
            ld (hl),a
            ret

; a = tile -> a = its flags. keeps everything else
tflag:
            push hl
            push de
            ld hl,(stg_tflags)
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            pop de
            pop hl
            ret

; ===================================================================== player
update_player:
            call up_control
            ; the ground under Jenkin: pits, conveyors, wind
            ld a,(px)
            add a,4
            ld b,a
            ld a,(py)
            add a,4
            ld c,a
            call tile_at
            ld e,a
            call tflag
            bit 4,a
            jr nz,up_hurt
            and TF_SLOW+TF_ICE
            cp TF_SLOW+TF_ICE
            jr nz,up_wind
            ld a,e
            and 3
            call player_step        ; carried by the floor
up_wind:    ld a,(rprops)
            bit 5,a
            ret z
            ld a,(frame)
            and 127
            cp 48
            ret nc
            ld a,(frame)
            and 1
            ret nz
            ld a,(rprops)
            rlca
            rlca
            and 3
            jp player_step
up_hurt:    ld a,(entry_x)          ; fell in: back to where we came in
            ld (px),a
            ld a,(entry_y)
            ld (py),a
            xor a
            ld (pslide),a
            ld (pknock),a
            ld a,(pinv)
            or a
            ret nz
            ld hl,php
            dec (hl)
            ld a,40
            ld (pinv),a
            ret

up_control:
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
            xor a
            ld (pslide),a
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
            call sword_tile
            call sword_hits
            jr up_slide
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
up_slide:   ld a,(pslide)           ; sliding on ice: no steering
            or a
            jr z,up_walk
            dec a
            push af
            call player_step
            pop bc
            jr c,up_stop
            ld a,b
            call player_step
            jr c,up_stop
            call under_flags
            and TF_SLOW+TF_ICE
            cp TF_ICE
            ret z
up_stop:    xor a
            ld (pslide),a
            ret
up_walk:
            ld a,(patk)
            or a
            ret nz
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
            call under_flags        ; mud: half speed
            and TF_SLOW+TF_ICE
            cp TF_SLOW
            jr nz,up_st2
            ld a,(frame)
            and 1
            ret nz
up_st2:     ld a,(pdir)
            call player_step
            jr c,up_blocked
            call under_flags        ; stepped onto ice: start sliding
            and TF_SLOW+TF_ICE
            cp TF_ICE
            ret nz
            ld a,(pdir)
            inc a
            ld (pslide),a
            ret
up_blocked:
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

; flags of the tile under Jenkin's middle -> a
under_flags:
            ld a,(px)
            add a,4
            ld b,a
            ld a,(py)
            add a,4
            ld c,a
            call tile_at
            jp tflag

; a = dir. moves the player 1 px if free. carry = blocked
player_step:
            push af
            ld a,TF_SOLID
            ld (smask),a
            pop af
            call dir_delta          ; d = dx, e = dy
            ld a,(px)
            add a,d
            ld b,a
            cp 89                   ; never past the screen edges
            ccf
            ret c
            ld a,(py)
            add a,e
            ld c,a
            cp 8
            ret c
            cp 57
            ccf
            ret c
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

; a = dir8 (0 E, 1 SE, 2 S ... 7 NE) -> d = dx, e = dy (-1..1)
dir8_vec:
            push hl
            and 7
            add a,a
            ld hl,dir8_tab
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
dir8_tab:   db 1,0, 1,1, 0,1, -1,1, -1,0, -1,-1, 0,-1, 1,-1
d4to8:      db 2,6,4,0

; when walking into a wall edge, slide around the corner (2 px slack)
corner_assist:
            ld a,(pdir)
            cp 2
            jr nc,ca_horiz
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

; open a stone gate if we hold a key and are pushing into it
try_door:
            ld a,(gs_keys)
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
            call tflag
            and TF_DOOR
            ret z
            ld hl,gs_keys
            dec (hl)
            ld hl,gs_doorbits
            ld a,(roomidx)
            call set_bit
            ; fall into open_doors

open_doors:
            ld hl,room
            ld b,84
od_loop:    ld a,(hl)
            call tflag
            and TF_DOOR
            jr z,od_next
            ld (hl),0
od_next:    inc hl
            djnz od_loop
            ret

; b, c = two tiles: swap them all over the room
swap_pair:
            ld hl,room
            ld e,84
sp2_l:      ld a,(hl)
            cp b
            jr nz,sp2_1
            ld (hl),c
            jr sp2_n
sp2_1:      cp c
            jr nz,sp2_n
            ld (hl),b
sp2_n:      inc hl
            dec e
            jr nz,sp2_l
            ret

; the stage's beat: tiles 11 and 12 swap (rising lava, timed gates)
pulse_tick:
            ld a,(stg_pulse)
            or a
            ret z
            ld b,a
            ld a,(frame)
            and b
            ret nz
            ld a,(pulse_st)
            xor 1
            ld (pulse_st),a
            ld bc,$0B0C
            jp swap_pair

; a switch tile was struck. b, c = where
hit_switch:
            ld a,(sw_cool)
            or a
            ret nz
            ld a,24
            ld (sw_cool),a
            push ix
            ld a,b
            and $F8
            ld d,a
            ld a,c
            and $F8
            ld e,a
            ld a,E_PUFF
            call spawn
            jr c,hs_np
            ld (ix+4),8
hs_np:      pop ix
            ld a,(dark)
            or a
            jr z,hs_tog
            xor a                   ; a paper lamp: light this room for good
            ld (dark),a
            ld hl,gs_litbits
            ld a,(roomidx)
            jp set_bit
hs_tog:     ld a,(gs_switch)
            xor 1
            ld (gs_switch),a
            ld bc,$0D0E
            jp swap_pair

throw_shuriken:
            push af
            ld ix,ents              ; one shuriken at a time (two at best)
            ld b,NENTS
            ld c,0
            ld de,ES
ts_find:    ld a,(ix+0)
            cp E_SHURI
            jr nz,ts_n
            inc c
ts_n:       add ix,de
            djnz ts_find
            ld a,(gs_shlv)
            cp 2
            ld a,1
            jr c,ts_lim
            inc a
ts_lim:     cp c
            jr z,ts_none
            jr c,ts_none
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
            ld a,(gs_shlv)
            or a
            jr z,ts_none
            ld (ix+4),30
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
            ld a,(gs_swlv)
            inc a
            ld (hitdmg),a
            jp hit_enemies

; the tile at the centre of the blade: cut it or strike it
sword_tile:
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
            call tflag
            bit 7,a
            jp nz,hit_switch
            and TF_CUT
            ret z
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
            push ix
            call spawn
            pop ix
            ret

; enemies hit by boxa take (hitdmg) damage. carry = something was hit
hit_enemies:
            push ix
            ld ix,ents
            ld b,NENTS
            ld c,0                  ; hit count
he_loop:    push bc
            ld a,(ix+0)
            or a
            jr z,he_next
            cp E_BOSS+1
            jr nc,he_next
            ld a,(ix+6)
            or a
            jr nz,he_next
            ld a,(ix+8)
            bit 7,a
            jr nz,he_next           ; hidden
            ld a,(ix+0)
            cp E_BOSS
            jr nz,he_vis
            ld a,(f_shut)           ; no hurting it before the gates shut
            or a
            jr z,he_next
            ld a,(b_hide)
            or a
            jr nz,he_next
he_vis:     call ent_box
            call box_overlap
            jr nc,he_next
            pop bc
            inc c
            push bc
            call he_one
he_next:    ld de,ES
            add ix,de
            pop bc
            djnz he_loop
            pop ix
            ld a,c
            cp 1                    ; carry if c == 0
            ccf
            ret

he_one:     ld a,(ix+0)
            cp E_BOSS
            jr z,he_boss
            call get_edef           ; armored front?
            inc hl
            inc hl
            inc hl
            ld a,(hl)
            and EF_ARMOR
            jr z,he_dmg
            ld a,(ix+3)
            xor 1
            ld b,a
            ld a,(hit_dir)
            cp b
            jr z,he_clank
he_dmg:     ld a,(hit_dir)
            ld (ix+7),a
            ld (ix+6),10
            ld a,(hitdmg)
            ld b,a
            ld a,(ix+5)
            sub b
            jr c,he_hp0
            jr z,he_hp0
            ld (ix+5),a
            ret
he_hp0:     jp ent_kill
he_clank:   ld (ix+6),6             ; blocked: Jenkin is pushed back
            ld a,(hit_dir)
            xor 1
            ld (pkdir),a
            ld a,4
            ld (pknock),a
            ret
he_boss:    ld a,(stg_bflags)
            and BF_STUN
            jr z,he_b1
            ld a,(b_stun)
            or a
            jr z,he_clank
he_b1:      ld (ix+6),30
            ld a,(hitdmg)
            ld b,a
            ld a,(ix+5)
            sub b
            jr c,he_bk
            jr z,he_bk
            ld (ix+5),a
            ld a,(b_pat)            ; struck while stalking: it reacts
            or a
            push af
            call z,boss_next
            pop af
            ld a,(ix+5)
            ; next phase?
            ld c,0
            ld hl,stg_bph2
            cp (hl)
            jr z,he_p2
            jr nc,he_ph
he_p2:      inc c
            inc hl
            cp (hl)
            jr z,he_p3
            jr nc,he_ph
he_p3:      inc c
he_ph:      ld a,(b_phase)
            cp c
            ret z
            ld a,c
            ld (b_phase),a
            xor a
            ld (b_ip),a
            ld (b_hide),a
            jp boss_next
he_bk:      xor a
            ld (ix+5),a
            ; fall into ent_kill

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
            ld (gs_boss),a
            xor a
            ld (b_hide),a
            ld (b_stun),a
            ld (ix+7),E_BELL
            push ix                 ; clear the arena of foes and shots
            ld hl,ents
            ld b,NENTS
ek_cl:      ld a,(hl)
            cp E_BOSS
            jr z,ek_cn
            ld (hl),0
ek_cn:      ld de,ES
            add hl,de
            djnz ek_cl
            pop ix
            call unpack_room        ; the exits open again
            ld a,(ix+1)
            add a,4
            ld (ix+1),a
            ld a,(ix+2)
            add a,4
            ld (ix+2),a
ek_puff:    ld (ix+0),E_PUFF
            ld (ix+4),12
            ld (ix+6),0
            ld (ix+8),0
            ret

; ---------------------------------------------------------------------
check_shutter:
            ld a,(stg_broom)
            ld b,a
            ld a,(roomidx)
            cp b
            ret nz
            ld a,(gs_boss)
            or a
            ret nz
            ld a,(f_shut)
            or a
            ret nz
            ld a,(px)               ; one step in from the edge is enough
            cp 8
            ret c
            cp 81
            ret nc
            ld a,(py)
            cp 16
            ret c
            cp 49
            ret nc
            ld a,1
            ld (f_shut),a
            ld a,(px)               ; a fall now puts him back here, inside
            ld (entry_x),a
            ld a,(py)
            ld (entry_y),a
            ld hl,ents              ; the boss starts at the far (top) end
            ld b,NENTS
            ld de,ES
cs_fb:      ld a,(hl)
            cp E_BOSS
            jr nz,cs_fn
            inc hl
            inc hl
            ld (hl),16
            jr cs_fd
cs_fn:      add hl,de
            djnz cs_fb
cs_fd:
            ld hl,room              ; every open edge tile becomes a shutter
            ld b,12
            ld de,1
            call shut_line
            ld hl,room+72
            ld b,12
            ld de,1
            call shut_line
            ld hl,room
            ld b,7
            ld de,12
            call shut_line
            ld hl,room+11
            ld b,7
            ld de,12
            call shut_line
            xor a
            ld (b_ip),a
            ld (b_phase),a
            ld (b_hide),a
            ld (b_stun),a
            ld (b_sub),a
            ld a,7                  ; wait a moment, then the script
            ld (b_pat),a
            ld a,50                 ; a breath before the fight starts
            ld (b_cnt),a
            ld hl,(stg_tboss)
            jp msg_screen
shut_line:  ld a,(hl)
            call tflag
            and TF_SOLID
            jr nz,sl_n
            ld a,(stg_shut)
            ld (hl),a
sl_n:       add hl,de
            djnz shut_line
            ret

check_shrine:
            ld a,(px)
            add a,4
            ld b,a
            ld a,(py)
            add a,4
            ld c,a
            call tile_at
            call tflag
            and TF_SHRINE
            jr nz,cs_on
            ld (on_shrine),a
            ret
cs_on:      ld a,(on_shrine)
            or a
            ret nz
            inc a
            ld (on_shrine),a
            ld a,(roomidx)
            ld (gs_cproom),a
            ld a,b
            and $F8
            ld (gs_cpx),a
            ld a,c
            sub 8
            and $F8
            add a,8
            ld (gs_cpy),a
            ld a,(gs_maxhp)
            ld (php),a
            call save_game
            ld hl,txt_shrine
            jp msg_screen

; ===================================================================== rooms
; a = room index -> hl = its 43 bytes
room_ptr:
            ld hl,(stg_rooms)
            ld de,43
            or a
            ret z
            ld b,a
rp_l:       add hl,de
            djnz rp_l
            ret

; room (roomidx) -> room buffer, with its doors, switch and beat applied
unpack_room:
            ld a,(roomidx)
            call room_ptr
            ld de,room
            ld b,42
ur_l:       ld a,(hl)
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
            djnz ur_l
            ld a,(hl)
            ld (rprops),a
            ld hl,gs_doorbits
            ld a,(roomidx)
            call test_bit
            call nz,open_doors
            ld a,(gs_switch)
            or a
            ld bc,$0D0E
            call nz,swap_pair
            ld a,(pulse_st)
            or a
            ld bc,$0B0C
            call nz,swap_pair
            ret

load_room:
            ld a,(roomy)
            ld b,a
            ld a,(stg_w)
            ld c,a
            ld a,(roomx)
            inc b
            jr lr_c
lr_m:       add a,c
lr_c:       djnz lr_m
            ld (roomidx),a
            ld hl,gs_visbits        ; remember this room for the map
            call set_bit
            call unpack_room
            xor a
            ld (f_shut),a
            ld (pslide),a
            ld a,(px)
            ld (entry_x),a
            ld a,(py)
            ld (entry_y),a
            ld a,(rprops)           ; dark, unless its lamp is lit
            and 16
            jr z,lr_dk
            ld hl,gs_litbits
            ld a,(roomidx)
            call test_bit
            ld a,0
            jr nz,lr_dk
            inc a
lr_dk:      ld (dark),a
            ld hl,ents
            ld b,NENTS*ES
            xor a
lr_clr:     ld (hl),a
            inc hl
            djnz lr_clr
            ld hl,(stg_ents)        ; walk to this room's list
            ld a,(roomidx)
            or a
            jr z,lr_got
            ld c,a
lr_skip:    ld a,(hl)
            ld b,a
            add a,a
            add a,b
            inc a
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            dec c
            jr nz,lr_skip
lr_got:     ld a,(hl)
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
            ld c,a
            cp E_KEY
            jr nz,st_1
            ld hl,gs_keybits
            jr st_bit
st_1:       cp E_VESSEL
            jr z,st_v
            cp E_STASH
            jr nz,st_2
st_v:       ld hl,gs_vesbits
st_bit:     ld a,(roomidx)
            call test_bit
            ret nz
            jr st_3
st_2:       cp E_BOSS
            jr nz,st_3
            ld a,(gs_boss)
            or a
            ret nz
st_3:       ld a,d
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
            ld de,ES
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
            call rand
            and 63
            add a,30
            ld (ix+9),a
            xor a
            ld (ix+6),a
            ld (ix+7),a
            ld (ix+8),a
            inc a
            ld (ix+5),a
            ld a,c
            cp E_BOSS
            jr nz,sp_1
            ld a,(stg_bhp)
            ld (ix+5),a
            jr sp_done
sp_1:       cp E_BOULDER
            jr nz,sp_2
            ld (ix+3),0             ; boulders roll down from where they start
            ld (ix+7),e
            ld (ix+9),d
            jr sp_done
sp_2:       cp E_BOSS
            jr nc,sp_done
            call get_edef
            inc hl
            ld a,(hl)
            ld (ix+5),a
sp_done:    pop bc
            pop hl
            or a
            ret

; ix = enemy (type 1..4) -> hl = its 4-byte description
get_edef:
            ld a,(ix+0)
            dec a
            add a,a
            add a,a
            ld hl,stg_edef
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ret

; ===================================================================== entities
update_ents:
            ld ix,ents
            ld b,NENTS
ue_loop:    push bc
            ld a,(ix+0)
            or a
            call nz,ue_dispatch
            ld de,ES
            add ix,de
            pop bc
            djnz ue_loop
            ret

ue_dispatch:
            cp E_BOSS
            jp c,ai_enemy
            jp z,ai_boss
            cp E_PUFF
            jp z,ai_puff
            cp E_SHURI
            jp z,ai_shuri
            cp E_SHOT
            jp z,ai_shot
            cp E_BOULDER
            jp z,ai_boulder
            jp ai_pickup

; ---- enemies: shared part
ai_enemy:
            call get_edef
            ld a,(hl)
            ld (cur_beh),a
            inc hl
            inc hl
            ld a,(hl)
            ld (cur_spd),a
            inc hl
            ld a,(hl)
            ld (cur_flg),a
            and EF_FLY
            ld a,TF_SOLID
            jr nz,ae_1
            ld a,TF_SOLID+TF_HURT
ae_1:       ld (smask),a
            call ent_hurt
            jr c,ae_touch
            ld a,(cur_beh)
            or a
            call z,beh_hop
            ld a,(cur_beh)
            dec a
            call z,beh_float
            ld a,(cur_beh)
            cp 2
            call z,beh_walk
            ld a,(cur_beh)
            cp 3
            call z,beh_charge
            ld a,(cur_beh)
            cp 4
            call z,beh_turret
            ld a,(cur_beh)
            cp 5
            call z,beh_tele
            ld a,(cur_beh)
            cp 6
            call z,beh_dive
ae_touch:   ld a,(ix+8)
            bit 7,a
            ret nz
            jp ent_touch

; move now? z = yes (frame & speed mask == 0)
spd_ok:     ld a,(cur_spd)
            ld b,a
            ld a,(frame)
            and b
            ret

; new direction: half the time toward Jenkin
pick_dir:
            call dir_to_player
            ld c,a
            call rand
            and 1
            ld a,c
            jr z,pd_set
            call rand
            and 3
pd_set:     ld (ix+3),a
            call rand
            and 31
            add a,10
            ld (ix+4),a
            ret

; kappa: hops toward Jenkin
beh_hop:
            dec (ix+4)
            call z,pick_dir
            ld a,(frame)            ; 8 frames moving, 8 resting
            and 8
            ret nz
            call spd_ok
            ret nz
            ld a,(ix+3)
            call ent_step
            ret nc
            ld (ix+4),1
            ret

; walkers: march, turn at walls, sometimes shoot
beh_walk:
            dec (ix+4)
            jr nz,bw_move
            call pick_dir
            ld a,(cur_flg)
            and EF_SHOOT
            jr z,bw_move
            call rand
            and 1
            call z,ent_shoot
bw_move:    call spd_ok
            ret nz
            ld a,(ix+3)
            call ent_step
            ret nc
            call rand
            and 3
            ld (ix+3),a
            ret

; floaters: hover, then drift on a bouncing diagonal
beh_float:
            dec (ix+4)
            jr nz,fl_mv
            call rand
            and 3
            ld (ix+3),a
            call rand
            and 63
            add a,20
            ld (ix+4),a
fl_mv:      ld a,(frame)
            and 16
            ret nz
            call spd_ok
            ret nz
            ld a,(ix+3)
            and 1
            ld a,3
            jr z,fl_x
            ld a,2
fl_x:       call ent_step
            jr nc,fl_y
            ld a,(ix+3)
            xor 1
            ld (ix+3),a
fl_y:       ld a,(ix+3)
            and 2
            ld a,0
            jr z,fl_y2
            ld a,1
fl_y2:      call ent_step
            ret nc
            ld a,(ix+3)
            xor 2
            ld (ix+3),a
            ret

; chargers: wander; when in line with Jenkin, rush him
beh_charge:
            ld a,(ix+8)
            or a
            jr nz,bc_dash
            call bw_move
            dec (ix+4)
            call z,pick_dir
            ld a,(px)
            sub (ix+1)
            call abs_a
            cp 5
            jr c,bc_al
            ld a,(py)
            sub (ix+2)
            call abs_a
            cp 5
            ret nc
bc_al:      ld a,(frame)
            and 3
            ret nz
            call dir_to_player
            ld (ix+3),a
            ld (ix+8),1
            ld (ix+9),40
            ret
bc_dash:    dec a
            jr nz,bc_rest
            dec (ix+9)
            jr z,bc_stop
            ld a,(ix+3)
            call ent_step
            jr c,bc_stop
            ld a,(ix+3)
            call ent_step
            ret nc
bc_stop:    ld (ix+8),2
            ld (ix+9),30
            ret
bc_rest:    dec (ix+9)
            ret nz
            ld (ix+8),0
            ret

; turrets: stand still, fire along a row or column
beh_turret:
            dec (ix+4)
            ret nz
            call rand
            and 31
            add a,50
            ld (ix+4),a
            call dir_to_player
            ld hl,d4to8
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            jp ent_shot_dir

; kitsune: show, throw foxfire, vanish, appear somewhere else
beh_tele:
            ld a,(ix+8)
            or a
            jr nz,bt_hid
            dec (ix+4)
            ld a,(ix+4)
            cp 30
            call z,ent_shoot
            ld a,(ix+4)
            or a
            ret nz
            ld (ix+8),$81
            ld (ix+4),40
            ret
bt_hid:     dec (ix+4)
            ret nz
            ld hl,offs_small
            call rand_spot
            ld (ix+1),d
            ld (ix+2),e
            ld (ix+8),0
            ld (ix+4),70
            ret

; tengu: float, then dive at Jenkin in a straight line
beh_dive:
            ld a,(ix+8)
            or a
            jr nz,bd_act
            call beh_float
            dec (ix+9)
            ret nz
            call aim8
            ld (ix+3),a
            ld (ix+8),1
            ld (ix+4),22
            ret
bd_act:     dec a
            jr nz,bd_rest
            dec (ix+4)
            jr z,bd_end
            ld a,(ix+3)
            call ent_step8
            jr c,bd_end
            ld a,(ix+3)
            call ent_step8
            ret nc
bd_end:     ld (ix+8),2
            ld (ix+4),25
            ld a,(ix+3)             ; back to a float direction
            and 3
            ld (ix+3),a
            ret
bd_rest:    dec (ix+4)
            ret nz
            ld (ix+8),0
            call rand
            and 63
            add a,50
            ld (ix+9),a
            ld (ix+4),20
            ret

; ---- shots
; fire one shot from ix at Jenkin
ent_shoot:
            call aim8
            ; fall into ent_shot_dir
; a = dir8: fire one shot from ix
ent_shot_dir:
            ld b,a
            ld a,(ix+1)
            ld d,a
            ld a,(ix+2)
            ld e,a
            ld a,(ix+0)
            cp E_BOSS
            jr nz,esd_1
            ld a,d
            add a,4
            ld d,a
            ld a,e
            add a,4
            ld e,a
esd_1:      ld a,b
            ; fall into spawn_shot
; a = dir8, d, e = where. keeps ix
spawn_shot:
            push ix
            push af
            ld a,E_SHOT
            call spawn
            pop bc
            jr c,ss_no
            ld a,b
            call dir8_vec
            ld a,d
            add a,a
            ld (ix+3),a
            ld a,e
            add a,a
            ld (ix+7),a
            ld (ix+4),70
ss_no:      pop ix
            ret

; a flame that stays put (d, e = where)
spawn_flame:
            push ix
            ld a,E_SHOT
            call spawn
            jr c,sf_no
            ld (ix+3),0
            ld (ix+7),0
            ld (ix+4),60
sf_no:      pop ix
            ret

ai_shot:
            dec (ix+4)
            jr z,shot_gone
            ld a,(ix+1)
            add a,(ix+3)
            ld (ix+1),a
            ld a,(ix+2)
            add a,(ix+7)
            ld (ix+2),a
            ld a,(ix+1)
            cp 92
            jr nc,shot_gone
            ld a,(ix+2)
            cp 6
            jr c,shot_gone
            cp 60
            jr nc,shot_gone
            ld a,(ix+3)
            or (ix+7)
            jr z,shot_t
            ld a,TF_SOLID
            ld (smask),a
            ld a,(ix+1)
            add a,4
            ld b,a
            ld a,(ix+2)
            add a,4
            ld c,a
            call solid_at
            jr nz,shot_gone
shot_t:     call ent_touch
            ret nc
shot_gone:  ld (ix+0),0
            ret

ai_boulder:
            ld a,TF_SOLID
            ld (smask),a
            ld a,(gs_switch)        ; a struck switch holds the boulders
            or a
            jr nz,abl_t
            xor a
            call ent_step
            jr c,abl_re
            xor a
            call ent_step
            jr nc,abl_t
abl_re:     ld a,(ix+9)
            ld (ix+1),a
            ld a,(ix+7)
            ld (ix+2),a
abl_t:      jp ent_touch

; ---- the oni lord
ai_boss:
            ld a,(ix+6)
            or a
            jr z,ab_0
            dec (ix+6)
ab_0:       ld a,(f_shut)
            or a
            ret z                   ; asleep until the arena closes
            ld a,(stg_bflags)
            and BF_FLY
            ld a,TF_SOLID
            jr nz,ab_m
            ld a,TF_SOLID+TF_HURT
ab_m:       ld (smask),a
            ld a,(stg_bspd)
            ld (cur_spd),a
            ld a,(b_stun)
            or a
            jr z,ab_1
            dec a
            ld (b_stun),a
            jp ent_touch
ab_1:       ld a,(b_pat)
            or a
            jp z,bp_stalk
            dec a
            jp z,bp_charge
            dec a
            jp z,bp_shoot
            dec a
            jp z,bp_ring
            dec a
            jp z,bp_hide
            dec a
            jp z,bp_summon
            dec a
            jp z,bp_leap
            ; 7: wait
bp_wait:    ld hl,b_cnt
            dec (hl)
            call z,boss_next
            jp ab_touch

; next step of the script for this phase
boss_next:
            ld a,(b_phase)
            add a,a
            ld hl,stg_scr
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,(b_ip)
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            cp $FF
            jr nz,bn_1
            xor a
            ld (b_ip),a
            jr boss_next
bn_1:       ld (b_pat),a
            inc hl
            ld a,(hl)
            ld (b_cnt),a
            ld hl,b_ip
            inc (hl)
            inc (hl)
            xor a
            ld (b_sub),a
            ld (b_tim),a
            ret

ab_touch:   ld a,(b_hide)
            or a
            ret nz
            jp ent_touch

; 0: walk toward Jenkin for (b_cnt) frames
bp_stalk:   ld hl,b_cnt
            dec (hl)
            jr nz,bs_1
            call boss_next
            jp ab_touch
bs_1:       call spd_ok
            jp nz,ab_touch
            call dir_to_player
            ld (ix+3),a
            call ent_step
            jp ab_touch

; 1: paw the ground, then charge until a wall; stunned there
bp_charge:  ld a,(b_sub)
            or a
            jr nz,bc_go
            ld hl,b_tim
            inc (hl)
            ld a,(hl)
            cp 18
            jp c,ab_touch
            call dir_to_player
            ld (ix+3),a
            ld a,1
            ld (b_sub),a
            ld a,70
            ld (b_tim),a
            jp ab_touch
bc_go:      ld a,(stg_bflags)
            and BF_TRAIL
            jr z,bc_nt
            ld a,(frame)
            and 3
            jr nz,bc_nt
            ld a,(ix+1)
            add a,4
            ld d,a
            ld a,(ix+2)
            add a,4
            ld e,a
            call spawn_flame
bc_nt:      ld hl,b_tim
            dec (hl)
            jr z,bc_wall
            ld b,3
bc_st:      push bc
            ld a,(ix+3)
            call ent_step
            pop bc
            jr c,bc_wall
            djnz bc_st
            jp ab_touch
bc_wall:    ld a,40
            ld (b_stun),a
            call boss_next
            jp ab_touch

; 2: (b_cnt) volleys of three shots
bp_shoot:   ld a,(b_sub)
            or a
            jr nz,bsh_1
            inc a
            ld (b_sub),a
            ld a,12
            ld (b_tim),a
bsh_1:      ld hl,b_tim
            dec (hl)
            jr nz,bsh_m
            ld (hl),24
            call aim8
            push af
            dec a
            call ent_shot_dir
            pop af
            push af
            call ent_shot_dir
            pop af
            inc a
            call ent_shot_dir
            ld hl,b_cnt
            dec (hl)
            call z,boss_next
bsh_m:      ld a,(frame)            ; drift slowly while shooting
            and 7
            jp nz,ab_touch
            call dir_to_player
            call ent_step
            jp ab_touch

; 3: a ring of eight shots, then a pause
bp_ring:    ld b,8
br_l:       push bc
            ld a,b
            call ent_shot_dir
            pop bc
            djnz br_l
            ld a,7
            ld (b_pat),a
            ld a,30
            ld (b_cnt),a
            jp ab_touch

; 4: sink out of sight, come up somewhere else
bp_hide:    ld a,1
            ld (b_hide),a
            ld hl,b_cnt
            dec (hl)
            ret nz
            ld hl,offs_big
            call rand_spot
            ld (ix+1),d
            ld (ix+2),e
            xor a
            ld (b_hide),a
            jp boss_next

; 5: call (b_cnt) helpers, then a pause
bp_summon:  ld a,(b_cnt)
            ld b,a
bsu_l:      push bc
            ld hl,offs_small
            call rand_spot
            ld a,(stg_bsum)
            push ix
            call spawn
            pop ix
            pop bc
            djnz bsu_l
            ld a,7
            ld (b_pat),a
            ld a,30
            ld (b_cnt),a
            jp ab_touch

; 6: leap at Jenkin in a straight line, land stunned
bp_leap:    ld a,(b_sub)
            or a
            jr nz,bl_go
            inc a
            ld (b_sub),a
            call aim8
            ld (ix+3),a
            ld a,30
            ld (b_tim),a
bl_go:      ld hl,b_tim
            dec (hl)
            jr z,bl_land
            ld a,TF_SOLID
            ld (smask),a
            ld a,(ix+3)
            call ent_step8
            jr c,bl_land
            ld a,(ix+3)
            call ent_step8
            jr c,bl_land
            ld a,(ix+3)
            call ent_step8
            jp nc,ab_touch
bl_land:    ld a,(ix+3)
            and 3
            ld (ix+3),a
            ld a,30
            ld (b_stun),a
            call boss_next
            jp ab_touch

; hl = offset list (entity size). -> d, e: a free spot away from Jenkin
rand_spot:
            ld (tmpw),hl
            ld a,(ix+1)
            ld d,a
            ld a,(ix+2)
            ld e,a
            ld b,16
rsp_l:      push bc
            push de
            call rand
            and 7
            add a,2
            add a,a
            add a,a
            add a,a
            ld b,a
            call rand
            and 3
            inc a
            add a,a
            add a,a
            add a,a
            add a,8
            ld c,a
            ld a,(px)               ; not right on top of Jenkin
            sub b
            call abs_a
            cp 20
            jr nc,rsp_far
            ld a,(py)
            sub c
            call abs_a
            cp 20
            jr c,rsp_no
rsp_far:    ld hl,(tmpw)
            call box_free
            jr c,rsp_no
            pop de
            pop de
            ld d,b
            ld e,c
            ret
rsp_no:     pop de
            pop bc
            djnz rsp_l
            ret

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
            ld a,TF_SOLID
            ld (smask),a
            ld b,2
            ld a,(gs_shlv)
            or a
            jr z,sh_mv
            inc b
sh_mv:      push bc
            ld a,(ix+3)
            call ent_step
            pop bc
            jr c,sh_block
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
            ld a,1
            ld (hitdmg),a
            call hit_enemies
            ret nc
            ld a,(gs_shlv)          ; steel shuriken fly on through
            or a
            ret nz
sh_gone:    ld (ix+0),0
            ret
sh_block:   ld a,(ix+3)             ; hit a wall: was it a switch?
            call dir_delta
            ld a,d
            add a,a
            add a,a
            add a,d
            add a,(ix+1)
            add a,4
            ld b,a
            ld a,e
            add a,a
            add a,a
            add a,e
            add a,(ix+2)
            add a,4
            ld c,a
            call tile_at
            call tflag
            bit 7,a
            call nz,hit_switch
            jr sh_gone

ai_pickup:
            call player_box
            call ent_box
            call box_overlap
            ret nc
            ld a,(ix+0)
            ld (ix+0),0
            cp E_HEART
            jr nz,pk_1
            ld a,(gs_maxhp)
            ld b,a
            ld a,(php)
            cp b
            ret nc
            inc a
            ld (php),a
            ret
pk_1:       cp E_GEM
            jr nz,pk_2
            ld a,1
            jp add_gems
pk_2:       cp E_KEY
            jr nz,pk_3
            ld hl,gs_keys
            inc (hl)
            ld hl,gs_keybits
            ld a,(roomidx)
            call set_bit
            ld hl,txt_key
            jp msg_screen
pk_3:       cp E_VESSEL
            jr nz,pk_4
            ld hl,gs_vesbits
            ld a,(roomidx)
            call set_bit
            ld hl,gs_maxhp
            ld a,(hl)
            cp 9
            jr nc,pk_3b
            inc (hl)
pk_3b:      ld a,(hl)
            ld (php),a
            ld hl,txt_vessel
            jp msg_screen
pk_4:       cp E_STASH
            jr nz,pk_5
            ld hl,gs_vesbits
            ld a,(roomidx)
            call set_bit
            ld hl,txt_stash
            call msg_screen
            ld a,10
            jp add_gems
pk_5:       ld a,1                  ; shrine bell
            ld (f_seal),a
            ret

; a = gems to add. Reaching a milestone earns an upgrade
add_gems:
            ld hl,(gs_gems)
            ld e,a
            ld d,0
            add hl,de
            ld de,999
            push hl
            or a
            sbc hl,de
            pop hl
            jr c,ag_1
            ex de,hl
ag_1:       ld (gs_gems),hl
ms_check:
            ld a,(gs_ms)
            cp NMS
            ret nc
            ld l,a
            ld h,0
            ld e,l
            ld d,h
            add hl,hl
            add hl,de
            ld de,ms_tab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            push hl
            ld hl,(gs_gems)
            or a
            sbc hl,de
            pop hl
            ret c
            ld a,(hl)
            ld hl,gs_ms
            inc (hl)
            push af
            ld hl,gs_swlv
            or a
            jr z,ms_up
            cp 3
            jr z,ms_up
            ld hl,gs_shlv
            cp 2
            jr z,ms_up
            cp 4
            jr z,ms_up
            ld hl,gs_maxhp          ; a heart
            ld a,(hl)
            cp 9
            jr nc,ms_h
ms_up:      inc (hl)
ms_h:       ld a,(gs_maxhp)
            ld (php),a
            pop af
            add a,a
            ld hl,ms_txt
            add a,l
            ld l,a
            adc a,h
            sub l
            ld h,a
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call msg_screen
            jr ms_check

; gems needed, reward (0 katana, 1 heart, 2 shuriken, 3 katana, 4 shuriken)
NMS         equ 7
ms_tab:     dw 15
            db 0
            dw 35
            db 1
            dw 60
            db 2
            dw 90
            db 1
            dw 125
            db 3
            dw 165
            db 1
            dw 210
            db 4
ms_txt:     dw txt_ms0, txt_ms1, txt_ms2, txt_ms3, txt_ms4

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

; a = dir. move the entity 1 px if free (smask). carry = blocked
ent_step:
            call dir_delta
            jr ent_move
; a = dir8. move one step on a diagonal or straight
ent_step8:
            call dir8_vec
ent_move:
            ld a,(ix+1)
            add a,d
            ld b,a
            ld a,(ix+2)
            add a,e
            ld c,a
            call ent_offs
            call box_free
            ret c
            ld (ix+1),b
            ld (ix+2),c
            ret

ent_offs:   ld hl,offs_small
            ld a,(ix+0)
            cp E_BOSS
            jr nz,eo_1
            ld hl,offs_big
eo_1:       cp E_SHURI
            ret nz
            ld hl,offs_tiny
            ret

offs_small: db 1,6,$FF
offs_big:   db 1,8,14,$FF
offs_tiny:  db 3,4,$FF

; d, e = Jenkin minus entity (boss: from its middle)
to_player:
            ld a,(px)
            sub (ix+1)
            ld d,a
            ld a,(py)
            sub (ix+2)
            ld e,a
            ld a,(ix+0)
            cp E_BOSS
            ret nz
            ld a,d
            sub 4
            ld d,a
            ld a,e
            sub 4
            ld e,a
            ret

; a = direction from entity toward Jenkin (major axis)
dir_to_player:
            call to_player
            ld a,d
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

; a = dir8 from entity toward Jenkin
aim8:
            call to_player
            ld a,d
            call abs_a
            ld h,a                  ; |dx|
            ld a,e
            call abs_a
            ld l,a                  ; |dy|
            add a,a
            cp h
            jr nc,am_1
            xor a                   ; mostly sideways: E or W
            bit 7,d
            ret z
            ld a,4
            ret
am_1:       ld a,h
            add a,a
            cp l
            jr nc,am_2
            ld a,2                  ; mostly up/down: S or N
            bit 7,e
            ret z
            ld a,6
            ret
am_2:       bit 7,d                 ; diagonal
            jr nz,am_w
            ld a,1
            bit 7,e
            ret z
            ld a,7
            ret
am_w:       ld a,3
            bit 7,e
            ret z
            ld a,5
            ret

; hurt Jenkin if he touches ix. carry = he was hit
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
            scf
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
            ld c,1
            ld b,6
            ld a,(ix+0)
            cp E_BOSS
            jr nz,eb_1
            ld b,14
eb_1:       cp E_SHOT
            jr nz,eb_2
            ld bc,$0402
eb_2:       ld a,(ix+1)
            add a,c
            ld (boxb),a
            ld a,(ix+2)
            add a,c
            ld (boxb+1),a
            ld a,b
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

; b = x, c = y. nz if blocked for the current mover (smask). keeps bc, de
solid_at:
            call tile_at
            call tflag
            ld hl,smask
            and (hl)
            ret

; b = x, c = y of an 8x8 (or 16x16) box, hl = offset list.
; carry if any test point is blocked. keeps bc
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
