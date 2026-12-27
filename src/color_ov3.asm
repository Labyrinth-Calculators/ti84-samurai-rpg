; Overlay 3 of the color version: pause
            include "color_main.inc"
            org OVL
            ld hl,C_PANEL
            ld (pen),hl
            ld (txt_bg),hl
            ld bc,$1819             ; a 48 x 15 box in the middle
            ld de,$300F
            call fill
            ld hl,C_GOLD
            ld (pen),hl
            ld bc,$1819
            ld de,$300F
            call rect
            ld hl,txt_paused
            ld de,$251E
            call draw_str
            ld a,1
            ld (redraw),a
            call lcd_copy
            call read_keys
pz_wait:    call frame_delay
            call read_keys
            ld a,(newkeys2)
            and 2                   ; ENTER again
            jp nz,pz_done
            ld a,(newkeys)
            bit K_2ND,a
            jr z,pz_wait
            jp pz_done
