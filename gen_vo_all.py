import asyncio
import edge_tts

async def gen(text, path):
    comm = edge_tts.Communicate(text.strip(), voice='en-US-AndrewNeural', rate='+4%', pitch='-1Hz')
    await comm.save(path)
    print(f'Done: {path}')

vo1 = """What if we landed on Europa - Jupiter's most mysterious moon?
Beneath the ice lies the largest ocean in the solar system.
Our lander punches through 100 kilometers of frozen crust.
Warning. Radiation at lethal levels. Jupiter's magnetic field is relentless.
But below - in the dark, pressurized deep - hydrothermal vents.
Warm water. Chemical energy. The ingredients of life.
Europa might not be alone. And neither might we."""

vo2 = """An X-class solar flare just fired directly at the International Space Station.
In eighteen minutes, two billion tons of magnetized plasma will hit.
Inside the ISS, power grids collapse. Radiation spikes to lethal levels.
The crew has seconds to react. Emergency EVA. The station is breaking apart.
Sparks. Silence. Then - a signal.
Against all odds, every crew member makes it out alive.
The ISS survived the worst solar storm in a century."""

vo3 = """You are stranded on an alien world. Your ship is gone. You have ninety-four hours of oxygen.
The first thirty-six hours: find the supply drop. Salvage what you can. Build shelter.
Hour sixty: an alien storm. One-hundred-eighty kilometer winds. You hold on.
Hour eighty-nine: your beacon fires. A rescue ship locks your signal.
Hour ninety-four: the ship arrives.
You survived. Alone. On a world no human has ever seen.
The human will to survive - is infinite."""

async def main():
    await asyncio.gather(
        gen(vo1, r'c:\Users\c-deepak.sharma\Desktop\content\openfilm_europa\vo.mp3'),
        gen(vo2, r'c:\Users\c-deepak.sharma\Desktop\content\openfilm_iss_storm\vo.mp3'),
        gen(vo3, r'c:\Users\c-deepak.sharma\Desktop\content\openfilm_astronaut_survival\vo.mp3'),
    )

asyncio.run(main())
