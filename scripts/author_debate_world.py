"""Original fictional ancient-inspired nonviolent debate world, no historical attributions."""
from pathlib import Path
import copy,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'modules/the-grand-debate'; C=P/'content'
FR=ROOT/'modules/dead-mans-frontier/content'
sys.path.insert(0,str(ROOT/'backend'))
from ud.compatibility import candidates
def read(n):return json.loads((C/(n+'.json')).read_text())
def wr(n,d):(C/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def base(n):return json.loads((FR/(n+'.json')).read_text())
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
langs=['en','de','fr','es','it']
loc={l:{} for l in langs}
def tr(row):
 for l,x in zip(langs,row):loc[l][row[0]]=x
 return row[0]
# Historical-looking fictional places; descriptions make no archaeological claims.
REGIONS=[
('athenian_agora','Athenian Agora','Athener Agora','Agora athénienne','Ágora ateniense','Agorà ateniese','A sunlit fictional public square bordered by colonnades and market stalls. Citizens gather for a scheduled discussion rather than a contest of force.','#b08866'),
('olive_grove','The Olive Grove','Der Olivenhain','L’Oliveraie','El Olivar','L’Uliveto','A quiet grove of silver-green leaves and stone seats, an inviting place to test a definition among friends.','#84966e'),
('marble_academy','The Marble Academy','Die Marmorakademie','L’Académie de marbre','La Academia de Mármol','L’Accademia di marmo','A fictional marble courtyard where pupils compare notes, write on wax tablets and welcome visiting thinkers.','#c2ad8d'),
('garden_of_tranquility','The Garden of Tranquility','Der Garten der Ruhe','Le Jardin de la tranquillité','El Jardín de la Tranquilidad','Il Giardino della tranquillità','A modest enclosed garden with shade and low benches, reserved for reflective discussion.','#879b7a'),
('stoa','The Stoa','Die Stoa','La Stoa','La Estoa','La Stoà','A long sheltered colonnade where differing philosophical groups share a common public space.','#b3a17d'),
('harbor_forum','The Harbor Forum','Das Hafenforum','Le Forum du port','El Foro del Puerto','Il Foro del porto','A stone terrace facing quiet anchored boats, where travellers exchange observations and compare experiences.','#73949b'),
('hall_of_geometry','The Hall of Geometry','Die Halle der Geometrie','La Salle de géométrie','La Sala de Geometría','La Sala della geometria','A luminous hall with abstract geometric mosaics, drawing tablets and carefully arranged demonstration models.','#c0a184'),
('hill_of_observation','The Hill of Observation','Der Beobachtungshügel','La Colline d’observation','La Colina de Observación','Il Colle dell’osservazione','An elevated terrace looking across olive slopes and open water, with a clear view of the changing sky.','#9e9c79'),
('silent_library','The Silent Library','Die stille Bibliothek','La Bibliothèque silencieuse','La Biblioteca Silenciosa','La Biblioteca silenziosa','A calm fictional library of scroll cabinets and oil lamps with separate tables for quiet reading and small conversation.','#a58b70'),
('amphitheatre','The Amphitheatre','Das Amphitheater','L’Amphithéâtre','El Anfiteatro','L’Anfiteatro','A peaceful semicircular theatre where the audience can register different responses to the same argument.','#b49a7d'),
('school_of_questions','The School of Questions','Die Schule der Fragen','L’École des questions','La Escuela de Preguntas','La Scuola delle domande','A sunlit school courtyard whose entrance bears a fictional invitation to offer another question before an answer.','#8a987e'),
('courtyard_of_ideas','The Courtyard of Ideas','Der Hof der Ideen','La Cour des idées','El Patio de las Ideas','Il Cortile delle idee','An open courtyard with marble benches, an olive tree and simple geometric designs made for comparing perspectives.','#b2a08a'),
('temple_steps','The Temple Steps','Die Tempelstufen','Les Marches du temple','Las Escalinatas del Templo','I Gradini del tempio','Broad steps of an invented classical-style public meeting building. Reverence for ideas does not require agreement.','#c2ad99'),
('symposium_hall','The Symposium Hall','Die Symposionshalle','La Salle du symposium','La Sala del Simposio','La Sala del simposio','An elegant, welcoming meeting hall where different schools share an evening of formal and cooperative inquiry.','#a78b7a'),
('coastal_observatory','The Coastal Observatory','Das Küstenobservatorium','L’Observatoire côtier','El Observatorio Costero','L’Osservatorio costiero','An invented terrace above the sea for comparing observation notes, shadows and simple astronomical models.','#7e9ca5'),
('great_philosophical_forum','The Great Philosophical Forum','Das große philosophische Forum','Le Grand Forum philosophique','El Gran Foro Filosófico','Il Grande Foro filosofico','A magnificent open classical-style civic forum with seats for many schools and a shared board for recording points of agreement.','#b69e85'),
('paradox_of_certainty','The Paradox of Certainty','Das Paradox der Gewissheit','Le Paradoxe de la certitude','La Paradoja de la Certeza','Il Paradosso della certezza','An invented seminar room with two matching tablets that raise an abstract question about certainty, not a reconstruction of any historical event.','#ac927a'),
('unanswerable_question','The Unanswerable Question','Die unbeantwortbare Frage','La Question sans réponse','La Pregunta sin Respuesta','La Domanda senza risposta','A shaded small forum for reflecting on a question whose limits may be more instructive than an imposed conclusion.','#83967e'),
('assembly_of_contradictions','The Assembly of Contradictions','Die Versammlung der Widersprüche','L’Assemblée des contradictions','La Asamblea de Contradicciones','L’Assemblea delle contraddizioni','A fictional public assembly where contrary claims can be examined on prepared wax tablets rather than by judging their speakers.','#ae9074'),
('infinite_regress','The Infinite Regress','Der unendliche Regress','La Régression à l’infini','La Regresión Infinita','Il Regressso all’infinito','A colonnade of repeating arches serves as the peaceful image of an abstract, strictly bounded game problem.','#a39b85'),
('labyrinth_of_premises','The Labyrinth of Premises','Das Labyrinth der Prämissen','Le Labyrinthe des prémisses','El Laberinto de las Premisas','Il Labirinto delle premesse','An invented geometric garden whose branching paths symbolise clearly authored chains of premises.','#8d9d78'),
('symposium_twelve_schools','The Symposium of Twelve Schools','Das Symposion der zwölf Schulen','Le Symposium des douze écoles','El Simposio de las Doce Escuelas','Il Simposio delle dodici scuole','Twelve distinct school emblems hang in a fictional courtyard of shared inquiry. Each school is invited to contribute.','#b49b84'),
('great_examination','The Great Examination','Die große Prüfung','Le Grand Examen','El Gran Examen','Il Grande esame','A bright academic hall for a voluntary examination of structured game arguments under announced rules.','#c4b397'),
('limits_of_knowledge','The Limits of Knowledge','Die Grenzen des Wissens','Les Limites du savoir','Los Límites del Conocimiento','I Limiti della conoscenza','An open terrace above a coastal vista. Its arrangement suggests the distinction between what can be observed and what still remains unknown.','#849c9d')]
REG={r[0]:dict(id=r[0],name=tr(r[1:6]),description=r[6],color=r[7]) for r in REGIONS}
TOPICS=[
('good_life','What is a good life?','Was ist ein gutes Leben?','Qu’est-ce qu’une vie bonne ?','¿Qué es una buena vida?','Che cos’è una vita buona?'),
('freedom','What does freedom mean?','Was bedeutet Freiheit?','Que signifie la liberté ?','¿Qué significa la libertad?','Che cosa significa libertà?'),
('justice','What is justice?','Was ist Gerechtigkeit?','Qu’est-ce que la justice ?','¿Qué es la justicia?','Che cos’è la giustizia?'),
('certainty','Is certain knowledge possible?','Ist sicheres Wissen möglich?','Un savoir certain est-il possible ?','¿Es posible el conocimiento cierto?','È possibile una conoscenza certa?'),
('free_will','What is free will?','Was bedeutet freier Wille?','Qu’est-ce que le libre arbitre ?','¿Qué es el libre albedrío?','Che cos’è il libero arbitrio?'),
('friendship','What makes friendship valuable?','Was macht Freundschaft wertvoll?','Que vaut l’amitié ?','¿Qué hace valiosa la amistad?','Che cosa rende preziosa l’amicizia?'),
('opinion_knowledge','How do opinion and knowledge differ?','Worin unterscheiden sich Meinung und Wissen?','Quelle différence entre opinion et savoir ?','¿En qué se distinguen opinión y conocimiento?','Come differiscono opinione e conoscenza?'),
('happiness','What is happiness?','Was ist Glück?','Qu’est-ce que le bonheur ?','¿Qué es la felicidad?','Che cos’è la felicità?'),
('truth','What is truth?','Was ist Wahrheit?','Qu’est-ce que la vérité ?','¿Qué es la verdad?','Che cos’è la verità?'),
('society','How might a society be organised?','Wie könnte eine Gesellschaft organisiert sein?','Comment organiser une société ?','¿Cómo organizar una sociedad?','Come organizzare una società?'),
('nature','What can we know of nature?','Was können wir über die Natur wissen?','Que savons-nous de la nature ?','¿Qué podemos saber de la naturaleza?','Che cosa possiamo sapere della natura?'),
('emotion','What role do emotions play?','Welche Rolle spielen Emotionen?','Quel rôle jouent les émotions ?','¿Qué papel tienen las emociones?','Quale ruolo hanno le emozioni?'),
('identity','What does personal identity mean?','Was bedeutet persönliche Identität?','Que signifie l’identité personnelle ?','¿Qué significa la identidad personal?','Che cosa significa identità personale?'),
('change','Is change inevitable?','Ist Veränderung unvermeidbar?','Le changement est-il inévitable ?','¿Es inevitable el cambio?','Il cambiamento è inevitabile?'),
('language','What can language do?','Was kann Sprache leisten?','Que peut le langage ?','¿Qué puede hacer el lenguaje?','Che cosa può fare il linguaggio?'),
('morality','What makes an action moral?','Was macht eine Handlung moralisch?','Qu’est-ce qui rend un acte moral ?','¿Qué hace moral una acción?','Che cosa rende morale un’azione?'),
('beauty','What is beauty?','Was ist Schönheit?','Qu’est-ce que la beauté ?','¿Qué es la belleza?','Che cos’è la bellezza?'),
('knowledge_origin','How does knowledge arise?','Wie entsteht Erkenntnis?','Comment naît la connaissance ?','¿Cómo surge el conocimiento?','Come nasce la conoscenza?'),
('knowledge_limits','What are the limits of knowledge?','Welche Grenzen hat Wissen?','Quelles sont les limites du savoir ?','¿Cuáles son los límites del conocimiento?','Quali sono i limiti della conoscenza?'),
('wisdom','What is wisdom?','Was ist Weisheit?','Qu’est-ce que la sagesse ?','¿Qué es la sabiduría?','Che cos’è la saggezza?')]
for topic in TOPICS:tr(topic[1:])
# Original fictional mentors Thaleia Meles, Diodoros Soter, Kallista Neris;
# rival Menon Aster, no depiction or quotation of actual historical philosophers.
# Mission tuple title translations, scene, topic, format, plot, objective.
CHAPTERS=[
('first_question','The First Question','Die erste Frage','La Première Question','La Primera Pregunta','La Prima domanda','Thaleia Meles opens a small circle in an imagined Greek academy. Diodoros Soter agrees to introduce the new group to the Great Symposium if it first demonstrates patient inquiry.',[
('An Invitation to Think','Eine Einladung zum Denken','Une invitation à réfléchir','Una invitación a pensar','Un invito a riflettere','marble_academy','wisdom','dialogue','Thaleia Meles: “No one here inherits an answer. Bring one question, and we will begin.” Attend the introductory team exchange.','resolve'),
('The Shared Definition','Die gemeinsame Definition','La définition commune','La definición compartida','La definizione comune','school_of_questions','language','logical','Diodoros asks learners to distinguish a term from the examples attached to it. Complete a predefined five-part argument chain, not a historical philosophical proof.','arguments_completed'),
('Learning to Listen','Zuhören lernen','Apprendre à écouter','Aprender a escuchar','Imparare ad ascoltare','olive_grove','friendship','symposium','Kallista Neris proposes that two circles agree on what deserves another question. Aim for shared understanding rather than pressure.','shared_understanding'),
('A Question of Confidence','Eine Frage des Vertrauens','Une question de confiance','Una cuestión de confianza','Una questione di fiducia','garden_of_tranquility','certainty','duel','A visiting scholar, Menon Aster, invites one new thinker to a friendly one-on-one dialectical exercise. Disagreement carries no penalty to personal dignity.','duel'),
('The First Principles','Die ersten Prinzipien','Les premiers principes','Los primeros principios','I primi principi','marble_academy','knowledge_origin','logical','Thaleia shows the circle how a chosen premise belongs in a bounded example. Her patient colleague challenges the group to explain the relation between premise and conclusion.','coherence_at_least')]),
('beneath_olive','Beneath the Olive Trees','Unter den Olivenbäumen','Sous les oliviers','Bajo los Olivos','Sotto gli ulivi','Members of the circle ask which virtues and forms of cooperation should guide their new academy. The first visiting schools offer different perspectives rather than permanent answers.',[
('A Cup and a Question','Ein Becher und eine Frage','Une coupe et une question','Una copa y una pregunta','Una coppa e una domanda','olive_grove','good_life','dialogue','Two invented travellers present different ideas of a worthwhile day. Recognise that the game criteria concern this sample, not the value of their lives.','insight_at_least'),
('The Quiet Exchange','Der ruhige Austausch','L’échange tranquille','El intercambio tranquilo','Lo scambio tranquillo','garden_of_tranquility','emotion','symposium','Kallista compares two descriptions of calm reflection. Build enough shared understanding to support a joint note for future learners.','shared_understanding'),
('Friendship and Difference','Freundschaft und Unterschied','L’amitié et la différence','Amistad y diferencia','Amicizia e differenza','stoa','friendship','dialogue','A visitor worries that friends with different methods cannot collaborate. Protect the participation of a selected ally throughout a bounded exchange.','protect'),
('A Small Account of Happiness','Eine kleine Skizze des Glücks','Une petite esquisse du bonheur','Una pequeña reflexión sobre la felicidad','Un piccolo saggio sulla felicità','olive_grove','happiness','logical','Thaleia proposes an example whose statements must be kept separate. Accepting a correction is encouraged, and the criterion is a predefined argument structure.','arguments_completed'),
('A Place for Questions','Ein Platz für Fragen','Une place pour les questions','Un lugar para preguntas','Un posto per le domande','garden_of_tranquility','wisdom','examination','The academy agrees to invite visitors with contrasting philosophical approaches. Its first visiting examiner tests the circle’s ability to sustain a position without treating dissent as ignorance.','position_held')]),
('voice_agora','The Voice of the Agora','Die Stimme der Agora','La Voix de l’agora','La Voz del Ágora','La Voce dell’agorà','The circle is invited to a public gathering. Menon cautions that a persuasive speech can merit applause without establishing a valid conclusion.',[
('The Morning Audience','Das Morgenpublikum','Le public du matin','El público de la mañana','Il pubblico del mattino','athenian_agora','language','public','A courteous host invites the group to present a simple argument to a mixed audience. Reach the defined audience criterion independently of logical validity.','audience_at_least'),
('Two Ways to Speak','Zwei Arten zu sprechen','Deux façons de parler','Dos maneras de hablar','Due modi di parlare','amphitheatre','truth','public','Menon demonstrates that two fictional speeches can attract equal attention while offering different reasoning. Distinguish an unsupported claim in the game.','fallacies_identified'),
('The Harbor Comparison','Der Hafenvergleich','La comparaison du port','La comparación del puerto','Il confronto del porto','harbor_forum','nature','logical','Travellers bring two observations of a route and disagree about what follows from them. Collect the required bounded evidence.','evidence_at_least'),
('An Audience and a Claim','Ein Publikum und eine Behauptung','Un public et une affirmation','Un público y una afirmación','Un pubblico e una tesi','athenian_agora','opinion_knowledge','public','Diodoros asks the learners to present a claim, revisit its evidence, and acknowledge a correction where the fictional rule identifies one.','corrections_made'),
('The Orator’s Invitation','Die Einladung des Redners','L’invitation de l’orateur','La invitación del orador','L’invito dell’oratore','amphitheatre','society','assembly','A respected fictional public speaker invites the circle to explain the difference between reaching an audience and settling a particular sample conclusion.','audience_at_least')]),
('foundations_reason','Foundations of Reason','Grundlagen der Vernunft','Fondements de la raison','Fundamentos de la razón','Fondamenti della ragione','The circle’s reputation earns access to a hall of geometry and a library of methodological examples. The group works on the structure rather than the prestige of an argument.',[
('A Defined Triangle','Ein definiertes Dreieck','Un triangle défini','Un triángulo definido','Un triangolo definito','hall_of_geometry','knowledge_origin','logical','A geometric instructor supplies a finite symbolic example; the objective is to complete the authored chain, not a mathematical theorem beyond the game.','arguments_completed'),
('The Missing Premise','Die fehlende Prämisse','La prémisse manquante','La premisa que falta','La premessa mancante','labyrinth_of_premises','certainty','logical','Two fictional notes omit different assumptions. Assemble a complete game chain without treating the omission as a flaw in the author’s character.','arguments_completed'),
('Two Paths of Reasoning','Zwei Wege des Denkens','Deux voies de raisonnement','Dos caminos de razonamiento','Due vie di ragionamento','hall_of_geometry','opinion_knowledge','logical','Diodoros compares two authored inferential paths and asks the circle to collect enough evidence before deciding which can be completed in this example.','evidence_at_least'),
('A Correction in the Margins','Eine Korrektur am Rand','Une correction en marge','Una corrección al margen','Una correzione a margine','silent_library','truth','examination','A margin note documents a correction rather than concealing a gap. Review a defined fallacy or acknowledge an alternative conclusion.','fallacies_identified'),
('The Geometry Examination','Die Geometrieprüfung','L’examen de géométrie','El examen de geometría','L’esame di geometria','great_examination','certainty','examination','The fictional examiner Lysa of the Marble Academy presents several short structures to test internal game coherence. The group need not adopt her philosophical outlook.','coherence_at_least')]),
('nature_reality','The Nature of Reality','Die Natur der Wirklichkeit','La Nature de la réalité','La Naturaleza de la Realidad','La Natura della realtà','The academy visits travellers and observers. Several incompatible descriptions of a changing landscape can be compared without claiming that the game discovers the structure of the real universe.',[
('Across the Harbor','Jenseits des Hafens','De l’autre côté du port','Al otro lado del puerto','Oltre il porto','harbor_forum','change','dialogue','Kallista collects observations from two travellers whose routes differed. Accumulate evidence before generalising from their examples.','evidence_at_least'),
('The Shadow on the Terrace','Der Schatten auf der Terrasse','L’ombre sur la terrasse','La sombra en la terraza','L’ombra sulla terrazza','hill_of_observation','nature','logical','An invented observation exercise presents two shadow records. Complete the selected evidence requirement.','evidence_at_least'),
('A Different Description','Eine andere Beschreibung','Une autre description','Una descripción distinta','Una descrizione diversa','coastal_observatory','identity','symposium','One observer and one mathematician draw the same fictional shoreline differently. Establish shared understanding rather than insisting that one drawing is the only acceptable representation.','shared_understanding'),
('The Question of Change','Die Frage nach Veränderung','La question du changement','La pregunta del cambio','La domanda sul cambiamento','hill_of_observation','change','dialogue','Menon invites the circle to recognise which conclusion in a prepared chain was not supported by its premise.','fallacies_identified'),
('The Observer’s Record','Das Protokoll des Beobachters','Le registre de l’observateur','El registro del observador','Il registro dell’osservatore','coastal_observatory','knowledge_limits','examination','A patient observer concludes the exercise by asking which part of the invented observations can support the sample and which remains an open question.','insight_at_least')]),
('school_doubt','The School of Doubt','Die Schule des Zweifels','L’École du doute','La Escuela de la Duda','La Scuola del dubbio','The circle has become more confident. Menon now invites the pupils to notice when an apparently complete answer rests on a missing assumption.',[
('The Unexamined Assumption','Die ungeprüfte Annahme','L’hypothèse non examinée','La suposición no examinada','L’ipotesi non esaminata','school_of_questions','certainty','logical','Menon supplies a particular flawed structure. The game recognizes its predetermined inconsistency rather than asserting that all commitment to the topic is a mistake.','fallacies_identified'),
('A Patient Doubt','Ein geduldiger Zweifel','Un doute patient','Una duda paciente','Un dubbio paziente','garden_of_tranquility','knowledge_limits','dialogue','A reflective teacher encourages the circle to collect Insight and to leave an unsettled claim explicitly unsettled.','insight_at_least'),
('The Endless Why','Das endlose Warum','Le pourquoi sans fin','El porqué infinito','Il perché infinito','infinite_regress','knowledge_origin','logical','The class exercises a bounded argument chain, then notes that an imagined further question need not require the game to continue forever.','arguments_completed'),
('Admitting a Revision','Eine Überarbeitung eingestehen','Admettre une révision','Admitir una revisión','Ammettere una revisione','unanswerable_question','truth','symposium','Diodoros voluntarily revises a sample statement. The circle must show how shared understanding can be improved by a correction.','shared_understanding'),
('The Paradox of Certainty','Das Paradox der Gewissheit','Le paradoxe de la certitude','La paradoja de la certeza','Il paradosso della certezza','paradox_of_certainty','certainty','examination','Menon offers a final bounded examination of a prepared argument whose weakness is encoded by the game’s rules. Its result does not rank the schools by philosophical truth.','fallacies_identified')]),
('measure_justice','The Measure of Justice','Das Maß der Gerechtigkeit','La Mesure de la justice','La Medida de la Justicia','La Misura della giustizia','An imagined assembly asks different academies to recommend a shared procedure for civic discussion. The participants disagree about its principles, not about their right to be heard.',[
('A Seat in the Assembly','Ein Sitzplatz in der Versammlung','Une place à l’assemblée','Un asiento en la asamblea','Un posto nell’assemblea','temple_steps','society','assembly','A moderator lists several fictional plans for an open discussion. Gather audience influence without mistaking approval for proof.','audience_at_least'),
('The Two Proposed Rules','Die zwei vorgeschlagenen Regeln','Les deux règles proposées','Las dos reglas propuestas','Le due regole proposte','assembly_of_contradictions','justice','logical','An invented legal thinker presents two proposals that rely on different assumptions. Complete a selected chain to examine one.','arguments_completed'),
('Freedom to Disagree','Freiheit zum Widerspruch','La liberté de désaccord','La libertad de discrepar','La libertà di dissentire','stoa','freedom','symposium','Thaleia asks the assembly to record an area of agreement without requiring unanimity on the entire philosophical question.','shared_understanding'),
('A Place for the Minority','Ein Platz für die Minderheit','Une place pour la minorité','Un lugar para la minoría','Un posto per la minoranza','temple_steps','justice','assembly','A quiet speaker asks that a representative continue to participate while alternative fictional claims are considered. Maintain their active participation through the bounded exchange.','protect'),
('The Measure of the Forum','Das Maß des Forums','La mesure du forum','La medida del foro','La misura del foro','athenian_agora','morality','assembly','An independent mediator asks the circle to hold a position through an announced series of objections while keeping respect for the other speakers.','position_held')]),
('search_good_life','The Search for the Good Life','Die Suche nach dem guten Leben','La Recherche de la vie bonne','La Búsqueda de la Buena Vida','La Ricerca della vita buona','The assembly’s proposed procedure inspires a quieter enquiry about how the academy itself might live and work. Different people describe worthwhile goals differently.',[
('The Student’s Choice','Die Wahl des Schülers','Le choix de l’élève','La elección del alumno','La scelta dello studente','courtyard_of_ideas','free_will','dialogue','Kallista asks a fictional pupil to choose between two defined course descriptions. The circle examines the stated reasons rather than claiming to resolve free will.','insight_at_least'),
('Correspondence on Happiness','Briefe über Glück','Correspondance sur le bonheur','Correspondencia sobre la felicidad','Corrispondenza sulla felicità','silent_library','happiness','logical','Two invented letters offer differing examples of happiness. Complete an evidence-based game exchange without generalising beyond the sample.','evidence_at_least'),
('The Value of Friendship','Der Wert der Freundschaft','La valeur de l’amitié','El valor de la amistad','Il valore dell’amicizia','olive_grove','friendship','symposium','A guest proposes a co-authored note on friendship between people who disagree. Reach the explicit shared progress criterion.','shared_understanding'),
('The Reflection of Beauty','Die Reflexion der Schönheit','La réflexion sur la beauté','La reflexión sobre la belleza','La riflessione sulla bellezza','courtyard_of_ideas','beauty','public','A poet and an observer describe the same fictional mosaic. The audience may appreciate both without determining one logically superior taste.','audience_at_least'),
('The Academy’s Own Proposal','Der eigene Vorschlag der Akademie','La proposition de l’académie','La propuesta de la academia','La proposta dell’accademia','marble_academy','good_life','examination','Thaleia asks the circle to complete a small discussion structure about a worthwhile activity. A visiting examiner offers another perspective, not a definitive verdict on life.','arguments_completed')]),
('symposium_rivals','The Symposium of Rivals','Das Symposion der Rivalen','Le Symposium des rivaux','El Simposio de los Rivales','Il Simposio dei rivali','Many fictional schools now accept the academy as a participant. Menon joins the symposium, pleased that former opponents can become co-authors.',[
('The Twelve Invitations','Die zwölf Einladungen','Les douze invitations','Las doce invitaciones','I dodici inviti','symposium_twelve_schools','wisdom','symposium','Each school receives an invitation to contribute a limited point of inquiry. Work towards a shared understanding without declaring a winner of philosophical history.','shared_understanding'),
('A Rival’s Correction','Die Korrektur eines Rivalen','La correction d’un rival','La corrección de un rival','La correzione di un rivale','symposium_hall','opinion_knowledge','logical','Menon identifies a prepared weakness in his own fictional example, offering another path if the group recognises it.','corrections_made'),
('The Premises Revisited','Die erneut geprüften Prämissen','Les prémisses réexaminées','Las premisas revisadas','Le premesse riesaminate','labyrinth_of_premises','truth','logical','The assembly reviews the structure of its joint statement. Complete one of the explicit argument chains so another speaker can examine it.','arguments_completed'),
('The Respectful Opponent','Der respektvolle Gegenspieler','L’opposant respectueux','El oponente respetuoso','L’avversario rispettoso','symposium_hall','emotion','duel','Menon challenges a single member to a friendly one-on-one exchange. The opportunity to concede or revise a position is explicitly respected.','duel'),
('The Symposium’s Record','Das Protokoll des Symposions','Le compte rendu du symposium','El acta del simposio','Il verbale del simposio','symposium_twelve_schools','wisdom','symposium','The synoptic scholar invites the circle to connect the participants’ distinct contributions into a finite record, including questions that remain open.','shared_understanding')]),
('grand_debate','The Grand Debate','Die große Debatte','Le Grand Débat','El Gran Debate','Il Grande dibattito','The academy is admitted to the Great Symposium with the opportunity to participate, not an expectation that its school must defeat all other ideas.',[
('The Great Forum Opens','Das große Forum öffnet','Le grand forum s’ouvre','El gran foro se abre','Il grande foro apre','great_philosophical_forum','society','public','A public speaker welcomes the circle and its varied alumni. Gain a bounded audience response while recognising that this measure is separate from logical coherence.','audience_at_least'),
('The Limits of Knowledge','Die Grenzen des Wissens','Les limites du savoir','Los límites del conocimiento','I limiti della conoscenza','limits_of_knowledge','knowledge_limits','examination','An examiner presents a carefully limited sample of observations and claims. Collect evidence and mark the sample’s remaining limits.','evidence_at_least'),
('The Final Argument Chain','Die letzte Argumentationskette','La dernière chaîne d’arguments','La última cadena argumentativa','L’ultima catena argomentativa','great_examination','knowledge_origin','logical','Diodoros records the chain’s premise, evidence and conclusion as visibly defined game pieces. A final successful chain entitles the circle to the next discussion.','arguments_completed'),
('A Conclusion That Can Change','Eine Schlussfolgerung, die sich ändern kann','Une conclusion qui peut changer','Una conclusión que puede cambiar','Una conclusione che può cambiare','great_philosophical_forum','change','symposium','Thaleia asks the groups to record a bounded area of agreement while preserving room for later revisions. Strive for shared understanding.','shared_understanding'),
('Wisdom Is Earned','Weisheit wird erworben','La sagesse se mérite','La sabiduría se gana','La saggezza si conquista','great_philosophical_forum','wisdom','examination','The Grand Symposium concludes its final finite game challenge. The speakers publish their shared record, welcome objections and leave open questions unresolved. No game outcome is a proven philosophical answer.','final')])]
SCHOOLS=['stoics','cynics','skeptics','epicureans','platonists','peripatetics','pythagoreans','atomists','eleatics','heracliteans','cyrenaics','sophists']
CLASSES=['logician','dialectician','rhetorician','skeptic','provocateur','natural_philosopher','mathematician','geometer','ethicist','metaphysician','epistemologist','historian','mediator','teacher','mentor','orator','scholar','poet','archivist','questioner','systematic_thinker','free_thinker','astronomer','political_philosopher','legal_thinker','moral_critic','analogy_master','empirical_observer','contemplative','interdisciplinary_scholar']
PREF=['orator','contemplative','teacher','mediator','ethicist','historian','geometer','empirical_observer','archivist','rhetorician','questioner','metaphysician','legal_thinker','interdisciplinary_scholar','astronomer','dialectician']
MATS=['papyrus_sheets','wax_tablets','writing_ink','bronze_fittings','clay_tokens','olive_branches','parchment_fragments','geometry_notes','observation_records','scholarly_letters','laurel_leaves','academy_seals']
CHALLENGES=[
('paradox_of_certainty','The Certainty Examiner','skeptic','skeptics','A fictional examiner introduces a prepared counterexample and tests the circle’s ability to hold and revise arguments.',('purge','resource_drain','strike')),
('unanswerable_question','The Patient Questioner','questioner','cynics','A courteous questioner accepts unresolved observations while testing whether the team can recognise its limits.',('debuff','repair','purge')),
('assembly_of_contradictions','The Assembly Moderator','mediator','stoics','A mediator reviews competing positions, gives time for reflection and measures the fictional exchange.',('shield','resource_drain','pulse')),
('infinite_regress','The Examiner of Further Reasons','logician','eleatics','A bounded sequence of requests for reasons tests internal consistency without asking participants to solve an infinite real problem.',('drain','shield','strike')),
('labyrinth_of_premises','The Path of Premises Tutor','dialectician','platonists','A teacher offers a sequence of defined premises and challenges the circle to explain their relations.',('repair','pulse_debuff','resource_drain')),
('symposium_twelve_schools','The Symposium Facilitator','interdisciplinary_scholar','epicureans','A facilitator preserves room for different viewpoints and challenges the team to work through a shared structure.',('shield','repair','debuff')),
('great_examination','The Marble Academy Examiner','systematic_thinker','peripatetics','An original examiner offers a sequence of authored abstract examples whose internal rules remain visible.',('resource_drain','purge','pulse')),
('limits_of_knowledge','The Keeper of Unsettled Questions','epistemologist','skeptics','A scholar asks which part of the defined example remains unsupported. Admitting the limit is compatible with success.',('purge','feedback','repair'))]
RAID_BOSSES=[
('first_principles','Thaleia Meles, the First Principles Tutor','marble_academy','teacher','stoics','Thaleia tests whether the circle can distinguish a stated premise, an inference and a conclusion in a predefined game structure.',('shield','debuff','purge','strike')),
('patient_doubter','Menon Aster, the Patient Doubter','school_of_questions','skeptic','skeptics','A respectful rival alternates between reviewing temporary advantages, posing questions, and inviting reconsideration.',('purge','resource_drain','debuff','feedback')),
('public_orator','Kallista Neris, the Public Orator','amphitheatre','rhetorician','sophists','Kallista asks the circle to separate audience recognition from coherence in a formal, friendly public debate.',('pulse','shield','drain','repair')),
('geometry','Lysa of the Marble Academy','hall_of_geometry','geometer','pythagoreans','An original examiner presents bounded geometric-pattern arguments, with clearly announced stages.',('shield','resource_drain','repair','pulse')),
('justice','Mnesis the Assembly Mediator','temple_steps','political_philosopher','peripatetics','An independent mediator introduces competing fictional civic proposals and maintains fair opportunities for response.',('debuff','purge','repair','resource_drain')),
('good_life','Philon the Garden Tutor','garden_of_tranquility','contemplative','epicureans','A reflective teacher encourages patience and asks participants to support one another through difficult examples.',('repair','shield','drain','pulse_debuff')),
('synoptic_scholar','Diodoros Soter, the Synoptic Scholar','symposium_hall','interdisciplinary_scholar','atomists','Diodoros compares different authored types of evidence and invites participants to record what remains unresolved.',('resource_drain','pulse_debuff','purge','strike')),
('grand_symposium','The Great Symposium Moderator','great_philosophical_forum','dialectician','heracliteans','A fictional moderator leads the final sequence of defined argument structures, acknowledges corrections and records shared points without declaring any doctrine universally true.',('purge','drain','shield','pulse_debuff'))]
def load_pack():
 data={}
 for n in ('classes','factions','groupings','compatibility','rarity','status_effects','combat_resources','gear_rules','character_rules','combat_rules'):
  if (C/(n+'.json')).exists():data[n]=read(n)
 return data
def make_identity(data,f,cl,index):
 c=candidates(f,data=data)
 cl=cl if cl in c else (PREF[index%len(PREF)] if PREF[index%len(PREF)] in c else sorted(c)[index%len(c)])
 groups={}
 for dim in data.get('groupings',[]):
  if dim['id'] not in ('origin_region','professional_background','specialization'):continue
  options=[v['id'] for v in dim['members'] if cl in candidates(f,data=data,groups={**groups,dim['id']:v['id']},only_class=cl)]
  if options:groups[dim['id']]=options[index%len(options)]
 return dict(faction_id=f,archetype=cl,gender=['female','male','male','female','nonbinary'][index%5],**({'groups':groups} if groups else {}))
def local_name(ident,index,used):
 n=json.loads((P/'names/names.json').read_text());origin=ident.get('groups',{}).get('origin_region','hellenic')
 pool=n['pools'].get(origin,n['pools']['hellenic']);first=pool.get('first_'+ident['gender'],pool['first']);last=pool.get('last_'+ident['gender'],pool['last'])
 total=len(first)*len(last)
 for off in range(total):
  k=(index*13+off)%total; i,j=divmod(k,len(last));name=(first[i]+' '+last[j]).strip()
  if name not in used:used.add(name);return name
 raise ValueError('Insufficient local fixed-opponent name combinations: '+origin)
def hint(data,idn,n,description):
 c=next(x for x in data['classes'] if x['id']==idn['archetype']); f=data['factions']['factions'][idn['faction_id']]
 groups=idn.get('groups',{});dims={x['id']:x for x in data.get('groupings',[])}
 labels=[next((m.get('name',v) for m in dims[k]['members'] if m['id']==v),v) for k,v in groups.items() if k in dims]
 return '; '.join([n,description,c['name'],f['name'],*labels,'original adult fictional philosopher in an imagined Greek antiquity, peaceful scholarly posture, classical garments and writing objects, varied natural facial features and ages, traditional richly textured oil painting inspired by Renaissance compositions of antiquity; no weapons, no violence, no depiction of a known historical person or reproduction of a famous painting'])
def phases(ops,theme,ix):
 names={'shield':('Careful Qualification','A bounded temporary Resolve reserve supports the speaker. Acknowledge the qualification.'),'repair':('Calm Reflection','A small amount of composure is restored. The exchange remains finite.'),'strike':('Focused Question','A precise defined argument has an impact on the current highest-Resolve opposing speaker. Their dignity is unchanged.'),'pulse':('Collective Question','A bounded public question reaches the active opposing participants.'),'feedback':('Thoughtful Reply','A defined response changes opposing Resolve and removes one action point temporarily.'),'pulse_debuff':('Review the Assumptions','A bounded argument impact and temporary reflection condition affect the exchange.'),'resource_drain':('Evidence Review','A small amount of Evidence is consumed; preserve enough for later reasoning.'),'debuff':('A Request to Reconsider','A defined argument condition slows the exchange without denying the next opportunity to participate.'),'purge':('Check the Support','One temporary positive effect on each active opposing participant is neutralised; no learned skill or property is lost.'),'drain':('A Moment to Think','A bounded action point delay leaves alternative actions available.')}
 rows=[]
 for j,op in enumerate(ops):
  name,desc=names[op]
  p=dict(name=name,description=desc,telegraph=desc,threshold=[1,.72,.44,.22][j] if len(ops)==4 else [1,.62,.28][j],mechanic=op,
    power=2 if op=='resource_drain' else 1 if op in ('drain','purge','debuff') else .09 if op=='shield' else .05 if op=='repair' else .07,defense=round(1.09-.055*j,2),attack=round(.98+.045*j,2),initiative=round(1+.02*j,2),theme=theme)
  if op in ('strike','pulse','feedback','pulse_debuff'):p['damage_type']=theme
  if op in ('debuff','pulse_debuff'):p['status']=['questioned','weakened','slowed','uncertain','contradiction','reconsidering','exposed','marked'][ix%8]
  if op=='resource_drain':p['resource']='evidence'
  if op=='shield':p['entry_shield']=.06
  rows.append(p)
 if ix>=8:
  phase_titles=[
   ['Define the Question','Question the Assumption','Reconsider the Support','Conclude the Example'],
   ['Suspend Judgment','Test the Evidence','Invite a Correction','Acknowledge the Reply'],
   ['The Public Introduction','Patient Qualification','A Pause for the Audience','Reflect on the Speech'],
   ['Construct the Pattern','Check the Given Values','Revisit the Diagram','State the Result'],
   ['Offer a Civic Proposal','Distinguish the Cases','Restore Composure','Examine the Common Evidence'],
   ['Quiet Reflection','Protect the Deliberation','Give a Moment to Think','Compare the Alternatives'],
   ['Compare the Observations','Check the Assumptions','Acknowledge the Correction','Publish the Example'],
   ['Review the Prior Accounts','Leave Time for Reflection','Keep Room for Dissent','Record the Shared Conclusions']]
  for row,n in zip(rows,phase_titles[ix-8]):row['name']=n
 return rows
def create_boss(data,id,title,scene,cl,f,description,ops,j,raid):
 ident=make_identity(data,f,cl,j)
 if raid:
  ident['gender']='female' if j in (8,10,11,12) else 'male'
  if 'groups' in ident and 'origin_region' in ident['groups']:ident['groups']['origin_region']= ['corinth','athens','rhodes','athens','thebes','samos','miletus','athens'][j-8]
  # Retain exact valid origin if a naming category is not present.
  origins=next((x for x in data.get('groupings',[]) if x['id']=='origin_region'),{}).get('members',[])
  if ident.get('groups',{}).get('origin_region') not in {x['id'] for x in origins}:ident.get('groups',{})['origin_region']=origins[j%len(origins)]['id']
 mini=make_identity(data,SCHOOLS[(j+7)%12],PREF[(j+3)%16],j+2)
 rank=min(6,2+j//3); cap=data['rarity'][rank-1]['max_level'];level=min(cap,6+j*5)
 theme=['deduction','reflection','ethics','logic','analogy','rhetoric','logic','observation','deduction','reflection','rhetoric','logic','ethics','induction','observation','analogy'][j]
 return dict(id=id,name=title,description=description,background=scene,color=REG[scene]['color'],**ident,
   **{'minion_'+k:v for k,v in mini.items()},rank=rank,level=level,hp_factor=round((1.45 if not raid else 1.77)+(j%4)*.06,2),attack_factor=round(.9+(j%4)*.025,2),
   portrait_hint=hint(data,ident,title,description),set_id=id+'_set',set_name=title.removeprefix('The ').split(',')[0]+' Study Set',resistances={theme:.13,'logic' if theme!='logic' else 'reflection':-.08},phases=phases(ops,theme,j))
def bosses(data):
 out=[]
 for j,(scene,title,cl,f,description,ops) in enumerate(CHALLENGES):out.append(create_boss(data,'challenge_'+scene,title,scene,cl,f,description,ops,j,False))
 for j,(id,title,scene,cl,f,description,ops) in enumerate(RAID_BOSSES):out.append(create_boss(data,'boss_'+id,title,scene,cl,f,description,ops,8+j,True))
 return out

def objective(kind,index=0):
 labels={'arguments_completed':'Complete an Authored Argument Chain','evidence_at_least':'Collect Evidence','coherence_at_least':'Maintain Coherence','insight_at_least':'Collect Insight','fallacies_identified':'Identify Defined Fallacies','corrections_made':'Acknowledge Corrections','audience_at_least':'Gain Audience Response','shared_understanding':'Reach Shared Understanding','position_held':'Sustain the Position','protect':'Maintain the Speaker’s Participation','leader_defeated':'Resolve the Lead Speaker’s Position'}
 # Evidence and Insight starts at four; threshold above that default avoids
 # automatically resolving the objective without contributing any action.
 targets={'arguments_completed':1 if index<5 else 2,'evidence_at_least':6+index%3,'coherence_at_least':12+index%3,'insight_at_least':6+index%3,'fallacies_identified':1,'corrections_made':1,'audience_at_least':6+index%3,'shared_understanding':5+index%3,'position_held':4,'protect':4,'leader_defeated':1}
 o=dict(id=kind,name=labels[kind],kind=kind,target=targets[kind])
 if kind=='protect':o['index']=0
 return o
def campaign(data,boss_defs):
 out=[];seq=0;used=set()
 for ci,(id,en,de,fr,es,it,story,missions) in enumerate(CHAPTERS):
  ch=dict(id=id,name=tr((en,de,fr,es,it)),story=story,background=missions[0][5],color=REG[missions[0][5]]['color'],missions=[])
  for mi,m in enumerate(missions):
   title=tr(m[:5]);scene,topic,format,story,kind=m[5:];ri=list(REG).index(scene);rank=min(6,1+seq//8)
   cap=data['rarity'][rank-1]['max_level'];level=min(cap,1+seq*2);sz=1 if kind=='duel' else min(5,2+seq//14)
   entry=dict(id=slug(title),name=title,story=story,rank=rank,level=level,size=sz,reward=8+seq*3,background=scene,difficulty='normal' if seq<27 else 'hard' if seq<45 else 'expert',round_limit=48 if seq<24 else 60,encounter=[])
   cooperative=kind=='shared_understanding' or format=='symposium'
   entry['conditions']={'debate':{'topic':topic,'format':format,**({'cooperative':True} if cooperative else {})}}
   if kind=='duel':entry['duel']=True
   elif kind!='resolve':
    k=kind if kind!='final' else 'arguments_completed';obs=[objective(k,ci)]
    # Strict goals distinguish logical and collaborative encounters from
    # conventional Resolve competition. The universal build/review/support
    # actions allow any class to contribute. Other tests may resolve normally.
    strict=kind=='shared_understanding' or (kind=='arguments_completed' and ci in (0,3,5,9))
    if kind=='final':obs.extend([objective('coherence_at_least',ci),objective('leader_defeated',ci)])
    entry['conditions']['operations']={'objectives':obs,'logic':'any','allow_defeat':not strict}
    if kind=='protect':entry['conditions']['min_team']=2
   for k in range(sz):
    cl=PREF[(ri+k*3+seq)%16];ident=make_identity(data,SCHOOLS[(ri+k+ci)%12],cl,seq+k)
    name=local_name(ident,seq*5+k,used)
    # Chapter-final examiners with conventional resolution. A cooperative
    # finale intentionally does not attach an HP-phase leader.
    if k==0 and mi==4 and not cooperative and ki_non_strict(kind,ci):
     b=boss_defs[[8,1,10,11,14,9,12,13,14,15][ci]];ident={key:b[key] for key in ('faction_id','archetype','groups','gender') if key in b}
     entry['boss']={key:copy.deepcopy(b[key]) for key in ('id','name','color','hp_factor','attack_factor','phases','set_id','set_name')}
     name=['The First Principles Tutor','The Patient Examiner','The Public Orator','The Geometry Examiner','The Observer’s Examiner','Menon Aster, the Patient Doubter','The Assembly Mediator','Thaleia’s Guest Examiner','The Synoptic Scholar','The Great Symposium Moderator'][ci]
     entry['boss']['name']=name;resist=b['resistances']
    else:resist={}
    char=dict(name=name,appearance=hint(data,ident,name,REG[scene]['description']),level=max(1,level-k//2),**ident,resistances=resist)
    entry['encounter'].append(char)
   ch['missions'].append(entry);seq+=1
  out.append(ch)
 return out
def ki_non_strict(kind,ci):return kind not in ('duel','shared_understanding') and not(kind=='arguments_completed' and ci in (0,3,5,9))
def raids(boss_defs):
 out=[]
 for j,(id,title,scene,cl,f,description,ops) in enumerate(RAID_BOSSES):
  b=next(b for b in boss_defs if b['id']=='boss_'+id);bid=b['id']; rid='raid_'+id
  neighbor=['labyrinth_of_premises','paradox_of_certainty','assembly_of_contradictions','great_examination','temple_steps','olive_grove','limits_of_knowledge','symposium_twelve_schools'][j]
  route=['school_of_questions','stoa','athenian_agora','hall_of_geometry','courtyard_of_ideas','garden_of_tranquility','coastal_observatory','great_philosophical_forum'][j]
  rank=b['rank'];lvl=b['level']; diff='hard' if j>3 else 'normal'
  mods=[['fortified','charged'],['slow_field','supply'],['reinforced','exposed_enemy'],['pressure','charged'],['fast_enemy','supply'],['fortified','drained'],['slow_field','reinforced'],['charged','exposed_enemy']]
  stages=[]
  for k,(tail,desc,bg) in enumerate([('Introductory Discussion','Present the shared fictional topic before an announced team debate.',route),('Review of Assumptions','Consider a different authored abstract example under a new condition.',neighbor),('Final Exchange',description,scene)]):
   st=dict(id=rid+'_stage_'+str(k+1),name=title+': '+tail,description=desc,background=bg,rank=rank,level=max(1,lvl-(2-k)*3),size=min(5,2+j//3),difficulty=diff,round_limit=62,recovery=0 if k==0 else .15,modifiers=mods[(j+k)%8])
   if k==2:st.update(boss_id=bid,boss_tier='street')
   stages.append(st)
  out.append(dict(id=rid,name=title,description=description,background=scene,color=REG[scene]['color'],set_name=title.removeprefix('The ').split(',')[0]+' Symposium Collection',set_id=rid+'_set',reward=125+20*j,stages=stages))
 return out
def world_rules(data):
 old=base('world_rules')
 tiers=copy.deepcopy(old['boss_tiers'])
 for row,name in zip(tiers.values(),['Open Discussion','Structured Examination','Grand Symposium']):row['label']=name
 mods={
 'reinforced':dict(name='Careful Argumentation',description='Opponents begin with 12% additional Intellectual Resilience.',stat='defense',side='B',factor=1.12),
 'fortified':dict(name='Prepared Qualification',description='Opponents start with a 10% Resolve reserve.',shield=.10,side='B'),
 'fast_enemy':dict(name='First to Speak',description='Opponents gain 15% initiative.',stat='initiative',side='B',factor=1.15),
 'pressure':dict(name='Strong Initial Argument',description='Opponents gain 10% Argument Strength.',stat='attack',side='B',factor=1.1),
 'charged':dict(name='Prepared Notes',description='Participants begin inspired for two turns.',status='inspired',side='A'),
 'drained':dict(name='A Brief Pause',description='Participants lose 1 opening action point.',ap=-1,side='A'),
 'supply':dict(name='Supportive Colleagues',description='Participants start with a 10% Resolve reserve.',shield=.10,side='A'),
 'slow_field':dict(name='Time to Reflect',description='Participants lose 10% initiative.',stat='initiative',side='A',factor=.90),
 'exposed_enemy':dict(name='An Unexamined Assumption',description='Opponents begin exposed for two turns.',status='exposed',side='B')}
 tower=copy.deepcopy(old['tower']);tower.update(set_id='ascension_reason_set',set_name='Ascension of Reason Study Set')
 tower['bands']=[['Introductory Questions','The first five discussions introduce bounded examples.',2,6,4,3,'normal','olive_grove'],
 ['Methods of Inquiry','Consider increasingly structured abstract arguments.',3,24,5,4,'normal','school_of_questions'],
 ['Public Discourse','Respond to contrasting claims before a fictional audience.',4,45,6,4,'hard','athenian_agora'],
 ['Forms of Reason','Practise the development of defined inferential examples.',5,70,6,5,'hard','hall_of_geometry'],
 ['The Examination of Doubt','Maintain a respectful position while reviewing assumptions.',6,96,7,5,'hard','paradox_of_certainty'],
 ['The Assembly of Ideas','Understand differing perspectives within finite debate rules.',6,126,6,5,'expert','symposium_hall'],
 ['Limits and Possibilities','Evaluate the boundaries of authored examples.',6,150,0,5,'expert','limits_of_knowledge'],
 ['The Ascension of Reason','Complete a finite final series of intellectual exchanges. No real waiting.',6,150,0,5,'expert','great_philosophical_forum']]
 tower['compositions']=[['logician','dialectician','mediator','teacher','mentor'],
 ['skeptic','questioner','moral_critic','epistemologist','legal_thinker'],
 ['natural_philosopher','mathematician','geometer','astronomer','empirical_observer'],
 ['rhetorician','orator','poet','analogy_master','political_philosopher'],
 ['ethicist','metaphysician','historian','archivist','contemplative','free_thinker','systematic_thinker','scholar','interdisciplinary_scholar','provocateur']]
 bounty=copy.deepcopy(old['bounty']);bounty.update(set_id='debate_challenge_set',set_name='Scholarly Exchange Collection',adjectives=['Patient','Gentle','Careful','Curious','Steady','Thoughtful','Reflective','Independent','Practical','Contemplative'],nouns=['Observer','Questioner','Teacher','Scholar','Speaker','Mentor','Companion','Traveller','Examiner','Debater'],backgrounds=list(REG)[:16],lead_classes=['teacher','mediator','dialectician','orator','skeptic','logician'])
 for v,n in zip(bounty['tiers'].values(),['Friendly Exchange','Distinguished Exchange','Advanced Examination']):
  v.update(label=n,description='Answer a voluntary, abstract intellectual exchange against an independent fictional thinker and earn bounded scholarly resources.')
 # No technical battle or weapon imagery, even in formerly combat-oriented modes.
 mats=[t['id'] for t in data.get('gear_rules',{}).get('material_definitions',[])] or MATS
 def materials(ix,n=2):return {mats[ix%len(mats)]:n,mats[(ix+1)%len(mats)]:n}
 expeditions=[]
 routes=[
 ('grove_visit','Olive Grove Study Visit','olive_grove','Join a peaceful exchange with a fictional reflective circle.'),
 ('library_notes','Library Notes','silent_library','Collect copies of original fictional study notes.'),
 ('agora_observation','Agora Observation','athenian_agora','Listen to a scheduled public discussion and collect a bounded record.'),
 ('geometry_workshop','Geometry Workshop','hall_of_geometry','Study authored pattern examples with visiting pupils.'),
 ('harbor_observation','Harbor Observation','harbor_forum','Compare fictional travel notes with invited observers.'),
 ('garden_correspondence','Garden Correspondence','garden_of_tranquility','Exchange original fictional letters with a voluntary study group.'),
 ('coastal_observation','Coastal Observation Visit','coastal_observatory','Collect invented observation records during a peaceful academic visit.'),
 ('stoa_visit','Stoa Colloquium','stoa','Attend a respectful exchange with several fictional schools.'),
 ('theatre_reception','Theatre Reading','amphitheatre','Read and discuss an original fictional poem at a scheduled gathering.'),
 ('temple_steps_discussion','Civic Discussion','temple_steps','Attend a public discussion of fictional civic examples.'),
 ('symposium_exchange','Symposium Exchange','symposium_hall','Exchange a set of original notes with varied fictional participants.'),
 ('forum_archive','Great Forum Record','great_philosophical_forum','Present the circle’s study notes and receive bounded scholarly materials.')]
 for i,(id,name,bg,desc) in enumerate(routes):
  rank=min(6,1+i//2);level=min(data['rarity'][rank-1]['max_level'],1+i*7)
  expeditions.append(dict(id=id,name=name,description=desc,background=bg,kind=id,seconds=[600,900,1200,1800,2400,3600,5400,7200,10800,14400,21600,43200][i],rank=rank,level=level,size=min(3,1+i//4),reward={'promotion':3+i*2,'training':5+i*4,'materials':materials(i,2+i//3),'tokens':{'standard':1} if i>=6 and i%2==0 else {}}))
 def reward(p,t,ix,token=None,marks=0): return {'promotion':p,'training':t,'materials':materials(ix,1+ix%3),'tokens':{token:1} if token else {},'gear_specs':[],'farm_marks':marks}
 daily=[
 [('wins','Debate resolutions reached',2),('arena','Agora resolutions reached',2),('campaign','Pursuit of Wisdom resolutions',1)],
 [('kills','Opposing positions conceded',4),('damage','Abstract argument impact',700),('healing','Composure restored',250)],
 [('uses','Philosophical abilities used',7),('loot','Scholarly instruments obtained',2),('hard','Challenging debates resolved',1)]]
 weekly=[
 [('wins','Debate resolutions reached',12),('campaign','Campaign study records completed',5),('boss','Unique philosophical challenges resolved',2)],
 [('arena','Agora resolutions reached',8),('raid','Grand Symposia completed',1),('survival','Extended debates resolved',3)],
 [('tower','Ascension of Reason resolutions',3),('kills','Opposing positions conceded',35),('uses','Scholarly abilities activated',45)]]
 def qs(groups,prefix):
  return [[dict(id=f'{prefix}_{i}_{j}',name=('Academic Assignment: ' if prefix=='daily' else 'Weekly Study: ')+label,metric=metric,target=target,label=label,reward=reward((3 if prefix=='daily' else 25)+j*2,(8 if prefix=='daily' else 35)+i*4,i+j,'standard' if j==0 else None,1 if prefix=='daily' else 3)) for j,(metric,label,target) in enumerate(row)] for i,row in enumerate(groups)]
 achievements=[]
 for i,(metric,label,target) in enumerate([
 ('roster','Your First Companion',1),('roster','A Growing Circle',10),('classes','Different Ways to Think',12),('generated','A Scholar’s Record',10),('campaign_clear','The Pursuit of Wisdom Complete',50),
 ('wins','A Hundred Shared Exchanges',100),('boss_clear','A Patient Examiner',8),('raid_clear','A Record of Great Symposia',8),('tower_floor','Ascension of Reason',40),
 ('expedition_claims','Fellow Traveller',20),('max_level','Experienced Scholar',75),('max_rank','Distinguished Thinker',6),('promotions','Intellectual Development',15),('talent_max','Philosophical Mastery',3),('gear_upgrade','The Scriptorium’s Best',10),('set_pieces','A Scholarly Collection',3)]):
  achievements.append(dict(id=f'debate_achievement_{i}',name=label,metric=metric,target=target,label=metric.replace('_',' ').capitalize() if metric not in ('wins','kills','damage','healing') else {'wins':'Resolutions','kills':'Concessions','damage':'Argument Impact','healing':'Composure Restored'}[metric],category=['Collection','Progression','Endgame'][min(2,i//5)],reward=reward(10+5*i,10+4*i,i,'elite' if i>5 else 'standard',2+i//4)))
 quests=dict(daily_groups=qs(daily,'daily'),weekly_groups=qs(weekly,'weekly'),achievements=achievements,login_rewards=[reward(i*2,8+i*2,i,'elite' if i==6 else 'standard' if i%2==0 else None,2) for i in range(7)],rotation_salt='the-grand-debate-pursuit-of-wisdom')
 challenges=copy.deepcopy(old['challenges'])
 challenges.update(limited_name='Ordinary Scholarly Examination',limited_description='Complete a bounded fictional debate with the featured limitations.',allegiance_name='Shared School Examination',allegiance_description='Include at least two individuals from the featured philosophical school.')
 challenges['daily']['reward']['materials']=materials(2,3);challenges['weekly']['reward']['materials']=materials(4,4);challenges['weekly']['limited']['size']=3
 challenges['weekly']['rotations']={
  'limited':[dict(name='Introductory Circle',description='Resolve the debate with characters of no more than four stars.',restriction={'max_rank':4}),
             dict(name='Different Methods',description='Resolve the debate without Orators.',restriction={'excluded_classes':['orator']}),
             dict(name='Mixed Study Circle',description='Use three different schools.',restriction={'min_distinct_factions':3})],
  'allegiance':[dict(name='Shared School',description='Include at least two members of the featured school.',restriction={'min_faction':2,'featured_faction':True}),
                dict(name='Bounded Symposium',description='Include the featured school and use rank five or less.',restriction={'min_faction':2,'featured_faction':True,'max_rank':5}),
                dict(name='Many Voices',description='Use at least three different schools.',restriction={'min_distinct_factions':3})]}
 relationships={'labels':{'Acquaintances':'Intellectual Companions','Friends':'Lifelong Friends','Rivals':'Respectful Opponents','Teammates':'Academic Colleagues'},
    'contexts':[{'id':i,'name':n} for i,n in [('mentor_student','Mentor and Student'),('philosophical_rivals','Philosophical Rivals'),('lifelong_friends','Lifelong Friends'),('academic_colleagues','Academic Colleagues'),('fellow_travelers','Fellow Travelers'),('intellectual_companions','Intellectual Companions'),('former_teacher','Former Teacher'),('disciples_different_schools','Disciples of Different Schools'),('co_authors','Co-Authors'),('respectful_opponents','Respectful Opponents'),('travel','Scholarly Journey Colleagues'),('mentor','Intellectual Mentoring'),('friends','Friends of the Academy'),('rivals','Academic Rivals'),('shared_lore','Shared Scholarly Notes'),('expedition','Travel Companions'),('homeland','Study Companions'),('old_treaty','Joint Study Agreement')]],
    'bonuses':{'Friends':{'defense':.025,'status_resistance':.03},'Rivals':{'accuracy':.02},'Teammates':{'initiative':.02}},'training_routes':['grove_visit','garden_correspondence']}
 crises={'enabled':True,'max_active':3,'max_stages':4,'templates':[]}
 for i,s in enumerate(list(REG)[:16]):
  r=REG[s];rank=min(5,1+i//4)
  crises['templates'].append(dict(id='discussion_'+s,name=r['name']+': A New Question',description=r['description'],stages=[
   dict(id=s+'_invitation',name='Initial Discussion',description='Hear an incompatible fictional account of an abstract example.',scenes=[s],rank=rank,level=min(data['rarity'][rank-1]['max_level'],2+i*3),size=2,difficulty='normal',round_limit=48),
   dict(id=s+'_reflection',name='Joint Reflection',description='Complete an abstract discussion while preserving participants’ dignity and independent opinions.',scenes=[s,list(REG)[(i+1)%16]],rank=rank,level=min(data['rarity'][rank-1]['max_level'],5+i*3),size=3,difficulty='normal',round_limit=48)],reward={'promotion':15+i,'training':20+i*3,'xp':120+i*12,'materials':materials(i,3),'tokens':{'standard':1}}))
 nemesis={'enabled':True,'max_rivals':8,'max_stage':5,'background':'school_of_questions','rank':1,'level':1,'stage_levels':3,'ally_count':1,'alias_prefixes':bounty['adjectives'],'alias_suffixes':bounty['nouns'],'reward':{'promotion':15,'training':20,'xp':70,'materials':materials(0,3),'tokens':{}},'portrait_hint':'Original fictional adult Greek-inspired scholar, nonviolent respectful debate, individual face and appearance unchanged. Traditional Renaissance-inspired classical oil painting; no actual historical figure or famous canvas.','story_hint':'A familiar intellectual rival returns for another peaceful discussion. The participants can revise or concede a position without personal harm; the game does not determine philosophical truth.'}
 time_states={
  'enabled':True,'states':[
   {'id':'morning_discussion','name':'Morning Discussion','mods':{'accuracy':.015},'resource_regen':{'focus':1}},
   {'id':'quiet_reading','name':'Quiet Reading','mods':{'status_accuracy':.025},'resource_regen':{'insight':1}},
   {'id':'public_exchange','name':'Public Exchange','mods':{'initiative':.02}},
   {'id':'reflective_pause','name':'Reflective Pause','mods':{'status_resistance':.025},'resource_regen':{'coherence':1}},
   {'id':'structured_review','name':'Structured Review','mods':{'status_accuracy':.025},'resource_regen':{'evidence':1}},
   {'id':'evening_symposium','name':'Evening Symposium','mods':{'status_resistance':.03},'resource_regen':{'insight':1}}],
  'scene_states':{id:([ 'morning_discussion','quiet_reading'] if i in (0,1,2,3,4,8,10) else ['structured_review','public_exchange'] if i in (5,6,7,9,11,12,14) else ['reflective_pause','evening_symposium']) for i,id in enumerate(REG)}}
 return dict(default_scene='athenian_agora',legacy_campaign_anchor=None,legacy_campaign_expansion=None,boss_tiers=tiers,raid_modifiers=mods,tower=tower,bounty=bounty,expeditions=expeditions,challenges=challenges,quests=quests,
  enabled_modes=['arena','roster','sandbox','training','campaign','survival','scenario','boss','raid','tower','bounty','daily_boss','weekly_challenge'],scene_conditions={},relationships=relationships,time_states=time_states,duels={'enabled':True,'bounty_slots':[],'weekly_slots':[]},nemesis=nemesis,crises=crises)
RULES=['focus_forum','public_discourse','quiet_reflection','structured_exchange','open_question','mutual_review','proof_session','perspective_shift']
def encounter_layers():
 result={}
 for i,(id,r) in enumerate(REG.items()):
  initial={'id':'opening_discussion','name':'Opening Discussion','description':'The discussion begins with the defined fictional condition: '+r['description'],'background':id,'stability':78,'rules':[RULES[i%8]]}
  alt=list(REG)[(i+1)%16]
  deeper={'id':'review','name':'Review of Assumptions','description':'The announced discussion format shifts to another bounded stage.','background':alt,'trigger_round':4+(i%3),'stability':65-(i%4)*4,'rules':[RULES[(i+3)%8]],'resource_delta':{'insight':1}}
  result[id]=[initial,deeper]
  if i>=16 or id in ('great_philosophical_forum','symposium_hall','hall_of_geometry','paradox_of_certainty'):
   result[id].append({'id':'final_exchange','name':'Final Exchange','description':'The leading speaker’s next announced discussion phase applies a different bounded condition.','background':id,'boss_phase':2,'stability':50,'rules':[RULES[(i+5)%8]]})
 return result
def main():
 data=load_pack()
 bs=bosses(data);wr('bosses',bs)
 wr('campaign',campaign(data,bs));wr('raids',raids(bs));wr('world_rules',world_rules(data))
 wr('fame',dict(enabled=True,label='Scholarly Reputation',maximum=10000,tiers=[dict(id=id,name=name,threshold=t,description=desc) for id,name,t,desc in [
 ('new_thinker','New Thinker',0,'An independent participant attending the first discussion.'),
 ('known_student','Known Student',100,'Several companions remember your contributions.'),
 ('trusted_colleague','Trusted Colleague',500,'The academic circle values your participation.'),
 ('experienced_scholar','Experienced Scholar',1500,'Your fictional study notes appear in the shared records.'),
 ('distinguished','Distinguished Thinker',4000,'Your contribution to discussions is recognised by many academies.'),
 ('great_colleague','Great Symposium Colleague',10000,'A respected participant who leaves room for other viewpoints.')]],points={'win':6,'participation':1,'difficulty_cap':5,'performance_cap':4,'damage_divisor':500,'healing_divisor':350,'kill_cap':2}))
 wr('encounter_layers',encounter_layers())
 (P/'.world-locales.json').write_text(json.dumps(loc,ensure_ascii=False,indent=2)+'\n')
 print('Authored',len(CHAPTERS),'chapters,',sum(len(c[-1]) for c in CHAPTERS),'missions,',len(bs),'leading speakers,',len(RAID_BOSSES),'symposia,',len(REG),'scene layer sets,',len(TOPICS),'topics')
if __name__=='__main__':main()
