#include "z80.h"

// Arduino turns jump tables off for the whole program; one() is a big switch,
// and as a chain of comparisons it takes about twice as long.
#ifdef ESP_PLATFORM
#pragma GCC optimize("jump-tables")
#endif

#ifdef ESP_PLATFORM
#include <esp_attr.h>
#define FAST IRAM_ATTR        // run from RAM: no waiting for the Flash chip
#define FASTDATA DRAM_ATTR
#else
#define FAST
#define FASTDATA
#endif

#define likely(x) __builtin_expect(!!(x), 1)
#define INL static inline __attribute__((always_inline))
typedef uint8_t u8;
typedef uint16_t u16;
typedef int8_t s8;

enum { CF = 1, NF = 2, PF = 4, HF = 16, ZF = 64, SF = 128 };
static u8 FASTDATA szp[256];  // sign, zero and parity of each value
static u8 FASTDATA sz[256];   // sign and zero

void z80_init() {
  for (int i = 0; i < 256; i++) {
    sz[i] = (i & SF) | (i ? 0 : ZF);
    szp[i] = sz[i] | (__builtin_parity(i) ? 0 : PF);
  }
}

// ---- memory: RAM above $8000, a Flash page below it, nothing under $4000
INL u8 rd(Z80 &z, u16 a) {
  if (likely(a & 0x8000)) return z.ram[a & 0x7FFF];
  return a & 0x4000 ? z.bank[a & 0x3FFF] : 0;
}
INL void wr(Z80 &z, u16 a, u8 v) {
  if (likely(a & 0x8000)) z.ram[a & 0x7FFF] = v;
}
INL u16 rd16(Z80 &z, u16 a) { return rd(z, a) | rd(z, a + 1) << 8; }
INL void wr16(Z80 &z, u16 a, u16 v) { wr(z, a, v); wr(z, a + 1, v >> 8); }
INL void push(Z80 &z, u16 v) { z.sp -= 2; wr16(z, z.sp, v); }
INL u16 pop(Z80 &z) { u16 v = rd16(z, z.sp); z.sp += 2; return v; }

#define A z.af.b.h
#define F z.af.b.l
#define B z.bc.b.h
#define C z.bc.b.l
#define D z.de.b.h
#define E z.de.b.l
#define H z.hl.b.h
#define L z.hl.b.l
#define BC z.bc.w
#define DE z.de.w
#define HL z.hl.w

// ---- arithmetic
INL void add8(Z80 &z, unsigned v, unsigned c) {
  unsigned a = A, r = a + v + c;
  F = sz[r & 255] | (r >> 8) | ((a ^ v ^ r) & HF) | (((a ^ r) & (v ^ r) & 0x80) >> 5);
  A = r;
}
INL unsigned sub8(Z80 &z, unsigned v, unsigned c) {
  unsigned a = A, r = a - v - c;
  F = sz[r & 255] | ((r >> 8) & CF) | NF | ((a ^ v ^ r) & HF) | (((a ^ v) & (a ^ r) & 0x80) >> 5);
  return r & 255;
}
INL void alu(Z80 &z, unsigned op, u8 v) {
  switch (op & 7) {
    case 0: add8(z, v, 0); break;
    case 1: add8(z, v, F & CF); break;
    case 2: A = sub8(z, v, 0); break;
    case 3: A = sub8(z, v, F & CF); break;
    case 4: A &= v; F = szp[A] | HF; break;
    case 5: A ^= v; F = szp[A]; break;
    case 6: A |= v; F = szp[A]; break;
    case 7: sub8(z, v, 0); break;
  }
}
INL u8 inc8(Z80 &z, u8 v) {
  v++;
  F = (F & CF) | sz[v] | ((v & 15) ? 0 : HF) | (v == 0x80 ? PF : 0);
  return v;
}
INL u8 dec8(Z80 &z, u8 v) {
  v--;
  F = (F & CF) | NF | sz[v] | ((v & 15) == 15 ? HF : 0) | (v == 0x7F ? PF : 0);
  return v;
}
INL u16 add16(Z80 &z, unsigned a, unsigned v) {
  unsigned r = a + v;
  F = (F & (SF | ZF | PF)) | (r >> 16) | (((a ^ v ^ r) >> 8) & HF);
  return r;
}
INL void adc16(Z80 &z, unsigned v) {
  unsigned a = HL, r = a + v + (F & CF);
  F = ((r >> 8) & SF) | ((r & 0xFFFF) ? 0 : ZF) | ((r >> 16) & CF) | (((a ^ v ^ r) >> 8) & HF) |
      (((a ^ r) & (v ^ r) & 0x8000) >> 13);
  HL = r;
}
INL void sbc16(Z80 &z, unsigned v) {
  unsigned a = HL, r = a - v - (F & CF);
  F = ((r >> 8) & SF) | ((r & 0xFFFF) ? 0 : ZF) | ((r >> 16) & CF) | NF | (((a ^ v ^ r) >> 8) & HF) |
      (((a ^ v) & (a ^ r) & 0x8000) >> 13);
  HL = r;
}
INL void daa(Z80 &z) {
  u8 a = A, fix = 0, c = F & CF;
  if ((F & HF) || (a & 15) > 9) fix = 6;
  if (c || a > 0x99) { fix |= 0x60; c = CF; }
  u8 r = F & NF ? a - fix : a + fix;
  F = szp[r] | (F & NF) | c | ((a ^ r) & HF);
  A = r;
}
INL bool cond(Z80 &z, unsigned c) {
  static const u8 FASTDATA bit[4] = {ZF, CF, PF, SF};
  return !(F & bit[c >> 1]) == !(c & 1);
}

