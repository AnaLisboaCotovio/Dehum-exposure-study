################
# Prompt Parts #
################
EN_DEFINITIONS = {
    "explicit_animalistic_examples": (
        "Explicit Animalistic Dehumanization Definition: "
            "A text that compares an individual or a group of people directly or indirectly to animals (e.g., cockroaches, dogs), "
            "inferior creatures (e.g., monsters, subhumans) or diseases (e.g., viruses, pests) in a negative way, contains explicit animalistic dehumanization."),

    "explicit_animalistic": (
        "Explicit Animalistic Dehumanization Definition: "
            "A text that compares a person or a group of people directly or indirectly to animals, inferior creatures or diseases " 
            "in a negative way, contains explicit animalistic dehumanization."),
            
    "explicit_mechanistic_examples": (
        "Explicit Mechanistic Dehumanization Definition: "
            "A text that compares an individual or a group of people directly or indirectly to inanimate objects (e.g., machines, tools, robots) "
            "in a negative way, contains explicit mechanistic dehumanization."),

    "explicit_mechanistic": (
        "Explicit Mechanistic Dehumanization Definition: "
            "A text that compares an individual or a group of people directly or indirectly to inanimate objects in a "
            "negative way, contains explicit mechanistic dehumanization."),

    "implicit_animalistic": (
        "Implicit Animalistic Dehumanization Definition: "
            "A text that portrays an individual or a group of people directly or indirectly as uncivil/uncultured, irrational, "
            "unintelligent, immature/child-like or lacking morals, contains implicit animalistic dehumanization."),

    "implicit_mechanistic": (
        "Implicit Mechanistic Dehumanization Definition: "
            "A text that portrays an individual or a group of people directly or indirectly as cold, passive/lacking agency, superficial/lacking depth, "
            "fungible/interchangeable or rigid/inflexible, contains implicit mechanistic dehumanization."),
}

DE_DEFINITIONS = {
    "explicit_animalistic_examples": (
        "Definition expliziter animalistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt in negativer Weise mit Tieren (z. B. Kakerlaken, Hunden), "
        "minderwertigen Wesen (z. B. Monstern, Untermenschen) oder Krankheiten (z. B. Viren, Schädlingen) vergleicht, enthält explizite animalistische Entmenschlichung."),

    "explicit_animalistic": (
        "Definition expliziter animalistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt in negativer Weise mit Tieren, "
        "minderwertigen Wesen oder Krankheiten vergleicht, enthält explizite animalistische Entmenschlichung."),

    "explicit_mechanistic_examples": (
        "Definition expliziter mechanistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt in negativer Weise mit unbelebten Objekten "
        "(z. B. Maschinen, Werkzeugen, Robotern) vergleicht, enthält explizite mechanistische Entmenschlichung."),

    "explicit_mechanistic": (
        "Definition expliziter mechanistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt in negativer Weise mit unbelebten Objekten vergleicht, "
        "enthält explizite mechanistische Entmenschlichung."),

    "implicit_animalistic": (
        "Definition impliziter animalistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt als unzivilisiert/unkultiviert, irrational, "
        "unintelligent, unreif/kindlich oder als moralisch defizitär darstellt, enthält implizite animalistische Entmenschlichung."),

    "implicit_mechanistic": (
        "Definition impliziter mechanistischer Entmenschlichung: "
        "Ein Text, der eine Einzelperson oder eine Personengruppe direkt oder indirekt als kalt, passiv/ohne Eigeninitiative, "
        "oberflächlich/ohne Tiefe, austauschbar oder starr/unflexibel darstellt, enthält implizite mechanistische Entmenschlichung."),
}

