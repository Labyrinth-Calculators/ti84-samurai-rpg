; GRAPH: the map screen.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

; GRAPH: map of the stage. Rooms you have visited, Jenkin's spot,
; the paths between rooms and the boss room
map_screen:
            call clr_gbuf
            call draw_border
            ld hl,(stg_tname)
            ld de,$0303
            call draw_str
            xor a
            ld (mp_i),a
mp_room:    ld a,(mp_i)
            ld hl,gs_visbits
            call test_bit
            jp z,mp_next
            call mp_origin          ; mp_x, mp_y = room's corner
            ld a,(mp_x)
            ld b,a
            ld a,(mp_y)
            ld c,a
            ld a,(stg_mbw)
            ld d,a
            ld a,(stg_mbh)
            ld e,a
            if COLOR
            call map_room           ; filled, and marked if Jenkin is here
            else
            call rect
            endif
            ld a,(mp_i)
            call room_ptr
            ld de,42
            add hl,de
            ld a,(hl)               ; exits: bit 0 N, 1 S, 2 W, 3 E
            ld (tmp2),a
            ld a,(stg_mbh)          ; middle of the box
            srl a
            ld e,a
            ld a,(stg_mbw)
            srl a
            ld d,a
            ld a,(tmp2)
            bit 3,a
            jr z,mp_noe
            ld a,(mp_x)
            ld hl,stg_mbw
            add a,(hl)
            ld b,a
            ld a,(mp_y)
            add a,e
            ld c,a
            push de
            ld a,(stg_msx)
            sub (hl)
            ld d,a
            call hline
            pop de
mp_noe:     ld a,(tmp2)
            bit 1,a
            jr z,mp_nos
            ld a,(mp_x)
            add a,d
            ld b,a
            ld a,(mp_y)
            ld hl,stg_mbh
            add a,(hl)
            ld c,a
            push de
            ld a,(stg_msy)
            sub (hl)
            ld d,a
            call vline
            pop de
mp_nos:     ld a,(tmp2)             ; north and west links too, so a way
            bit 2,a                 ; into an unseen room always shows
            jr z,mp_now
            ld a,(stg_msx)
            ld hl,stg_mbw
            sub (hl)
            ld b,a
            ld a,(mp_x)
            sub b
            ld b,a
            ld a,(mp_y)
            add a,e
            ld c,a
            push de
            ld a,(stg_msx)
            sub (hl)
            ld d,a
            call hline
            pop de
mp_now:     ld a,(tmp2)
            bit 0,a
            jr z,mp_non
            ld a,(stg_msy)
            ld hl,stg_mbh
            sub (hl)
            ld c,a
            ld a,(mp_y)
            sub c
            ld c,a
            ld a,(mp_x)
            add a,d
            ld b,a
            push de
            ld a,(stg_msy)
            sub (hl)
            ld d,a
            call vline
            pop de
mp_non:     ; boss room still guarded: draw a '!'
            ld a,(stg_broom)
            ld b,a
            ld a,(mp_i)
            cp b
            jr nz,mp_nob
            ld a,(gs_boss)
            or a
            jr nz,mp_nob
            push de
            ld a,(mp_x)
            add a,d
            dec a
            ld d,a
            ld a,(mp_y)
            add a,e
            sub 2
            ld e,a
            if COLOR
            ld hl,C_RED
            ld (txt_fg),hl
            ld hl,C_ROOM
            ld (txt_bg),hl
            endif
            ld a,37                 ; '!'
            call draw_char
            pop de
mp_nob:     ld a,(roomidx)          ; Jenkin's room: a solid block
            ld b,a
            ld a,(mp_i)
            cp b
            jr nz,mp_next
            ld a,(mp_x)
            add a,d
            dec a
            ld b,a
            ld a,(mp_y)
            add a,e
            dec a
            ld c,a
            if COLOR
            ld hl,C_CREAM
            ld (pen),hl
            endif
            ld d,3
            call hline
            inc c
            call hline
            inc c
            call hline
            if COLOR
            ld hl,C_GOLD
            ld (pen),hl
            endif
mp_next:    ld hl,mp_i
            inc (hl)
            ld a,(stg_n)
            cp (hl)
            jp nz,mp_room
            if COLOR
            ld hl,C_PANEL
            ld (txt_bg),hl
            endif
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
            ld hl,stg_w
mo_div:     cp (hl)
            jr c,mo_done
            sub (hl)
            inc b
            jr mo_div
mo_done:    ld c,a                  ; c = column, b = row
            ld a,(stg_mx)
            inc c
            jr mo_xc
mo_xl:      ld hl,stg_msx
            add a,(hl)
mo_xc:      dec c
            jr nz,mo_xl
            ld (mp_x),a
            ld a,(stg_my)
            inc b
            jr mo_yc
mo_yl:      ld hl,stg_msy
            add a,(hl)
mo_yc:      djnz mo_yl
            ld (mp_y),a
            ret
