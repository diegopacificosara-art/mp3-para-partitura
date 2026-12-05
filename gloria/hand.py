# Melodia transcrita à mão (altura ORIGINAL do áudio), a partir das tabelas de croma por colcheia (cells.py),
# do Basic Pitch/CREPE no stem vocal e dos tempos do Whisper. Formato: (papel, compasso, tempo, confiança, "P:dur:sílaba ...")
# sílaba terminada em '-' = hífen; '~' = melisma (ligadura de expressão); 'r' = pausa; 'x' antes da altura = cabeça em x (falado/sussurrado)
H=[
# Coral infantil suave (Sol maior no original)
('C',11,3,'media',"D4:1:U- G4:1:ma A4:0.5:luz B4:0.5:vai B4:1:bri- B4:3:lhar…"),
('C',13,2,'media',"B4:0.5:U- B4:0.5:ma A4:1:es- G4:0.5:pe- F#4:0.5:ran- A4:1:ça D4:1:vai D4:1:nas- D4:1:cer…"),
('C',15,1,'media',"E4:0.5:O E4:1:céu E4:0.5:vai F#4:0.5:a- G4:1:nun- E4:0.5:ci- D4:1.5:ar…"),
('C',16,2.5,'media',"F#4:0.5:Je- G4:1.5:sus B4:0.5:vei- C5:1:o A4:0.5:nos G4:0.5:~ E4:1.5:sal- F#4:0.5:var! G4:6:~"),
# Verso 1, solista (Sol maior)
('S',21,4.75,'media',"B3:0.25:Nu- B3:0.25:ma D4:0.25:pe- D4:0.5:que- D4:0.25:na D4:0.25:ci- D4:0.5:da- D4:0.75:de, C4:0.25:Deus B3:0.75:es- D4:0.25:co- D4:0.25:lheu E4:0.25:~ D4:0.25:~ D4:0.5:um C4:0.75:lu- D4:1:gar,"),
('S',23,4,'media',"D4:0.5:Pa- D4:0.5:ra‿o G4:0.5:Seu G4:0.25:Fi- G4:0.25:lho A4:0.25:a- B4:0.5:ma- F#4:0.75:do D4:0.25:En- D4:0.5:tre B3:0.5:nós"),
('S',25,1,'media',"B3:0.75:ha- A3:0.75:bi- B3:0.5:tar. A3:1:Não A3:0.5:ha- B3:0.25:vi- B3:0.25:a‿um D4:1:gran- D4:0.25:de D4:0.25:pa- D4:0.5:lá- D4:0.75:cio, C4:0.25:Nem B3:0.5:ri- D4:0.25:que- B3:0.25:~ E4:0.75:zas D4:0.25:ao F#4:0.5:re- E4:0.5:~ D4:0.75:dor,"),
('S',27,3.75,'media',"G4:0.25:Mas G4:0.5:na- A4:0.5:que- A4:0.25:la B4:0.75:~ A4:0.5:noi- B4:0.5:te G4:0.5:san- E4:1:ta, B4:0.5:Nas- A4:0.75:ceu‿o A4:0.25:Sal- F#4:0.5:va- G4:0.25:~ F#4:0.25:~ G4:1:dor!"),
# Coral resposta (Sol maior)
('C',29,4,'alta',"D4:1:Nas- G4:1:ceu! B4:1:Nas- A4:1:ceu! A4:0.5:O B4:0.5:Rei C5:0.5:que B4:0.5:vei- A4:0.5:o G4:0.5:nos A4:0.5:sal- B4:0.5:var!"),
('C',31,4,'alta',"D4:1:Nas- G4:1:ceu! B4:1:Nas- A4:1.5:ceu! B4:0.5:Je- B4:0.5:sus C5:0.5:vei- B4:1:o G4:1:nos E4:1:a- G4:8:mar!"),
# Coral sussurrado e crescendo (Mi maior a partir daqui)
('C',43,2.5,'baixa',"xG#4:0.5:Gló- xE4:1:ria…"),
('C',44,1,'media',"G#4:0.5:Gló- E4:0.5:ria‿a F#4:0.5:Deus G#4:0.5:nas A4:1:al- G#4:1:tu- B4:2:ras!"),
# Refrão 1 (todos)
('T',46,1,'alta',"G#4:1:Gló- E4:1:ria! B4:1:Gló- G#4:1.5:ria! C#5:0.5:Je- B4:0.5:sus A4:0.5:nas- F#4:2:ceu!"),
('T',48,1,'alta',"G#4:1:Gló- E4:1:ria! B4:1:Gló- G#4:0.5:ria! B4:0.5:O A4:0.5:céu G#4:0.5:a- F#4:0.5:nun- E4:0.5:ci- F#4:2:ou!"),
('T',50,1,'alta',"G#4:1:Paz B4:1:na B4:0.5:Ter- F#4:0.5:ra! F#4:1:Es- B#4:1:pe- B4:0.5:ran- A4:0.5:ça‿e‿a- G#4:2:mor!"),
('T',52,1,'media',"C#5:0.5:Va- C#5:0.5:mos A4:0.5:ce- B4:0.5:le- G#4:1:brar! G#4:0.5:Nas- G#4:0.5:ceu‿o A4:1:Sal- F#4:0.5:va- E4:0.5:dor!"),
# Pergunta e resposta
('S',53,3,'baixa',"E4:1:Quem D4:0.5:nas- C#4:1:ceu?"),
('C',54,1.5,'media',"B4:0.5:Je- B4:1.5:sus!"),
('S',54,4,'media',"A4:0.5:Quem G#4:0.5:che- A4:1:gou?"),
('C',55,2,'media',"B4:0.5:Je- C#5:1:sus!"),
('S',55,3.5,'baixa',"A4:0.5:Quem E4:0.5:é‿a C#4:0.5:nos- B3:0.5:sa B3:0.5:luz?"),
('C',56,2,'media',"A4:0.5:Je- C#5:0.5:sus! B4:1:~"),
('S',56,4,'media',"A4:0.5:Quem A4:0.5:nos G#4:0.5:trou- G#4:0.5:xe B4:1:sal- G#4:0.5:va- E4:0.5:ção?"),
('C',57,4,'alta',"B4:1:Je- B4:6:sus!"),
# Verso 2, solista (Mi maior)
('S',59,4,'media',"B3:0.5:U- D#4:0.5:ma E4:0.5:es- E4:0.5:tre- E4:0.5:la E4:0.5:lá E4:0.5:no E4:0.5:céu D#4:0.5:Co- E4:0.5:me- F#4:1:çou‿a‿i- F#4:0.5:lu- F#4:0.5:mi- F#4:0.5:nar,"),
('S',61,3.5,'media',"F#4:0.5:E F#4:0.5:pes- F#4:0.5:so- G#4:0.5:as G#4:0.5:de G#4:0.5:tão A4:0.5:lon- G#4:0.5:ge F#4:0.5:Vi- E4:0.5:e- D#4:0.5:ram A4:0.5:pa- G#4:0.5:ra‿a- F#4:0.5:do- E4:0.5:rar."),
('S',63,3,'media',"E4:0.5:Os E4:0.5:pas- E4:0.5:to- E4:0.5:res G#4:0.5:ou- F#4:0.5:vi- E4:1:ram E4:0.5:U- E4:0.5:ma E4:0.5:voz C#4:0.5:ce- C#4:0.5:les- D#4:0.5:ti- E4:2:al:"),
('S',65,4.5,'media',"C#4:0.5:“Não C#4:0.5:te- D#4:1:nham E4:0.5:me- E4:1:do! B3:0.5:Nas- B3:2.5:ceu‿o F#4:2:Rei!” E4:4:~"),
# Coral forte
('C',69,1,'media',"E4:1:O G#4:1:Rei F#4:1:nas- G#4:1:ceu! E4:1:O E4:1:Rei F#4:1:nas- G#4:1:ceu!"),
('C',71,1,'media',"E4:1:Je- G#4:1:sus, F#4:1:Je- G#4:1:sus! E4:2:O F#4:1:Sal- G#4:1:va- B4:10:dor!"),
# Solista criança suave + respostas (região de Si/Mi)
('S',84,2.5,'baixa',"E4:0.5:Se C4:0.5:e- C4:0.5:xis- C4:0.5:te B3:0.5:me- C4:0.5:do, B3:1:~"),
('S',85,3.5,'baixa',"xB3:0.5:E- xB3:0.5:le xF#4:0.5:traz xF#4:1:paz."),
('S',86,2.5,'baixa',"F#4:0.5:Se F#4:0.5:e- E4:0.5:xis- E4:0.5:te E4:0.5:tris- D#4:0.5:te- E4:0.5:za, D#4:0.5:~ C#4:0.5:E- C#4:0.5:le F#4:0.5:traz F#4:0.5:a- E4:0.5:mor."),
('C',88,1,'media',"D#4:0.5:E- F#4:1.5:le E4:1:traz F#4:0.5:a- D#4:0.5:mor!"),
('S',89,1.5,'media',"E4:0.5:Se E4:0.5:e- F#4:0.5:xis- G#4:1:te‿es- G#4:0.5:cu- E4:0.5:ri- F#4:1:dão…"),
('C',90,3,'media',"E4:0.5:E- F#4:0.5:le G#4:0.5:é‿a A4:0.5:~ G#4:2:luz!"),
('S',91,2.5,'media',"A4:0.5:Se‿e- A4:0.5:xis- A4:0.5:te A4:0.5:pe- A4:0.5:ca- F#4:1:do…"),
('C',92,2,'media',"E4:0.5:E- F#4:0.5:le A4:0.5:é‿o A4:0.5:Sal- F#4:0.5:va- E4:0.5:dor!"),
# Pré-refrão (todos)
('T',93,1,'media',"E4:1:E- E4:2:le A4:0.5:é‿a B4:1.5:luz!"),
('T',94,2,'media',"E4:1:E- F#4:1:le B4:0.5:é‿a B4:1.5:paz!"),
('T',95,2,'media',"F#4:1:E- F#4:1:le C#5:1:é‿o C#5:0.5:ca- B4:0.5:mi- B4:3:nho!"),
('T',97,1,'media',"A4:1:E- A4:1:le B4:2:é A4:2:Je- G#4:2:sus! B4:8:~"),
# Refrão final (todos) — mesma melodia medida do refrão 1; final alongado
('T',101,1,'alta',"G#4:1:Gló- E4:1:ria! B4:1:Gló- G#4:1.5:ria! C#5:0.5:Je- B4:0.5:sus A4:0.5:nas- F#4:2:ceu!"),
('T',103,1,'alta',"G#4:1:Gló- E4:1:ria! B4:1:Gló- G#4:0.5:ria! B4:0.5:O A4:0.5:céu G#4:0.5:a- F#4:0.5:nun- E4:0.5:ci- F#4:2:ou!"),
('T',105,1,'alta',"G#4:1:Paz B4:1:na B4:0.5:Ter- F#4:0.5:ra! F#4:1:Es- B#4:1:pe- A4:1:ran- G#4:1:ça‿e‿a- C#5:1:mor!"),
('T',107,1,'media',"C#5:0.5:Va- B4:0.5:mos A4:0.5:ce- B4:0.5:le- G#4:1:brar! E4:0.5:Nas- A4:0.5:ceu‿o A4:2:Sal- G#4:2:~ F#4:1.5:va- E4:0.5:~ E4:2:dor!"),
# Coral ritmado
('C',110,1.5,'media',"E4:0.5:Je- E4:1:sus E4:1:nas- E4:1:ceu!"),
('C',111,1,'media',"F#4:1.5:Je- G#4:0.5:sus F#4:1:nas- G#4:1:ceu!"),
('C',112,1.5,'media',"E4:0.5:Je- E4:1:sus E4:1:nas- G#4:1:ceu!"),
('C',113,1,'media',"F#4:1:O A4:1:Sal- G#4:0.5:va- F#4:0.5:~ E4:1:dor!"),
# "Ele nasceu" / "Para nos dar…"
('S',114,1.5,'media',"E4:0.5:E- E4:1:le E4:1:nas- A4:0.5:ceu! A#4:0.5:~ B4:1.5:~"),
('C',115,3,'media',"E4:0.5:E- E4:0.5:le F#4:1:nas- E4:0.5:ceu!"),
('C',116,1.5,'media',"E4:0.5:E- G#4:1:le A4:1:nas- B4:1:ceu!"),
('S',117,1,'media',"B4:1:Pa- B4:1:ra F#4:0.25:nos E4:0.75:dar E4:1.25:es- G#4:0.75:pe- A4:0.5:ran- A4:1.5:ça!"),
('S',118,4,'media',"G#4:0.5:Pa- G#4:0.5:ra F#4:2:~ F#4:0.75:nos F#4:0.75:dar E4:0.5:a- A4:0.25:mor! B4:1.25:~"),
('C',120,2.5,'media',"B4:0.5:O B4:2:a- G#4:2:mor!"),
('S',121,3,'media',"G#4:0.5:Pa- A4:0.5:ra B4:1:nos A4:0.25:dar B4:3.25:~ C#5:0.25:sal- B4:0.25:~ G#4:0.5:va- A4:1.5:~ A4:0.25:ção! B4:6.75:~"),
('C',125,3,'media',"G#4:1:Sal- A4:1:va- B4:1:ção! E4:2:~"),
# "Jesus nasceu / O Rei dos reis / O nosso Salvador"
('T',127,1,'media',"G#4:1:Je- B4:1:sus A4:1:nas- G#4:1:ceu! E4:2:~ r:1 G#4:2:Je- B4:1:sus A4:1:nas- G#4:1:ceu!"),
('T',130,1,'media',"E4:1:O G#4:1:Rei A4:1:dos B4:4:reis!"),
('T',131,4,'media',"G#4:0.5:O G#4:0.5:nos- A4:2:so G#4:2:Sal- E4:2.5:va- F#4:0.5:dor! E4:1:~"),
# Grande final: Glória a Deus (todos)
('T',134,1,'media',"E4:2:Gló- G#4:0.5:ria‿a E4:1.5:Deus! B4:2:Gló- G#4:1:ria‿a G#4:1.5:Deus!"),
('T',136,3,'media',"G#4:1:Gló- E4:1:ria‿a B4:2:Deus A4:0.5:~ G#4:0.5:~ F#4:2:nas G#4:0.5:al- A4:1:~ B4:2:~ E4:1.5:tu- F#4:1.5:~ E4:8.5:ras!"),
# Final suave
('C',142,2.5,'baixa',"xB3:0.5:Fe- xC4:1:liz xB3:0.5:Na- xA#3:2:tal…"),
('C',143,3,'media',"B4:1:Je- A4:1.5:sus F#4:2:nas- E4:5.5:ceu…"),
('C',146,2,'baixa',"B4:0.5:(Uh) G#4:0.5:~ F#4:0.5:~ A4:1:~ G#4:1.5:~"),
]