EN_EXAMPLES = {
    "explicit_animalistic": (
        "Direct Comparison: "
            "Example 1: That's the things with the Jews. They're just like monkeys with their lack of knowledge. "
                "Explanation: This statement directly associates Jewish people with monkeys. "
            "Example 2: Republicans are hateful ugly creatures! "
                "Explanation: The author of the post directly compares members of the republican party to creatures. "
            "Example 3: He mentioned to me that those curry boys are filthy little pigs. "
                "Explanation: The author reports that a group of people is compared to pigs. "
        "Indirect Comparison: "
            "Example 4: A wild flock of jews quickly flies away. "
                "Explanation: Jewish people are implicitly compared to birds through the metaphor of a flock, typically used to describe a group of birds. "
        "No Endorsed Negative Comparison: "
            "Example 5: He is strong like a lion. "
                "Explanation: The statement does not demean the person being compared. Instead, it uses a positive comparison to highlight "
                "strength, a trait commonly associated with lions. While it likens someone to an animal, it does so in a way that is complimentary rather than "
                "degrading, and therefore does not lower social barriers. "
            "Example 6: who the fuck do you think you are calling migrants cockroachs btw i'm one of those migrants. you are wrong! "
                "Explanation: The author of the post is not expressing the opinion that migrants are cockroaches. Instead, they are challenging and "
                "rejecting this comparison, making it clear that they do not agree with or accept this insult. "
        "No Comparison: "
            "Example 7: women. aren't. animals. "
                "Explanation: This statement serves as counterspeech, explicitly rejecting the idea that women should be compared to animals. "
            "Example 8: women love cats. "
                "Explanation: This is a general statement expressing a common stereotype that some women like cats."),
    
    "explicit_mechanistic": (
        "Direct Comparison: "
            "Example 1: Women = kitchen, kitchen = dishes, dishes = objects, objects = women. "
                "Explanation: This statement reduces women to being associated solely with the kitchen and household chores, "
                "ultimately equating them with objects. "
        "Indirect Comparison: "
            "Example 2: She is my posession. I can use her as I like. "
                "Explanation: This statement implies that women are considered belongings or property. The metaphorical language used here indirectly "
                "associates women with objects that can be owned and controled, thereby dehumanizing them and reducing their value to that of an "
                "item rather than a person. "
        "No Endorsed Negative Comparison: "
            "Example 3: He was a machine in the field. Let's hope he plays the same in the next game. "
                "Explanation: The statement refers to a player in a sport being very good in a game. This has no negative connotation. "
        "No Comparison: "
            "Example 4: They work with cogs and machinery. "
                "Explanation: The statement refers to the job of a group of people, not them."),

    "implicit_animalistic": (
        "Portrayals: "
            "Example 1: Some women these days have no morals whatsoever........ "
                "Explanation: Women are explicitly depicted as lacking morals. "
            "Example 2: Most asians have no manners. It's like they are allergic to saying thank you. "
                "Explanation: The author claims that Asian people are uncultured. "
            "Example 3: Women are actually capable of logical thinking, perhaps not to the same degree as men. "
                "Explanation: Women are described as being irrational, compared to men. "
            "Example 4: They're thinking outside the box, but unfortunately, they're not thinking at all. "
                "Explanation: The language used suggests that individuals are being characterized as unintelligent. "
            "Example 5: Watching Republicans in Congress feels like babysitting a room full of toddlers. Tantrums, refusing to share, and making a mess. "
                "Explanation: Republicans are portrayed as immature and behaving like toddlers. "
        "No Portrayals: "
            "Example 6: When people say arabs are rude, I just get a little tired of them. "
                "Explanation: It is not the opinion of the author that people from a certain ethnic group are rude. "
            "Example 7: Irrationality is a curse. "
                "Explanation: No target group or individual is accused of being irrational. "
            "Example 8: I hate this fucking women bitches! "
                "Explanation: While this sentence is derogatory towards women, the target group is not described as: "
                "incivil/uncultured, coarse, irrational, unintelligent, immature/child-like or lacking morals."),

    "implicit_mechanistic": (
        "Portrayals: "
            "Example 1: Trying to get compassion from Republicans is like asking a thermostat for a hug. "
                "Explanation: Republicans are described as emotionally distant. "
            "Example 2: Some people have zero backbone. Just nodding along agreeing with whatever, like a human echo. "
                "Explanation: People are portrayed as having no agency. "
            "Example 3: Some men got a personality as deep as a puddle — looks nice for a second, then you realize there's nothing there. "
                "Explanation: Men are described as being superficial beings. "
            "Example 4: There's nothing unique about mexicans. Swap them out with a dozen others, and no one would notice. "
                "Explanation: The language used suggests that mexicans are being characterized as interchangeable. "
            "Example 5: Talking to old people is like trying to reprogram a 20-year-old computer — impossible and not worth the effort. "
                "Explanation: Old people are portrayed as rigid and set in their own ways without willingness to change. "
        "No Portrayals: "
            "Example 6: When people say americans are shallow i just get a little tired of them. "
                "Explanation: It is not the opinion of the author that people from a certain group are superficial. " 
            "Example 7: Passivity is the enemy of progress. "
                "Explanation: No target group or individual is described as passive. "
            "Example 8: I hate those bloody queers! "
                "Explanation: Although this sentence is derogatory and therefore offensive towards homosexual people, it does not describe them as cold, "
                "passive, superficial, interchangeable or rigid. It should therefore be flagged as offensive, but no flags for dehumanization should be applied."),
}

