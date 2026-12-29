"""Generate short, identical listening samples for all six voices."""
from narrator import Speaker, VOICES,save,ROOT
def generate():
    missing=[key for key in VOICES if not (ROOT/'static'/(key+'.wav')).is_file()]
    if not missing:return
    model=Speaker()
    for voice in missing:
        x=model.render("Four men planned the escape from Alcatraz. Only three of them made it out.",voice)
        save(ROOT/'static'/(voice+'.wav'),x*min(.90/abs(x).max(),1.42))
        print(voice,flush=True)
if __name__=='__main__':generate()
