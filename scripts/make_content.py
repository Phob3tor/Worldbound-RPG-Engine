import json
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"content"
def save(name,v):(C/name).write_text(json.dumps(v,indent=2,ensure_ascii=False)+"\n")
attrs=["strength","vitality","agility","dexterity","intelligence","perception","charisma","endurance","willpower"]
classes=[
("Brawler","Close-range damage","strength vitality endurance","melee"),
("Enforcer","Offensive bruiser","strength endurance willpower","melee ballistic"),
("Bodyguard","Protective frontliner","vitality endurance willpower","guard"),
("Marksman","Precision damage","dexterity perception agility","ballistic focus"),
("Infiltrator","Fast single-target specialist","agility dexterity perception","melee precision"),
("Saboteur","Disruption specialist","intelligence dexterity agility","technology control"),
("Hacker","Technical debuffs","intelligence perception willpower","technology"),
("Technician","Team equipment support","intelligence dexterity endurance","guard technology"),
("Medic","Recovery and stability","intelligence willpower perception","heal"),
("Strategist","Team initiative and buffs","intelligence charisma perception","focus buff"),
("Negotiator","Morale and influence","charisma willpower perception","psychological buff"),
("Mastermind","Versatile commander","charisma intelligence willpower","psychological focus")]
save("classes.json",[{"id":n.lower(),"name":n,"description":d,"preferred":p.split(),"tags":t.split(),"icon":"target"} for n,d,p,t in classes])
save("rarity.json",[{"rank":i+1,"name":n,"weight":w,"max_level":m,"promotion_cost":c,"color":col} for i,(n,w,m,c,col) in enumerate(zip(["Common","Uncommon","Rare","Epic","Legendary","Mythic"],[45,28,15,8,3.5,.5],[20,35,50,75,100,150],[25,50,100,200,400,0],["#a5a8b0","#5fc68d","#59a8ec","#b17cec","#e8ba6e","#ec638c"]))])
lists={
"origin":["North Harbor","Old Market","East Heights","South Quays","West Borough","Garden Quarter","New Cross","Port Azure","River Ward","Iron Heights","Cedar Park","Marrow Bay","Kestrel City","Lakeside","Violet District","Maple Terrace"],
"body_build":["slender","lean athletic","muscular","broad-shouldered","stocky","soft rounded build","tall and wiry","average build"],
"skin":["very fair","pale olive","light golden","freckled fair","warm tan","medium brown","deep brown","dark ebony","cool brown","copper-toned"],
"face":["oval","round","angular","square","heart-shaped","diamond-shaped","long","broad cheekbones"],
"eye_shape":["almond","round","hooded","deep-set","upturned","downturned"],"eye_color":["brown","dark brown","hazel","green","blue","gray","amber"],
"hair_color":["black","dark brown","chestnut","auburn","copper red","blonde","platinum","silver","salt-and-pepper","dyed violet","dark blue"],
"hair_texture":["straight","wavy","curly","coily"],"hair_length":["shaved","very short","short","medium","shoulder-length","long"],
"hairstyle":["undercut","sidecut","buzz cut","pixie cut","bob","middle part","side part","locs","cornrows","loose curls","ponytail","bald","long straight hair","messy crop","slicked back","braided bun","crew cut","asymmetric bob","afro","top knot","layered waves"],
"eyebrows":["thick","fine","arched","straight","natural","shaved slit"],
"facial_hair":["clean shaven","light stubble","short beard","goatee","moustache","full beard"],
"freckles":["none","none","light freckles","pronounced freckles"],"scar":["none","none","none","small eyebrow scar","faint cheek scar","chin scar"],
"tattoo":["none","none","geometric neck tattoo","floral shoulder tattoo","abstract forearm tattoo","minimalist wrist tattoo"],
"piercing":["none","none","ear studs","nose ring","eyebrow piercing","septum piercing"],
"clothes":["leather jacket","denim jacket","dress shirt","tailored suit","hoodie","plain T-shirt","tank top","long coat","waistcoat","sportswear","urban streetwear","utility jacket","elegant evening outfit","bomber jacket","turtleneck","linen blazer","flannel shirt"],
"accessory":["none","wire-frame glasses","sunglasses","gold chain","silver necklace","earrings","leather gloves","beanie","fedora","scarf","wristwatch","cap"],
"personality":["analytical","reserved","loyal","idealistic","impulsive","methodical","humorous","stoic","protective","ambitious","empathetic","skeptical","patient","daring","pragmatic","observant"]}
save("appearance.json",{k:[{"value":v,"weight":1} for v in vs] for k,vs in lists.items()})
from make_names import data as curated_names
save("names.json",curated_names)
save("balancing.json",{"attribute_base":8,"rank_bonus":3,"growth_scale":0.30,"xp_base":50,"xp_per_level":12,"max_rounds":45,"training_cost":5,"max_training_per_attribute":25})
