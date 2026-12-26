import re

# ===========================================================================
# 68K ASSEMBLY-KOD FÖR SONICS MOVESET (DOTFF GENESIS REMAKE)
# Innehåller: Super Peel-Out, Homing Attack, Wall Jump & Boost
# ===========================================================================
SONIC_MOVES_ASM = """
; ===========================================================================
; SONIC MOVESET - THE DEATH OF THE FREEDOM FIGHTERS
; ===========================================================================

Boost_Energy        = $FFFFFE60
Boost_Active        = $FFFFFE61
PeelOut_Flag        = $FFFFFE62
PeelOut_Timer       = $FFFFFE63
Homing_Used         = $FFFFFE64

Sonic_CustomMoves_Update:
        bsr.w   Sonic_CheckBoost
        tst.b   (Boost_Active).w
        bne.s   .skipGroundMoves

        btst    #1,status(a0)
        bne.s   .inAir

        clr.b   (Homing_Used).w
        bsr.w   Sonic_CheckPeelOut
        rts

.inAir:
        bsr.w   Sonic_CheckWallJump
        bsr.w   Sonic_CheckHomingAttack

.skipGroundMoves:
        rts

; --- 1. SUPER PEEL-OUT (Upp + A/C stillastående) ---
Sonic_CheckPeelOut:
        tst.b   (PeelOut_Flag).w
        bne.s   .charging

        tst.w   inertia(a0)
        bne.s   .done
        move.b  (Ctrl_1_Held_Logical).w,d0
        andi.b  #button_up_mask,d0
        beq.s   .done
        move.b  (Ctrl_1_Press_Logical).w,d0
        andi.b  #button_A_mask|button_C_mask,d0
        beq.s   .done

        move.b  #1,(PeelOut_Flag).w
        clr.b   (PeelOut_Timer).w
        move.b  #1,anim(a0)
        move.w  #SndID_SpindashCharge,d0
        jsr     (PlaySound).l
        rts

.charging:
        move.b  (Ctrl_1_Held_Logical).w,d0
        andi.b  #button_up_mask,d0
        beq.s   .release

        cmpi.b  #30,(PeelOut_Timer).w
        bhs.s   .maxed
        addq.b  #1,(PeelOut_Timer).w
.maxed:
        rts

.release:
        clr.b   (PeelOut_Flag).w
        cmpi.b  #20,(PeelOut_Timer).w
        blo.s   .done

        move.w  #$C00,d0
        btst    #0,status(a0)
        beq.s   .setSpeed
        neg.w   d0
.setSpeed:
        move.w  d0,inertia(a0)
        move.w  d0,x_vel(a0)
        move.w  #SndID_SpindashRelease,d0
        jsr     (PlaySound).l
.done:
        rts

; --- 2. HOMING ATTACK (A/C igen i luften) ---
Sonic_CheckHomingAttack:
        tst.b   (Homing_Used).w
        bne.s   .done
        btst    #2,status(a0)
        beq.s   .done

        move.b  (Ctrl_1_Press_Logical).w,d0
        andi.b  #button_A_mask|button_C_mask,d0
        beq.s   .done

        move.b  #1,(Homing_Used).w
        move.w  #SndID_Jump,d0
        jsr     (PlaySound).l

        lea     (Object_RAM+$800).w,a1
        moveq   #$5F,d6
        move.w  #$7FFF,d5
        movea.w #0,a2

.searchLoop:
        tst.b   id(a1)
        beq.s   .nextObj
        tst.b   collision_flags(a1)
        beq.s   .nextObj
        tst.b   render_flags(a1)
        bpl.s   .nextObj

        move.w  x_pos(a1),d0
        sub.w   x_pos(a0),d0
        bpl.s   .absX
        neg.w   d0
.absX:
        move.w  y_pos(a1),d1
        sub.w   y_pos(a0),d1
        bpl.s   .absY
        neg.w   d1
.absY:
        add.w   d1,d0
        cmp.w   d5,d0
        bhs.s   .nextObj
        move.w  d0,d5
        movea.l a1,a2

.nextObj:
        lea     object_size(a1),a1
        dbf     d6,.searchLoop

        cmpa.w  #0,a2
        beq.s   .airDash
        cmpi.w  #160,d5
        bhi.s   .airDash

        move.w  x_pos(a2),d0
        sub.w   x_pos(a0),d0
        asl.w   #3,d0
        move.w  d0,x_vel(a0)

        move.w  y_pos(a2),d1
        sub.w   y_pos(a0),d1
        asl.w   #3,d1
        move.w  d1,y_vel(a0)
        rts

.airDash:
        move.w  #$800,d0
        btst    #0,status(a0)
        beq.s   .setDash
        neg.w   d0
.setDash:
        move.w  d0,x_vel(a0)
        clr.w   y_vel(a0)
.done:
        rts

; --- 3. WALL JUMP (A/C vid vägg i luften) ---
Sonic_CheckWallJump:
        move.b  (Ctrl_1_Press_Logical).w,d0
        andi.b  #button_A_mask|button_C_mask,d0
        beq.s   .done

        move.w  x_pos(a0),d3
        addi.w  #10,d3
        jsr     (CheckRightWallDist).l
        tst.w   d1
        bpl.s   .checkLeft

        move.w  #-$400,x_vel(a0)
        move.w  #-$600,y_vel(a0)
        bset    #0,status(a0)
        bset    #2,status(a0)
        move.b  #2,anim(a0)
        clr.b   (Homing_Used).w
        move.w  #SndID_Jump,d0
        jsr     (PlaySound).l
        rts

.checkLeft:
        move.w  x_pos(a0),d3
        subi.w  #10,d3
        jsr     (CheckLeftWallDist).l
        tst.w   d1
        bpl.s   .done

        move.w  #$400,x_vel(a0)
        move.w  #-$600,y_vel(a0)
        bclr    #0,status(a0)
        bset    #2,status(a0)
        move.b  #2,anim(a0)
        clr.b   (Homing_Used).w
        move.w  #SndID_Jump,d0
        jsr     (PlaySound).l
.done:
        rts

; --- 4. BOOST (Håll inne B-knappen) ---
Sonic_CheckBoost:
        move.b  (Ctrl_1_Held_Logical).w,d0
        andi.b  #button_B_mask,d0
        beq.s   .stopBoost

        tst.b   (Boost_Energy).w
        beq.s   .stopBoost

        move.b  #1,(Boost_Active).w
        subq.b  #1,(Boost_Energy).w

        move.w  #$1000,d0
        btst    #0,status(a0)
        beq.s   .applyBoost
        neg.w   d0
.applyBoost:
        move.w  d0,inertia(a0)
        move.w  d0,x_vel(a0)
        bset    #2,status(a0)
        move.b  #2,anim(a0)
        rts

.stopBoost:
        clr.b   (Boost_Active).w
        cmpi.b  #100,(Boost_Energy).w
        bhs.s   .done
        addq.b  #1,(Boost_Energy).w
.done:
        rts
"""

# ===========================================================================
# INJICERA KODEN I S2.ASM
# ===========================================================================
with open("s2.asm", "r", encoding="utf-8", errors="ignore") as f:
    code = f.read()

# 1. Lägg in anropet under Obj01_Main
if "Obj01_Main:" in code:
    code = code.replace(
        "Obj01_Main:",
        "Obj01_Main:\n\tbsr.w\tSonic_CustomMoves_Update",
        1
    )
    print("OK: Injicerade Sonic_CustomMoves_Update i Obj01_Main!")
else:
    print("VARNING: Hittade inte Obj01_Main i s2.asm")

# 2. Klistra in hela moveset-koden längst ner precis före 'end'
code = re.sub(
    r'(\n\s*end\s*)$',
    r'\n' + SONIC_MOVES_ASM + r'\1',
    code
)
print("OK: Injicerade alla 4 moves före end i s2.asm!")

with open("s2.asm", "w", encoding="utf-8") as f:
    f.write(code)
