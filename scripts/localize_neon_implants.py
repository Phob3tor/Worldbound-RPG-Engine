"""Offline localization fragment for authored implant content and UI."""
from pathlib import Path
import json
raw="""Cyberware|Cyberware|Cybermatériel|Ciberimplantes|Cyberware
Implants|Implantate|Implants|Implantes|Impianti
Implant inventory|Implantatlager|Inventaire des implants|Inventario de implantes|Inventario degli impianti
Body configuration|Körperkonfiguration|Configuration corporelle|Configuración corporal|Configurazione corporea
Portrait preview|Porträtvorschau|Aperçu du portrait|Vista previa del retrato|Anteprima del ritratto
Clinic acquisition|Klinikerwerb|Acquisition en clinique|Adquisición en clínica|Acquisto in clinica
Acquire implant|Implantat erwerben|Acquérir un implant|Adquirir implante|Acquisisci impianto
Augmentation Capacity|Augmentierungskapazität|Capacité d'augmentation|Capacidad de aumento|Capacità di potenziamento
Power consumption|Energieverbrauch|Consommation d'énergie|Consumo de energía|Consumo energetico
Heat generation|Wärmeentwicklung|Production de chaleur|Generación de calor|Generazione di calore
Granted abilities|Gewährte Fähigkeiten|Compétences conférées|Habilidades concedidas|Abilità conferite
Active tag synergies|Aktive Tag-Synergien|Synergies actives|Sinergias activas|Sinergie attive
Modified class abilities|Veränderte Klassenfähigkeiten|Compétences de classe modifiées|Habilidades de clase modificadas|Abilità di classe modificate
Current body form|Aktuelle Körperform|Forme corporelle actuelle|Forma corporal actual|Forma corporea attuale
Original body form|Ursprüngliche Körperform|Forme corporelle d'origine|Forma corporal original|Forma corporea originale
Compatible body forms|Kompatible Körperformen|Formes corporelles compatibles|Formas corporales compatibles|Forme corporee compatibili
Base bonus|Basisbonus|Bonus de base|Bonificación básica|Bonus di base
Drawback|Nachteil|Inconvénient|Desventaja|Svantaggio
Empty slot|Leerer Slot|Emplacement vide|Ranura vacía|Slot vuoto
Compare build|Build vergleichen|Comparer la configuration|Comparar configuración|Confronta configurazione
Apply implants|Implantate einsetzen|Appliquer les implants|Aplicar implantes|Applica impianti
Reset preview|Vorschau zurücksetzen|Réinitialiser l'aperçu|Restablecer vista previa|Ripristina anteprima
Installation preview|Installationsvorschau|Aperçu de l'installation|Vista previa de instalación|Anteprima di installazione
Implant presets|Implantatvorlagen|Préréglages d'implants|Preajustes de implantes|Configurazioni impianti
Organic development|Organische Entwicklung|Développement organique|Desarrollo orgánico|Sviluppo organico
Reset organic development|Organische Entwicklung zurücksetzen|Réinitialiser le développement organique|Restablecer desarrollo orgánico|Reimposta sviluppo organico
Current portrait|Aktuelles Porträt|Portrait actuel|Retrato actual|Ritratto attuale
Candidate portrait|Porträtentwurf|Portrait candidat|Retrato candidato|Ritratto candidato
Prompt preview|Promptvorschau|Aperçu de l'invite|Vista previa de instrucción|Anteprima del prompt
Generate portrait candidate|Porträtentwurf generieren|Générer un portrait candidat|Generar retrato candidato|Genera ritratto candidato
Accept candidate|Entwurf übernehmen|Accepter le candidat|Aceptar candidato|Accetta candidato
Current portrait is kept unless you accept a candidate.|Das aktuelle Porträt bleibt bis zur Übernahme des Entwurfs erhalten.|Le portrait actuel reste inchangé tant que vous n'acceptez pas un candidat.|El retrato actual se conserva hasta aceptar un candidato.|Il ritratto attuale resta finché non accetti un candidato.
Free in sandbox|Im Sandboxmodus kostenlos|Gratuit en bac à sable|Gratis en modo libre|Gratis in sandbox
Cost: 3 cyberware materials and 2 TP|Kosten: 3 Cyberware-Materialien und 2 TP|Coût : 3 matériaux cyber et 2 PT|Coste: 3 materiales cibernéticos y 2 PE|Costo: 3 materiali cyber e 2 PT
Installation and removal are free. Upgrade and maintenance costs are charged only in progression mode.|Ein- und Ausbau sind kostenlos. Verbesserung und Wartung kosten nur im Fortschrittsmodus Ressourcen.|L'installation et le retrait sont gratuits. Les améliorations et l'entretien ne coûtent qu'en mode progression.|Instalar y retirar es gratis. Las mejoras y el mantenimiento cuestan solo en modo progresión.|Installazione e rimozione gratuite. Migliorie e manutenzione costano solo in modalità progressione.
Fictional component builds. Permanent augmentation capacity is separate from temporary combat power, heat and neural load.|Fiktive Komponenten-Builds. Permanente Augmentierungskapazität ist getrennt von Kampfenergie, Hitze und neuronaler Last.|Configurations de composants fictifs. Capacité permanente distincte de l'énergie, chaleur et charge neurale du combat.|Configuraciones de componentes ficticios. La capacidad permanente es distinta de energía, calor y carga neural del combate.|Configurazioni di componenti fittizi. Capacità permanente distinta da energia, calore e carico neurale di combattimento.
Only actual visible installed components are shown. Internal implants remain concealed. Face consistency cannot be guaranteed without a reference workflow.|Nur tatsächlich installierte sichtbare Komponenten erscheinen. Interne Implantate bleiben verborgen. Ohne Referenzworkflow ist Gesichtskonsistenz nicht garantiert.|Seuls les composants visibles installés apparaissent. Les implants internes restent cachés. La cohérence du visage n'est pas garantie sans référence.|Solo se muestran componentes visibles instalados. Los implantes internos quedan ocultos. Sin referencia no se garantiza la coherencia facial.|Appaiono solo componenti visibili installati. Gli impianti interni restano nascosti. La coerenza del viso non è garantita senza riferimento.
Organic specialists can train without installing cyberware. Extensive synthetic builds reduce the crossover bonus.|Organische Spezialisten trainieren ohne Cyberware. Umfangreiche synthetische Builds reduzieren den Überschneidungsbonus.|Les spécialistes organiques s'entraînent sans implants. Les configurations très synthétiques réduisent le bonus combiné.|Los especialistas orgánicos entrenan sin implantes. Las configuraciones muy sintéticas reducen la bonificación combinada.|Gli specialisti organici si allenano senza impianti. Le configurazioni molto sintetiche riducono il bonus combinato.
Sell this implant permanently?|Dieses Implantat endgültig verkaufen?|Vendre définitivement cet implant ?|¿Vender este implante definitivamente?|Vendere definitivamente questo impianto?
Incompatible body slot or form|Inkompatibler Körperslot oder Körperform|Emplacement ou forme incompatible|Ranura o forma corporal incompatible|Slot o forma corporea incompatibile
Augmentation capacity exceeded|Augmentierungskapazität überschritten|Capacité d'augmentation dépassée|Capacidad de aumento superada|Capacità di potenziamento superata
Implant is archived or installed on another character|Implantat archiviert oder anderweitig installiert|Implant archivé ou installé sur un autre personnage|Implante archivado o instalado en otro personaje|Impianto archiviato o installato su un altro personaggio
Locked installed implant|Gesperrtes installiertes Implantat|Implant installé verrouillé|Implante instalado bloqueado|Impianto installato bloccato
Brain|Gehirn|Cerveau|Cerebro|Cervello
Left Eye|Linkes Auge|Œil gauche|Ojo izquierdo|Occhio sinistro
Right Eye|Rechtes Auge|Œil droit|Ojo derecho|Occhio destro
Ears|Ohren|Oreilles|Oídos|Orecchie
Nervous System|Nervensystem|Système nerveux|Sistema nervioso|Sistema nervoso
Spine|Wirbelsäule|Colonne vertébrale|Columna vertebral|Colonna vertebrale
Heart|Herz|Cœur|Corazón|Cuore
Lungs|Lunge|Poumons|Pulmones|Polmoni
Skin|Haut|Peau|Piel|Pelle
Skeleton|Skelett|Squelette|Esqueleto|Scheletro
Left Arm|Linker Arm|Bras gauche|Brazo izquierdo|Braccio sinistro
Right Arm|Rechter Arm|Bras droit|Brazo derecho|Braccio destro
Left Leg|Linkes Bein|Jambe gauche|Pierna izquierda|Gamba sinistra
Right Leg|Rechtes Bein|Jambe droite|Pierna derecha|Gamba destra
Internal Power System|Internes Energiesystem|Système énergétique interne|Sistema energético interno|Sistema energetico interno
Auxiliary Interface|Zusatzschnittstelle|Interface auxiliaire|Interfaz auxiliar|Interfaccia ausiliaria
Core Logic|Kernlogik|Logique centrale|Lógica central|Logica centrale
Optical Array|Optische Matrix|Réseau optique|Matriz óptica|Matrice ottica
Sensor Array|Sensormatrix|Réseau de capteurs|Matriz de sensores|Matrice sensori
Chassis|Chassis|Châssis|Chasis|Telaio
Manipulator A|Manipulator A|Manipulateur A|Manipulador A|Manipolatore A
Manipulator B|Manipulator B|Manipulateur B|Manipulador B|Manipolatore B
Locomotion A|Fortbewegung A|Locomotion A|Locomoción A|Locomozione A
Locomotion B|Fortbewegung B|Locomotion B|Locomoción B|Locomozione B
Power Core|Energiekern|Noyau énergétique|Núcleo energético|Nucleo energetico
Thermal Core|Thermalkern|Noyau thermique|Núcleo térmico|Nucleo termico
Interface Bus|Schnittstellenbus|Bus d'interface|Bus de interfaz|Bus di interfaccia
Memory Bank|Speicherbank|Banque mémoire|Banco de memoria|Banco memoria
Logic Core|Logikkern|Noyau logique|Núcleo lógico|Nucleo logico
Signal Anchor|Signalanker|Ancrage de signal|Ancla de señal|Ancora di segnale
Identity Matrix|Identitätsmatrix|Matrice d'identité|Matriz de identidad|Matrice identità
Virtual Sensor|Virtueller Sensor|Capteur virtuel|Sensor virtual|Sensore virtuale
Virtual Shell|Virtuelle Hülle|Enveloppe virtuelle|Carcasa virtual|Involucro virtuale
Optical Implants|Optische Implantate|Implants optiques|Implantes ópticos|Impianti ottici
Neural Processors|Neuronale Prozessoren|Processeurs neuronaux|Procesadores neuronales|Processori neurali
Cybernetic Limbs|Kybernetische Gliedmaßen|Membres cybernétiques|Extremidades cibernéticas|Arti cibernetici
Synthetic Organs|Synthetische Organe|Organes synthétiques|Órganos sintéticos|Organi sintetici
Subdermal Systems|Subdermale Systeme|Systèmes sous-cutanés|Sistemas subdérmicos|Sistemi sottocutanei
Structural Reinforcements|Strukturverstärkungen|Renforts structurels|Refuerzos estructurales|Rinforzi strutturali
Power Modules|Energiemodule|Modules énergétiques|Módulos de energía|Moduli energetici
Cooling Systems|Kühlsysteme|Systèmes de refroidissement|Sistemas de refrigeración|Sistemi di raffreddamento
Signal Interfaces|Signalschnittstellen|Interfaces de signal|Interfaces de señal|Interfacce di segnale
Sensor Packages|Sensorpakete|Ensembles de capteurs|Paquetes de sensores|Pacchetti sensori
Biomechanical Components|Biomechanische Komponenten|Composants biomécaniques|Componentes biomecánicos|Componenti biomeccanici
Bioengineered Enhancements|Biotechnologische Verbesserungen|Améliorations bio-ingénieriques|Mejoras biotecnológicas|Miglioramenti bioingegnerizzati
Auxiliary Processors|Zusatzprozessoren|Processeurs auxiliaires|Procesadores auxiliares|Processori ausiliari
Digital Memory Modules|Digitale Speichermodule|Modules mémoire numériques|Módulos de memoria digital|Moduli memoria digitali
Enhanced Targeting|Verbesserte Zielerfassung|Ciblage amélioré|Puntería mejorada|Puntamento migliorato
Accelerated Response|Beschleunigte Reaktion|Réponse accélérée|Respuesta acelerada|Risposta accelerata
Chrome Impact|Chromimpuls|Impact chromé|Impacto cromado|Impatto cromato
Emergency Circulation|Notfallzirkulation|Circulation d'urgence|Circulación de emergencia|Circolazione d'emergenza
Reactive Protection|Reaktiver Schutz|Protection réactive|Protección reactiva|Protezione reattiva
Stabilizing Frame|Stabilisierender Rahmen|Structure stabilisatrice|Estructura estabilizadora|Telaio stabilizzante
Energy Surge|Energieschub|Afflux énergétique|Impulso energético|Impulso energetico
Emergency Heat Release|Notfallwärmeabgabe|Dissipation thermique d'urgence|Disipación térmica de emergencia|Rilascio termico d'emergenza
Digital Shield|Digitaler Schild|Bouclier numérique|Escudo digital|Scudo digitale
Panoramic Insight|Panoramischer Überblick|Vision panoramique|Visión panorámica|Visione panoramica
Adaptive Motion|Adaptive Bewegung|Mouvement adaptatif|Movimiento adaptativo|Movimento adattivo
Restorative Adaptation|Regenerative Anpassung|Adaptation réparatrice|Adaptación reparadora|Adattamento rigenerante
Flow Synchronization|Flusssynchronisierung|Synchronisation de flux|Sincronización de flujo|Sincronizzazione del flusso
Recall Echo|Erinnerungsecho|Écho mémoriel|Eco de recuerdo|Eco di memoria
Reflex Training|Reflextraining|Entraînement des réflexes|Entrenamiento de reflejos|Allenamento dei riflessi
Advanced Conditioning|Fortgeschrittene Konditionierung|Conditionnement avancé|Acondicionamiento avanzado|Condizionamento avanzato
Biological Adaptation|Biologische Anpassung|Adaptation biologique|Adaptación biológica|Adattamento biologico
Natural Resistance|Natürliche Resistenz|Résistance naturelle|Resistencia natural|Resistenza naturale
Mental Discipline|Mentale Disziplin|Discipline mentale|Disciplina mental|Disciplina mentale
Enhanced Recovery|Verbesserte Erholung|Récupération améliorée|Recuperación mejorada|Recupero migliorato
Tactical Experience|Taktische Erfahrung|Expérience tactique|Experiencia táctica|Esperienza tattica
Organic Specialization|Organische Spezialisierung|Spécialisation organique|Especialización orgánica|Specializzazione organica
Precision|Präzision|Précision|Precisión|Precisione
Efficiency|Effizienz|Efficacité|Eficiencia|Efficienza
Speed|Geschwindigkeit|Vitesse|Velocidad|Velocità
Defense|Verteidigung|Défense|Defensa|Difesa
Signal|Signal|Signal|Señal|Segnale
Thermal Management|Thermomanagement|Gestion thermique|Gestión térmica|Gestione termica
Biomechanical|Biomechanisch|Biomécanique|Biomecánico|Biomeccanico
Synthetic|Synthetisch|Synthétique|Sintético|Sintetico
Neural|Neuronal|Neural|Neural|Neurale
Organic Compatibility|Organische Kompatibilität|Compatibilité organique|Compatibilidad orgánica|Compatibilità organica
Power Supply|Energieversorgung|Alimentation énergétique|Suministro energético|Alimentazione energetica
Heat Headroom|Thermische Reserve|Marge thermique|Margen térmico|Margine termico
Neural Headroom|Neuronale Reserve|Marge neurale|Margen neural|Margine neurale
Clinic category|Klinikkategorie|Catégorie clinique|Categoría de clínica|Categoria clinica
Round Heal|Rundenerholung|Récupération par tour|Recuperación por ronda|Recupero per turno
Opening Shield|Eröffnungsschild|Bouclier initial|Escudo inicial|Scudo iniziale"""
out={lang:{} for lang in ('de','fr','es','it')}
for line in raw.splitlines():
    key,*v=line.split('|')
    for lang,val in zip(out,v):out[lang][key]=val
Path('scripts/neon-implants-locales.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
