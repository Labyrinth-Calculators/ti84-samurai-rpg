; Menu choices, stage start, main loop, game over, saving.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

title_play:
            ld a,(gs_valid)
            or a
            jr z,title_new
            ld a,(gs_stage)
            cp 10
            jr c,tp_go
            ld hl,txt_done
            call msg_screen
            jp title
tp_go:      ld a,(gs_cproom)
            cp $FF
            jp z,begin_stage
            call load_stage
            ld a,(gs_rvalid)
            or a
            jp z,resume
            xor a                   ; back to the exact spot of the quit
            ld (gs_rvalid),a
            call respawn
            ld a,(gs_rroom)
            call rs_room            ; roomx, roomy from that room
            ld a,(gs_rx)
            ld (px),a
            ld a,(gs_ry)
            ld (py),a
            ld a,(gs_rhp)
            ld (php),a
            jp game_start
title_new:
            ld hl,gs
            ld b,GS_SIZE
            xor a
tn_clr:     ld (hl),a
            inc hl
            djnz tn_clr
            inc a
            ld (gs_stage),a
            ld a,3
            ld (gs_maxhp),a
            ld hl,txt_intro1
            call msg_screen
            ld hl,txt_intro2
            call msg_screen
            ld hl,txt_intro3
            call msg_screen
            ; fall through

; start the stage in gs_stage from its beginning
begin_stage:
            call load_stage
            ld hl,GS_STAGE
            ld b,GS_STAGE_N
            xor a
bs_clr:     ld (hl),a
            inc hl
            djnz bs_clr
            ld a,(stg_sroom)
            ld (gs_cproom),a
            ld a,(stg_sx)
            ld (gs_cpx),a
            ld a,(stg_sy)
            ld (gs_cpy),a
            ld hl,(stg_tintro)
            call msg_screen
            call save_game
resume:
            call respawn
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
            ld a,(sw_cool)
            or a
            jr z,ml_1
            dec a
            ld (sw_cool),a
ml_1:       call pulse_tick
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
respawn:                            ; put Jenkin at the checkpoint
            ld a,(gs_maxhp)
            ld (php),a
            xor a
            ld (pinv),a
            ld (patk),a
            ld (pknock),a
            ld (pwalk),a
            ld (f_seal),a
            ld (pslide),a
            ld a,1
            ld (pdir),a
            ld a,(gs_cpx)
            ld (px),a
            ld a,(gs_cpy)
            ld (py),a
            ld a,(gs_cproom)
rs_room:    ld b,0                  ; room index a -> roomx, roomy
            ld hl,stg_w
rs_div:     cp (hl)
            jr c,rs_done
            sub (hl)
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
            ld a,(gs_stage)
            ld (gs_bells),a
            ld hl,(stg_tclear)
            call msg_screen
            ld hl,gs_stage
            inc (hl)
            ld hl,GS_STAGE
            ld b,GS_STAGE_N
            xor a
sc_clr:     ld (hl),a
            inc hl
            djnz sc_clr
            dec a
            ld (gs_cproom),a        ; $FF: next stage starts from the top
            call save_game
            ld a,(gs_stage)
            cp 10
            jp c,begin_stage
            ld hl,txt_ending1
            call msg_screen
            ld hl,txt_ending2
            call msg_screen
            jp title

save_game:
            ld a,1
            ld (gs_valid),a
            ld hl,gs
            ld de,(savep)
            ld bc,GS_SIZE
            ldir
            ret