// ---- CB: shifts and bits, on any value. BIT gives false (nothing to store)
INL bool cb_op(Z80 &z, u8 op, u8 &v) {
  unsigned n = 1u << ((op >> 3) & 7), c = 0, r = v;
  switch (op >> 6) {
    case 1: F = (F & CF) | HF | (r & n ? 0 : ZF | PF) | (r & n & SF); return false;
    case 2: v = r & ~n; return true;
    case 3: v = r | n; return true;
  }
  switch ((op >> 3) & 7) {
    case 0: c = r >> 7; r = r << 1 | c; break;
    case 1: c = r & 1; r = r >> 1 | c << 7; break;
    case 2: c = r >> 7; r = r << 1 | (F & CF); break;
    case 3: c = r & 1; r = r >> 1 | (F & CF) << 7; break;
    case 4: c = r >> 7; r = r << 1; break;
    case 5: c = r & 1; r = r >> 1 | (r & 0x80); break;
    case 6: c = r >> 7; r = r << 1 | 1; break;
    case 7: c = r & 1; r = r >> 1; break;
  }
  v = r;
  F = szp[v] | c;
  return true;
}

// the register numbered 0-7 in an instruction (6 is (HL), done apart)
#define REG8(n) (*reg8(z, n))
INL u8 *reg8(Z80 &z, unsigned n) {
  switch (n & 7) {
    case 0: return &B;
    case 1: return &C;
    case 2: return &D;
    case 3: return &E;
    case 4: return &H;
    case 5: return &L;
    default: return &A;
  }
}

static void unknown(Z80 &z, uint32_t op) {
  z.bad = op;
  z.stop = true;
}

static void FAST op_cb(Z80 &z) {
  u8 op = rd(z, z.pc++);
  if ((op & 7) == 6) {
    u8 v = rd(z, HL);
    if (cb_op(z, op, v)) wr(z, HL, v);
  } else {
    cb_op(z, op, REG8(op));
  }
}

