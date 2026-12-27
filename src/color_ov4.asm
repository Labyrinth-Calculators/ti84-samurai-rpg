; Overlay 4 of the color version: reads a stage
            include "color_main.inc"
            org OVL
; stage gs_stage -> ONICTMP, header -> stg, its colors -> PAL
            ld a,(gs_stage)
            add a,'0'
            ld (name_stage+7),a
            ld hl,name_stage
            call find_var
            ld hl,txt_missing
            jp c,fatal
            call rd_open
            ld de,scratch
            ld bc,2
            call rd_bytes
            ld bc,(scratch)
            ld hl,MAXSTAGE_C
            or a
            sbc hl,bc
            ld hl,txt_missing
            jp c,fatal
            ld de,(sbase)
            call rd_bytes
            ld ix,(sbase)
            ld a,(ix+0)
            cp 'C'
            ld hl,txt_missing
            jp nz,fatal
            ld de,40            ; make the header pointers absolute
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
            ; colors: 16 tile, 16 engine, 16 stage sprite, 16 dimmed tile
            ld hl,(stg_tgfx)
            ld de,PAL
            call copy32
            push hl
            ld hl,(gbase)
            ld bc,G_PAL
            add hl,bc
            call copy32
            pop hl
            call copy32
            ld (stg_tgfx),hl    ; the tiles start behind their colors
            ld hl,PAL
            ld b,16
ls_dim:     ld c,(hl)
            inc l
            ld a,(hl)
            inc l
            srl a
            rr c
            and $7B             ; each part halved: no bits run over
            ld (tmpw),a
            ld a,c
            and $EF
            ld (de),a
            inc e
            ld a,(tmpw)
            ld (de),a
            inc e
            djnz ls_dim
            jp lcd_clear
copy32:     ld bc,32
            ldir
            ret


; paint the whole LCD in the color around the game screen
lcd_clear:  call lcd_setup
            ld hl,C_NIGHT
            ld de,30                ; 30 * 256 * 10 pixels
            ld bc,$0011
lc_l:       push de
            ld e,10
lc_p:       out (c),h
            out (c),l
            dec e
            jr nz,lc_p
            pop de
            djnz lc_l
            dec e
            jr nz,lc_l
            ld a,1
            ld (redraw),a
            ret

