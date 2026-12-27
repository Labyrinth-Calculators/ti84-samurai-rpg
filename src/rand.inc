; Random numbers.
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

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
