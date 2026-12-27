; MODE: the status screen.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

; MODE: what Jenkin carries and how the stage stands
status_screen:
            call clr_gbuf
            call draw_border
            ld hl,(stg_tname)
            ld de,$0303
            call draw_str
            ld hl,txt_st_keys
            ld de,$040C
            call draw_str
            ld a,(gs_keys)
            ld de,$2C0C
            call draw_num1
            ld hl,txt_st_boss
            ld de,$0413
            call draw_str
            ld a,(gs_boss)
            or a
            ld hl,txt_beaten
            jr nz,ss_1
            ld hl,txt_awake
ss_1:       ld de,$2C13
            call draw_str
            ld hl,txt_st_gems
            ld de,$041A
            call draw_str
            ld hl,(gs_gems)
            ld de,$2C1A
            call draw_num3
            ld a,(gs_ms)            ; next milestone
            cp NMS
            jr nc,ss_2
            ld l,a
            ld h,0
            ld e,l
            ld d,h
            add hl,hl
            add hl,de
            ld de,ms_tab
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            push hl
            ld hl,txt_st_next
            ld de,$401A-$300*COLOR  ; a gap before the number
            call draw_str
            pop hl
            ld de,$501A
            call draw_num3
ss_2:       ld hl,txt_st_katana
            ld de,$0421
            call draw_str
            ld a,(gs_swlv)
            inc a
            ld de,$2C21
            call draw_num1
            ld hl,txt_st_shuri
            ld de,$0428
            call draw_str
            ld a,(gs_shlv)
            inc a
            ld de,$2C28
            call draw_num1
            ld hl,txt_bells
            ld de,$042F
            call draw_str
            ld a,(gs_bells)
            ld de,$202F
            call draw_num1
            ld hl,txt_press
            ld de,$4237
            call draw_str
            call lcd_copy
            jp wait_2nd
