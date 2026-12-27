; Overlay 2 of the color version: the map
            include "color_main.inc"
            org OVL
            include "map.inc"

; a room on the map: b, c, d, e = box
map_room:   push bc
            push de
            push de
            ld hl,C_ROOM
            ld (pen),hl
            ld a,(roomidx)
            ld h,a
            ld a,(mp_i)
            cp h
            jr nz,mr_1
            ld hl,C_RED             ; Jenkin is in this one
            ld (pen),hl
mr_1:       call fill
            pop de
            ld hl,C_GOLD
            ld (pen),hl
            pop de
            pop bc
            jp rect
