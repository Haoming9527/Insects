"""Add detailed subjects and cinematography to the population/landscape checkpoint."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from project import *
from cinematography import track
from animals import refuge,flight,companions
from world import close,geology,submerged,weather
s=bpy.context.scene
assert 'Ochre' in s.objects
close.fern()
close.browse()
close.hide()
table=geology.sediment()
table.update(submerged.build())
table.update(refuge.build())
table.update(weather.build())
table.update(flight.build())
table.update(companions.build())
track.direct(s,table)
checkpoint('checkpoints/06_Photography.blend')
if '--master' in sys.argv:
    import master
    master.finalize(s)