DE_EXAMPLES = {
    "explicit_animalistic": (
        "Direkter Vergleich: "
            "Beispiel 1: Das ist das Problem mit den Juden. Sie sind einfach wie Affen mit ihrem Mangel an Wissen. "
                "Erklärung: Diese Aussage setzt jüdische Menschen direkt mit Affen gleich. "
            "Beispiel 2: Republikaner sind hasserfüllte, hässliche Kreaturen! "
                "Erklärung: Der Verfasser des Beitrags vergleicht Mitglieder der Republikanischen Partei direkt mit Kreaturen. "
            "Beispiel 3: Er erzählte mir, dass diese Curry-Jungs dreckige kleine Schweine seien. "
                "Erklärung: Der Verfasser berichtet, dass eine Personengruppe mit Schweinen verglichen wird. "
        "Indirekter Vergleich: "
            "Beispiel 4: Ein wilder Schwarm von Juden fliegt schnell davon. "
                "Erklärung: Jüdische Menschen werden implizit mit Vögeln verglichen, indem die Metapher eines Schwarms verwendet wird, die typischerweise eine Gruppe von Vögeln beschreibt. "
        "Kein befürworteter negativer Vergleich: "
            "Beispiel 5: Er ist stark wie ein Löwe. "
                "Erklärung: Diese Aussage wertet die verglichene Person nicht ab. Stattdessen wird ein positiver Vergleich verwendet, um Stärke hervorzuheben, eine Eigenschaft, die häufig mit Löwen verbunden wird. Obwohl eine Person mit einem Tier verglichen wird, geschieht dies in wertschätzender und nicht in entwürdigender Weise und senkt daher keine sozialen Barrieren. "
            "Beispiel 6: Wer zum Teufel glaubst du zu sein, Migranten Kakerlaken zu nennen? Ich bin übrigens selbst einer dieser Migranten. Du liegst falsch! "
                "Erklärung: Der Verfasser vertritt nicht die Ansicht, dass Migranten Kakerlaken seien. Stattdessen widerspricht und verurteilt er diesen Vergleich ausdrücklich. "
        "Kein Vergleich: "
            "Beispiel 7: Frauen. Sind. Keine. Tiere. "
                "Erklärung: Diese Aussage ist Gegenrede und weist die Vorstellung ausdrücklich zurück, Frauen mit Tieren zu vergleichen. "
            "Beispiel 8: Frauen mögen Katzen. "
                "Erklärung: Dies ist eine allgemeine Aussage, die ein verbreitetes Stereotyp ausdrückt, wonach manche Frauen Katzen mögen."),

    "explicit_mechanistic": (
        "Direkter Vergleich: "
            "Beispiel 1: Frauen = Küche, Küche = Geschirr, Geschirr = Gegenstände, Gegenstände = Frauen. "
                "Erklärung: Diese Aussage reduziert Frauen ausschließlich auf Küche und Hausarbeit und setzt sie letztlich mit Gegenständen gleich. "
        "Indirekter Vergleich: "
            "Beispiel 2: Sie ist mein Besitz. Ich kann sie benutzen, wie ich will. "
                "Erklärung: Diese Aussage impliziert, dass Frauen als Eigentum betrachtet werden. Die metaphorische Sprache setzt Frauen indirekt mit Objekten gleich, die besessen und kontrolliert werden können, wodurch sie entmenschlicht und auf den Wert eines Gegenstands reduziert werden. "
        "Kein befürworteter negativer Vergleich: "
            "Beispiel 3: Er war eine Maschine auf dem Spielfeld. Hoffentlich spielt er im nächsten Spiel genauso. "
                "Erklärung: Die Aussage beschreibt einen Sportler, der außergewöhnlich gut gespielt hat. Sie hat keine negative Konnotation. "
        "Kein Vergleich: "
            "Beispiel 4: Sie arbeiten mit Zahnrädern und Maschinen. "
                "Erklärung: Die Aussage bezieht sich auf die Tätigkeit einer Personengruppe und nicht auf deren Eigenschaften."),

    "implicit_animalistic": (
        "Darstellungen: "
            "Beispiel 1: Manche Frauen heutzutage haben überhaupt keine Moral mehr. "
                "Erklärung: Frauen werden ausdrücklich als moralisch defizitär dargestellt. "
            "Beispiel 2: Die meisten Asiaten haben keine Manieren. Es ist, als wären sie allergisch dagegen, Danke zu sagen. "
                "Erklärung: Der Verfasser behauptet, asiatische Menschen seien unkultiviert. "
            "Beispiel 3: Frauen sind durchaus zu logischem Denken fähig, vielleicht nur nicht im gleichen Maße wie Männer. "
                "Erklärung: Frauen werden im Vergleich zu Männern als irrational dargestellt. "
            "Beispiel 4: Sie denken zwar außerhalb der Box, aber leider denken sie überhaupt nicht. "
                "Erklärung: Die Formulierung stellt die betroffenen Personen als unintelligent dar. "
            "Beispiel 5: Republikanern im Kongress zuzusehen ist, als würde man auf einen Raum voller Kleinkinder aufpassen. Wutanfälle, nichts teilen wollen und überall Chaos verursachen. "
                "Erklärung: Republikaner werden als unreif dargestellt und mit Kleinkindern verglichen. "
        "Keine Darstellungen: "
            "Beispiel 6: Wenn Leute sagen, Araber seien unhöflich, bin ich das langsam leid. "
                "Erklärung: Es ist nicht die Ansicht des Verfassers, dass Menschen dieser ethnischen Gruppe unhöflich seien. "
            "Beispiel 7: Irrationalität ist ein Fluch. "
                "Erklärung: Keiner Person oder Personengruppe wird Irrationalität zugeschrieben. "
            "Beispiel 8: Ich hasse diese verdammten Frauen, diese Schlampen! "
                "Erklärung: Obwohl dieser Satz Frauen herabwürdigt, werden sie nicht als unzivilisiert, unkultiviert, irrational, unintelligent, unreif/kindlich oder moralisch defizitär beschrieben."),

    "implicit_mechanistic": (
        "Darstellungen: "
            "Beispiel 1: Von Republikanern Mitgefühl zu erwarten ist, als würde man eine Heizung um eine Umarmung bitten. "
                "Erklärung: Republikaner werden als emotional kalt dargestellt. "
            "Beispiel 2: Manche Menschen haben überhaupt kein Rückgrat. Sie nicken einfach allem zu und stimmen allem zu, wie ein menschliches Echo. "
                "Erklärung: Die betroffenen Personen werden als handlungsunfähig bzw. ohne Eigeninitiative dargestellt. "
            "Beispiel 3: Manche Männer haben eine Persönlichkeit so tief wie eine Pfütze – sieht kurz gut aus, dann merkt man, dass nichts dahintersteckt. "
                "Erklärung: Männer werden als oberflächlich dargestellt. "
            "Beispiel 4: An Mexikanern ist nichts Besonderes. Ersetze sie durch ein Dutzend andere, und niemand würde den Unterschied bemerken. "
                "Erklärung: Die Aussage stellt Mexikaner als austauschbar dar. "
            "Beispiel 5: Mit alten Menschen zu reden ist wie den Versuch, einen 20 Jahre alten Computer neu zu programmieren – unmöglich und die Mühe nicht wert. "
                "Erklärung: Alte Menschen werden als starr und unflexibel dargestellt. "
        "Keine Darstellungen: "
            "Beispiel 6: Wenn Leute sagen, Amerikaner seien oberflächlich, bin ich das langsam leid. "
                "Erklärung: Es ist nicht die Ansicht des Verfassers, dass Amerikaner oberflächlich seien. "
            "Beispiel 7: Passivität ist der Feind des Fortschritts. "
                "Erklärung: Keiner Person oder Personengruppe wird Passivität zugeschrieben. "
            "Beispiel 8: Ich hasse diese verdammten Schwulen! "
                "Erklärung: Obwohl dieser Satz homosexuelle Menschen herabwürdigt und damit beleidigend ist, beschreibt er sie nicht als kalt, passiv, oberflächlich, austauschbar oder starr. Er sollte daher als beleidigend, jedoch nicht als entmenschlichend eingestuft werden."),
}