static void FAST op_ed(Z80 &z) {
  u8 op = rd(z, z.pc++);
  if ((op & 0xC7) == 0x41 && op != 0x71 && C == 0x11) {   // OUT (C),r to the LCD
    for (;;) {                                 // they come in rows: stay here
      lcd_data(z, REG8(op >> 3));
      if (rd(z, z.pc) != 0xED) return;
      op = rd(z, z.pc + 1);
      if ((op & 0xC7) != 0x41 || op == 0x71) return;
      z.pc += 2;
    }
  }
  u16 a;
  switch (op) {
    case 0x42: sbc16(z, BC); return;
    case 0x52: sbc16(z, DE); return;
    case 0x62: sbc16(z, HL); return;
    case 0x72: sbc16(z, z.sp); return;
    case 0x4A: adc16(z, BC); return;
    case 0x5A: adc16(z, DE); return;
    case 0x6A: adc16(z, HL); return;
    case 0x7A: adc16(z, z.sp); return;
#define LD_NN(code, val) case code: a = rd16(z, z.pc); z.pc += 2; wr16(z, a, val); return;
#define LD_RR(code, reg) case code: a = rd16(z, z.pc); z.pc += 2; reg = rd16(z, a); return;
    LD_NN(0x43, BC) LD_NN(0x53, DE) LD_NN(0x63, HL) LD_NN(0x73, z.sp)
    LD_RR(0x4B, BC) LD_RR(0x5B, DE) LD_RR(0x6B, HL) LD_RR(0x7B, z.sp)
    case 0x44: { u8 v = A; A = 0; A = sub8(z, v, 0); return; }
    case 0x46: case 0x56: case 0x5E: return;     // interrupt modes: there are none
    case 0x5F: A = z.r; F = (F & CF) | sz[A]; return;
    case 0xA0: case 0xA8: case 0xB0: case 0xB8: {  // LDI, LDD, LDIR, LDDR
      int step = op & 8 ? -1 : 1;
      do {
        wr(z, DE, rd(z, HL));
        HL += step; DE += step; BC--;
      } while ((op & 0x10) && BC);
      F = (F & (SF | ZF | CF)) | (BC ? PF : 0);
      return;
    }
    case 0xA1: case 0xA9: case 0xB1: case 0xB9: {  // CPI, CPD, CPIR, CPDR
      int step = op & 8 ? -1 : 1;
      u8 c = F & CF;                             // compares, but keeps the carry
      do {
        sub8(z, rd(z, HL), 0);
        HL += step; BC--;
      } while ((op & 0x10) && BC && !(F & ZF));
      F = (F & ~(CF | PF)) | c | (BC ? PF : 0);
      return;
    }
  }
  if ((op & 0xC7) == 0x41 && op != 0x71) {       // OUT (C),r
    port_out(z, C, REG8(op >> 3));
    return;
  }
  if ((op & 0xC7) == 0x40 && op != 0x70) {       // IN r,(C)
    u8 v = port_in(z, C);
    REG8(op >> 3) = v;
    F = (F & CF) | szp[v];
    return;
  }
  unknown(z, 0xED00 | op);
}

// DD and FD: the same with IX or IY in place of HL
static void FAST op_index(Z80 &z, Z80Pair &x, unsigned prefix) {
  u8 op = rd(z, z.pc++);
  u16 a;
  switch (op) {
    case 0x09: x.w = add16(z, x.w, BC); return;
    case 0x19: x.w = add16(z, x.w, DE); return;
    case 0x29: x.w = add16(z, x.w, x.w); return;
    case 0x39: x.w = add16(z, x.w, z.sp); return;
    case 0x21: x.w = rd16(z, z.pc); z.pc += 2; return;
    case 0x22: a = rd16(z, z.pc); z.pc += 2; wr16(z, a, x.w); return;
    case 0x2A: a = rd16(z, z.pc); z.pc += 2; x.w = rd16(z, a); return;
    case 0x23: x.w++; return;
    case 0x2B: x.w--; return;
    case 0xE1: x.w = pop(z); return;
    case 0xE5: push(z, x.w); return;
    case 0xE3: a = rd16(z, z.sp); wr16(z, z.sp, x.w); x.w = a; return;
    case 0xE9: z.pc = x.w; return;
    case 0xF9: z.sp = x.w; return;
  }
  if (op == 0x76 || !(op == 0x34 || op == 0x35 || op == 0x36 || op == 0xCB || (op & 0xC7) == 0x46 ||
                      (op & 0xF8) == 0x70 || (op & 0xC7) == 0x86)) {
    unknown(z, prefix << 8 | op);
    return;
  }
  a = x.w + (s8)rd(z, z.pc++);
  if (op == 0x34) wr(z, a, inc8(z, rd(z, a)));
  else if (op == 0x35) wr(z, a, dec8(z, rd(z, a)));
  else if (op == 0x36) wr(z, a, rd(z, z.pc++));
  else if (op == 0xCB) {
    u8 cb = rd(z, z.pc++), v = rd(z, a);
    if ((cb & 7) != 6) { unknown(z, prefix << 16 | 0xCB00 | cb); return; }
    if (cb_op(z, cb, v)) wr(z, a, v);
  } else if ((op & 0xC0) == 0x40) {
    if ((op & 0xF8) == 0x70) wr(z, a, REG8(op));
    else REG8(op >> 3) = rd(z, a);
  } else alu(z, op >> 3, rd(z, a));
}

