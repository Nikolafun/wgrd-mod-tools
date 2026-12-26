"""The mod's own effects. Run on the PC: python3 wrdkit.py effects"""
from fx import *
def shockwave():
    e=Effect('FX_ZZ_Shockwave'); e.sprite(FLASH,500,900,.18,(1.,.95,.85),2.,fade=1); e.sprite(RING,90,1000,.85,(1.,1.,1.),2.5,fade=1); e.sprite(RING_WIDE,60,1300,1.25,(.9,.95,1.),1.2,fade=2); return e
def wreckage():
    e=Effect('FX_ZZ_Wreckage',wait=6); up=e.two('Add',BANK+'MinusOneToOneRandomHemisphereSurface',(0.,0.,.4))
    e.bank('BANK_Rubble2','Wreck',BANK_lifetime=6,BANK_InitPosition='&object_9',BANK_rotation=e.two('Mul',BANK+'MinusOneToOneRandomSphereVolume',100),BANK_speed=e.two('Mul',e.two('Mul',up,9000),e.call(OP+'RandomRange',.4,1.3)),
        BANK_Count_Debrits=14,BANK_Count_Debrits_With_Smoke=12,BANK_Count_Debrits_With_Fire=8,BANK_Mesh_Distribution=e.call(BANK+'mesh_rubble_building',BANK+'RandomUnit'),BANK_Debrits_size_mul=e.call(OP+'RandomRange',4,10),
        BANK_SmokeRGBColor=(.2145,.165,.132),BANK_SmokeParticleStartSize=500,BANK_SmokeParticleEndSize=2600,BANK_FireParticleStartSize=200,BANK_FireParticleEndSize=1500,BANK_BounceParticleRGBColor=(.7,.45,.3),BANK_BounceParticleAlphaMul=.2); return e
# the explosion of a ship, exactly as the game has it. ship_blast.txt is not part of this repository, it belongs to the game: duplicate the effect
# FX_Destruction_Bateau in the toolkit (Effects) and save its @statement block from source/fx/_fx.card.wsd under that name.
def ship(): return Stock('ship_blast.txt','FX_ZZ_Shipblast',[('Disabled = $/VFX_Bank/LodPriority_2_ForDisabled\n','')]) # the wreckage at every graphics setting
def ship_small(): return Stock('ship_blast.txt','FX_ZZ_Shipblast_Small',[('Disabled = $/VFX_Bank/LodPriority_2_ForDisabled','Disabled = @object_900 TConstantBool (\n                                Value = True\n                            )')]) # without wreckage
DROP=('FX_ZZ_Destruction_Bateau','FX_ZZ_Shockwave','FX_ZZ_Wreckage')
ALL=[ship,ship_small]
