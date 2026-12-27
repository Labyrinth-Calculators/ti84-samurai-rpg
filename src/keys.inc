; Keypad.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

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
            ld b,KEYWAIT
kg_1:       djnz kg_1
            ld a,c
            out ($01),a
            ld b,KEYWAIT
kg_2:       djnz kg_2
            in a,($01)
            cpl
            pop bc
            ret