INL void ret(Z80 &z) {
  z.pc = pop(z);
  if (__builtin_expect(z.pc == Z80_EXIT, 0)) z.exited = z.stop = true;
}

INL void one(Z80 &z) {
  u8 op = z.ram[z.pc++ & 0x7FFF];   // code only ever runs in RAM
  u16 a;
  u8 v;
#define IMM8 z.ram[z.pc++ & 0x7FFF]
#define IMM16 (z.pc += 2, (u16)(z.ram[(z.pc - 2) & 0x7FFF] | z.ram[(z.pc - 1) & 0x7FFF] << 8))
#define ROW8(M, base, x) M(base, B, x) M(base + 1, C, x) M(base + 2, D, x) M(base + 3, E, x) \
                         M(base + 4, H, x) M(base + 5, L, x) M(base + 7, A, x)
#define LDRR(code, src, dst) case code: dst = src; break;
#define ALUR(code, src, op_) case code: alu(z, op_, src); break;
#define EIGHT(M) M(0) M(1) M(2) M(3) M(4) M(5) M(6) M(7)
  switch (op) {
    ROW8(LDRR, 0x40, B) ROW8(LDRR, 0x48, C) ROW8(LDRR, 0x50, D) ROW8(LDRR, 0x58, E)
    ROW8(LDRR, 0x60, H) ROW8(LDRR, 0x68, L) ROW8(LDRR, 0x78, A)
    ROW8(ALUR, 0x80, 0) ROW8(ALUR, 0x88, 1) ROW8(ALUR, 0x90, 2) ROW8(ALUR, 0x98, 3)
    ROW8(ALUR, 0xA0, 4) ROW8(ALUR, 0xA8, 5) ROW8(ALUR, 0xB0, 6) ROW8(ALUR, 0xB8, 7)
    case 0x46: B = rd(z, HL); break;
    case 0x4E: C = rd(z, HL); break;
    case 0x56: D = rd(z, HL); break;
    case 0x5E: E = rd(z, HL); break;
    case 0x66: H = rd(z, HL); break;
    case 0x6E: L = rd(z, HL); break;
    case 0x7E: A = rd(z, HL); break;
    case 0x70: wr(z, HL, B); break;
    case 0x71: wr(z, HL, C); break;
    case 0x72: wr(z, HL, D); break;
    case 0x73: wr(z, HL, E); break;
    case 0x74: wr(z, HL, H); break;
    case 0x75: wr(z, HL, L); break;
    case 0x77: wr(z, HL, A); break;
#define ALUM(n) case 0x86 + 8 * n: alu(z, n, rd(z, HL)); break; \
                case 0xC6 + 8 * n: v = IMM8; alu(z, n, v); break;
    EIGHT(ALUM)
#define INCDEC(code, reg) case code: reg = inc8(z, reg); break; case code + 1: reg = dec8(z, reg); break; \
                          case code + 2: reg = IMM8; break;
    INCDEC(0x04, B) INCDEC(0x0C, C) INCDEC(0x14, D) INCDEC(0x1C, E)
    INCDEC(0x24, H) INCDEC(0x2C, L) INCDEC(0x3C, A)
    case 0x34: wr(z, HL, inc8(z, rd(z, HL))); break;
    case 0x35: wr(z, HL, dec8(z, rd(z, HL))); break;
    case 0x36: v = IMM8; wr(z, HL, v); break;
#define PAIR(code, reg) case code: reg = IMM16; break; \
                        case code + 2: reg++; break; case code + 10: reg--; break; \
                        case code + 8: HL = add16(z, HL, reg); break;
    PAIR(0x01, BC) PAIR(0x11, DE)
    case 0x21: HL = IMM16; break;
    case 0x23: HL++; break;
    case 0x2B: HL--; break;
    case 0x29: HL = add16(z, HL, HL); break;
    case 0x31: z.sp = IMM16; break;
    case 0x33: z.sp++; break;
    case 0x3B: z.sp--; break;
    case 0x39: HL = add16(z, HL, z.sp); break;
    case 0x00: break;
    case 0x02: wr(z, BC, A); break;
    case 0x12: wr(z, DE, A); break;
    case 0x0A: A = rd(z, BC); break;
    case 0x1A: A = rd(z, DE); break;
    case 0x22: a = IMM16; wr16(z, a, HL); break;
    case 0x2A: a = IMM16; HL = rd16(z, a); break;
    case 0x32: a = IMM16; wr(z, a, A); break;
    case 0x3A: a = IMM16; A = rd(z, a); break;
    case 0x07: v = A >> 7; A = A << 1 | v; F = (F & (SF | ZF | PF)) | v; break;
    case 0x0F: v = A & 1; A = A >> 1 | v << 7; F = (F & (SF | ZF | PF)) | v; break;
    case 0x17: v = A >> 7; A = A << 1 | (F & CF); F = (F & (SF | ZF | PF)) | v; break;
    case 0x1F: v = A & 1; A = A >> 1 | (F & CF) << 7; F = (F & (SF | ZF | PF)) | v; break;
    case 0x27: daa(z); break;
    case 0x2F: A = ~A; F |= HF | NF; break;
    case 0x37: F = (F & (SF | ZF | PF)) | CF; break;
    case 0x3F: F = (F & (SF | ZF | PF)) | (F & CF ? HF : CF); break;
    case 0x08: a = z.af.w; z.af.w = z.af2.w; z.af2.w = a; break;
    case 0xD9:
      a = BC; BC = z.bc2.w; z.bc2.w = a;
      a = DE; DE = z.de2.w; z.de2.w = a;
      a = HL; HL = z.hl2.w; z.hl2.w = a;
      break;
    case 0xEB: a = DE; DE = HL; HL = a; break;
    case 0xE3: a = rd16(z, z.sp); wr16(z, z.sp, HL); HL = a; break;
    case 0xE9: z.pc = HL; break;
    case 0xF9: z.sp = HL; break;
    case 0x10: v = IMM8; if (--B) z.pc += (s8)v; break;
    case 0x18: v = IMM8; z.pc += (s8)v; break;
#define JR(c) case 0x20 + 8 * c: v = IMM8; if (cond(z, c)) z.pc += (s8)v; break;
    JR(0) JR(1) JR(2) JR(3)
#define JPCALL(c) case 0xC2 + 8 * c: a = IMM16; if (cond(z, c)) z.pc = a; break; \
                  case 0xC4 + 8 * c: a = IMM16; if (cond(z, c)) { push(z, z.pc); z.pc = a; } break; \
                  case 0xC0 + 8 * c: if (cond(z, c)) ret(z); break;
    EIGHT(JPCALL)
    case 0xC3: a = IMM16; z.pc = a; break;
    case 0xCD: a = IMM16; push(z, z.pc); z.pc = a; break;
    case 0xC9: ret(z); break;
    case 0xC5: push(z, BC); break;
    case 0xD5: push(z, DE); break;
    case 0xE5: push(z, HL); break;
    case 0xF5: push(z, z.af.w); break;
    case 0xC1: BC = pop(z); break;
    case 0xD1: DE = pop(z); break;
    case 0xE1: HL = pop(z); break;
    case 0xF1: z.af.w = pop(z); break;
    case 0xCB: op_cb(z); break;
    case 0xED: op_ed(z); break;
    case 0xDD: op_index(z, z.ix, 0xDD); break;
    case 0xFD: op_index(z, z.iy, 0xFD); break;
    case 0xD3: v = IMM8; port_out(z, v, A); break;
    case 0xDB: v = IMM8; A = port_in(z, v); break;
    case 0xEF: a = IMM16; os_call(z, a); break;     // RST 28h: a call into TI's OS
    case 0xF3: case 0xFB: break;                    // DI, EI: there are no interrupts
    default: unknown(z, op); break;
  }
}

void FAST z80_run(Z80 &z) {
  while (likely(!z.stop)) one(z);
}
void z80_step(Z80 &z) { one(z); }
