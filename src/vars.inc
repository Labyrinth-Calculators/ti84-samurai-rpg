; RAM layout and constants (the includer sets VARS).
; Shared by the monochrome game (oniblade.asm) and the color one (color.asm).

; ---- key bits returned by read_keys
K_DOWN      equ 0
K_LEFT      equ 1
K_RIGHT     equ 2
K_UP        equ 3
K_2ND       equ 4
K_ALPHA     equ 5
K_MODE      equ 6
K_CLEAR     equ 7

; ---- tile flags (one byte per tile, from the stage file)
TF_SOLID    equ 1
TF_CUT      equ 2
TF_SLOW     equ 4               ; mud
TF_ICE      equ 8               ; SLOW + ICE together = conveyor (dir = tile & 3)
TF_HURT     equ 16              ; pit / lava
TF_DOOR     equ 32
TF_SHRINE   equ 64
TF_SWITCH   equ 128
; tiles 11/12 swap on the stage's beat, 13/14 swap when a switch is hit,
; 15 is what lies off the screen (always solid)

; ---- entity types (1-4: the stage's own enemy kinds)
E_BOSS      equ 5
E_PUFF      equ 6
E_HEART     equ 7
E_GEM       equ 8
E_KEY       equ 9
E_VESSEL    equ 10
E_BELL      equ 11
E_SHURI     equ 12
E_SHOT      equ 13
E_BOULDER   equ 14
E_STASH     equ 15

; enemy behaviours and flags (stage file, 4 bytes per kind)
EF_ARMOR    equ 1               ; front is armored
EF_FLY      equ 2               ; floats over pits and lava
EF_SHOOT    equ 4               ; walkers sometimes shoot
; boss flags
BF_STUN     equ 1               ; only hurt while stunned
BF_TRAIL    equ 2               ; charges leave flames
BF_FLY      equ 4

NENTS       equ 10
ES          equ 10              ; bytes per entity
MAXSTAGE    equ 3072            ; biggest stage file
SH_SIZE     equ 66              ; stage header
NPTRS       equ 13
GS_SIZE     equ 40

; ---- RAM layout
room        equ VARS            ; 84 bytes, current room tiles 12x7
ents        equ VARS+84         ; NENTS * ES bytes
                                ; +0 type +1 x +2 y +3 dir +4 timer
                                ; +5 hp +6 hurt +7 knock dir / dy
                                ; +8 state +9 aux
stg         equ VARS+184        ; stage header (pointers made absolute)
stg_num     equ stg+1
stg_w       equ stg+2
stg_h       equ stg+3
stg_n       equ stg+4
stg_sroom   equ stg+5
stg_sx      equ stg+6
stg_sy      equ stg+7
stg_broom   equ stg+8
stg_shut    equ stg+9
stg_pulse   equ stg+10
stg_bhp     equ stg+11
stg_bph2    equ stg+12
stg_bph3    equ stg+13
stg_bflags  equ stg+14
stg_bsum    equ stg+15
stg_bspd    equ stg+16
stg_mx      equ stg+17
stg_my      equ stg+18
stg_msx     equ stg+19
stg_msy     equ stg+20
stg_mbw     equ stg+21
stg_mbh     equ stg+22
stg_edef    equ stg+24
stg_rooms   equ stg+40
stg_ents    equ stg+42
stg_tgfx    equ stg+44
stg_tflags  equ stg+46
stg_egfx    equ stg+48
stg_bgfx    equ stg+50
stg_scr     equ stg+52          ; 3 boss scripts, one per phase
stg_tname   equ stg+58
stg_tintro  equ stg+60
stg_tboss   equ stg+62
stg_tclear  equ stg+64

gs          equ VARS+250        ; saved game state, GS_SIZE bytes
gs_valid    equ gs+0
gs_stage    equ gs+1            ; 1..9, 10 = all done
gs_bells    equ gs+2
gs_maxhp    equ gs+3
gs_gems     equ gs+4            ; 2 bytes
gs_swlv     equ gs+6
gs_shlv     equ gs+7
gs_ms       equ gs+8            ; next gem milestone
gs_cproom   equ gs+9            ; checkpoint ($FF = start of stage)
gs_cpx      equ gs+10
gs_cpy      equ gs+11
gs_keys     equ gs+12
gs_boss     equ gs+13
gs_switch   equ gs+14
gs_keybits  equ gs+15           ; 4 bytes each: one bit per room
gs_doorbits equ gs+19
gs_vesbits  equ gs+23
gs_litbits  equ gs+27
gs_visbits  equ gs+31
gs_rvalid   equ gs+35           ; 1: continue where Jenkin was on quitting
gs_rroom    equ gs+36
gs_rx       equ gs+37
gs_ry       equ gs+38
gs_rhp      equ gs+39
GS_STAGE    equ gs+9
GS_STAGE_N  equ 26

rt          equ VARS+290
px          equ rt+0
py          equ rt+1
pdir        equ rt+2
php         equ rt+3
pinv        equ rt+4
patk        equ rt+5
pknock      equ rt+6
pkdir       equ rt+7
pwalk       equ rt+8
roomx       equ rt+9
roomy       equ rt+10
roomidx     equ rt+11
keys        equ rt+12
keysprev    equ rt+13
newkeys     equ rt+14
keys2       equ rt+15           ; bit 0 GRAPH (map), bit 1 ENTER (pause)
keys2prev   equ rt+16
newkeys2    equ rt+17
frame       equ rt+18
rng         equ rt+19           ; 2
f_seal      equ rt+21
f_shut      equ rt+22
boxa        equ rt+23           ; x,y,w,h
boxb        equ rt+27
ps_ptr      equ rt+31           ; 2
ps_rows     equ rt+33
ps_nr       equ rt+34
ps_shift    equ rt+35
savesp      equ rt+36           ; 2
ds_x0       equ rt+38
bf_tab      equ rt+39           ; 2
bf_base     equ rt+41           ; 2 (y, x)
hit_dir     equ rt+43
on_shrine   equ rt+44
dummytile   equ rt+45
tmp1        equ rt+46
tmp2        equ rt+47
in_game     equ rt+48
mp_x        equ rt+49
mp_y        equ rt+50
mp_i        equ rt+51
sbase       equ rt+52           ; 2: stage data (in ONITMP)
savep       equ rt+54           ; 2: ONISAVE data
smask       equ rt+56           ; which tile flags block the mover
entry_x     equ rt+57
entry_y     equ rt+58
rprops      equ rt+59
pslide      equ rt+60           ; ice: 0, or dir+1
sw_cool     equ rt+61
hitdmg      equ rt+62
pulse_st    equ rt+63
b_ip        equ rt+64           ; boss script position
b_pat       equ rt+65
b_cnt       equ rt+66
b_tim       equ rt+67
b_stun      equ rt+68
b_hide      equ rt+69
b_phase     equ rt+70
b_sub       equ rt+71
dark        equ rt+72
fl_page     equ rt+73
fl_save     equ rt+74
cur_beh     equ rt+75
cur_spd     equ rt+76
cur_flg     equ rt+77
remap       equ rt+78           ; 16: tile drawing remap
scratch     equ rt+94           ; 16
dk_c0       equ rt+110
dk_c1       equ rt+111
dk_r0       equ rt+112
dk_r1       equ rt+113
tmpw        equ rt+114          ; 2
osmsg       equ rt+116          ; 2: message to leave on the home screen
