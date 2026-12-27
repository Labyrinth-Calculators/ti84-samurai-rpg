; Overlay 0 of the color version: makes the files (first time), then the
; title screen. Leaves to title_play or title_new.
            include "color_main.inc"
            org OVL
            ld a,(inited)
            or a
            call z,init
            call picture
            ld hl,C_GROUND
            ld (txt_bg),hl
            ld hl,txt_bells
            ld de,$0632
            call draw_str
            ld a,(gs_bells)
            ld de,$2232
            call draw_num1
            ld hl,txt_gems
            ld de,$3632
            call draw_str
            ld hl,(gs_gems)
            ld de,$4E32
            call draw_num3
            ld hl,txt_title3
            ld de,$0639
            call draw_str
            ld hl,txt_title5
            ld de,$3639
            call draw_str
            ld hl,txt_title4
            ld de,$0640
            call draw_str
            call lcd_copy
            call read_keys
tw_loop:    call read_keys
            call frame_delay
            call rand               ; stir the random generator
            ld a,(newkeys)
            bit K_2ND,a
            jp nz,title_play
            bit K_MODE,a
            jp nz,title_new
            jr tw_loop

; the title picture: 160x120, 16 colors, runs of (length-1)*16 + color
picture:
            ld hl,name_data
            call find_var
            call rd_open
            ld hl,D_PIC+2
            call rd_skip
            ld de,PAL
            ld bc,32
            call rd_bytes
            call lcd_setup
            ld a,1
            ld (picleft),a          ; bytes left in CBUF: fetch at once
            ld c,120
            xor a
            ld (tmp1),a             ; pixels left in the run
pi_row:     push bc
            ld de,txtbuf
            ld b,160
pi_px:      ld a,(tmp1)
            or a
            jr nz,pi_run
            push bc
            push de
            ld hl,picleft
            dec (hl)
            jr nz,pi_have
            ld de,CBUF
            ld bc,128
            call rd_bytes
            ld a,128
            ld (picleft),a
            ld hl,CBUF
            ld (tmpw),hl
pi_have:    ld hl,(tmpw)
            ld a,(hl)
            inc hl
            ld (tmpw),hl
            pop de
            pop bc
            ld l,a
            and 15
            add a,a                 ; place of the color in PAL
            ld (tmp2),a
            ld a,l
            rrca
            rrca
            rrca
            rrca
            and 15
            inc a
pi_run:     dec a
            ld (tmp1),a
            ld a,(tmp2)
            ld (de),a
            inc de
            djnz pi_px
            call pi_send            ; every row twice
            call pi_send
            pop bc
            dec c
            jr nz,pi_row
            ret
pi_send:    ld hl,txtbuf
            ld b,160
            ld d,PAL/256
pi_s:       ld e,(hl)
            inc hl
            ld a,(de)
            ld c,a
            inc e
            ld a,(de)
            out ($11),a
            ld e,a
            ld a,c
            out ($11),a
            ld a,e                  ; two pixels wide
            out ($11),a
            ld a,c
            out ($11),a
            djnz pi_s
            ret

; Find or make ONICSAVE, make the work AppVar ONICTMP, load the art
init:
            ld a,1
            ld (inited),a
            ld hl,name_tmp          ; left over from a crash? remove it
            call find_var
            jr c,in_1
            rst $28
            dw _DelVarArc
in_1:       ld hl,name_save
            call find_var
            jr nc,in_have
            ld hl,GS_SIZE
            call create
            ld (savep),de
            ld h,d
            ld l,e
            ld b,GS_SIZE
in_z:       ld (hl),0
            inc hl
            djnz in_z
            jr in_tmp
in_have:    ld a,b
            or a
            ld hl,os_unarc
            jr nz,in_fail
            inc de
            inc de
            ld (savep),de
in_tmp:     ld hl,name_tmp
            call find_var
            ld hl,TMP_SIZE
            call create
            ld (sbase),de
            ld hl,MAXSTAGE_C
            add hl,de
            ld (gbase),hl
            ex de,hl
            ld hl,D_GFX
            ld bc,G_SIZE
            call data_read
            ld hl,(savep)
            ld de,gs
            ld bc,GS_SIZE
            ldir
            ret

; hl = size, name in OP1 -> de = data of the new AppVar
create:
            push hl
            rst $28
            dw _MemChk
            pop de
            push de
            or a
            sbc hl,de
            jr c,cr_low
            ld de,200
            sbc hl,de
            jr c,cr_low
            pop hl
            rst $28
            dw _CreateAppVar
            inc de
            inc de
            ret
cr_low:     ld hl,os_lowram
in_fail:    ld (osmsg),hl
            jp quit
