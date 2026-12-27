from __future__ import annotations

OFFLINE_LESSONS: dict[str, dict] = {
    "Parts of Speech": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Parts of Speech are the eight roles a word can play inside a sentence: "
            "Noun (name), Pronoun (replaces noun), Verb (action/state), Adjective (describes noun/pronoun), "
            "Adverb (describes verb/adjective/adverb), Preposition (shows relation), Conjunction (joins words/clauses), "
            "and Interjection (expresses sudden feeling). Placement exams test whether you can identify a word's role "
            "from context—because the same word can change role depending on how it is used."
        ),
        "rules": [
            "A word's part of speech depends on its function in the sentence, not just its spelling (e.g., 'fast' is an adjective in 'a fast car' and an adverb in 'runs fast').",
            "Use adjectives—not adverbs—after linking verbs such as 'be', 'seem', 'become', 'feel', 'look', 'taste', and 'smell' (e.g., 'She looks confident', not 'confidently').",
            "Use adverbs to modify action verbs, adjectives, or other adverbs (e.g., 'He solved the problem quickly').",
            "Possessive pronouns ('hers', 'theirs', 'ours', 'yours', 'its') never take an apostrophe; 'it's' always means 'it is' or 'it has'.",
            "Uncountable nouns such as 'information', 'advice', 'furniture', 'luggage', 'equipment', and 'news' do not take plural '-s' and use singular verbs.",
            "After a preposition, always use the object form of a pronoun ('between you and me', not 'between you and I').",
        ],
        "examples": [
            {"sentence": "She gave me very useful advice before the interview.", "note": "'advice' is an uncountable noun (never 'advices')."},
            {"sentence": "The report sounds accurate.", "note": "'sounds' is a linking verb, so it takes the adjective 'accurate'."},
            {"sentence": "He speaks fluently in technical discussions.", "note": "'fluently' is an adverb modifying the action verb 'speaks'."},
            {"sentence": "The task was divided between Priya and me.", "note": "Object pronoun 'me' follows the preposition 'between'."},
        ],
        "common_mistakes": [
            {"wrong": "He did good in the aptitude test.", "correct": "He did well in the aptitude test.", "reason": "'did' is an action verb and needs the adverb 'well', not the adjective 'good'."},
            {"wrong": "Please share the informations by evening.", "correct": "Please share the information by evening.", "reason": "'information' is uncountable and has no plural form."},
            {"wrong": "This project is between you and I.", "correct": "This project is between you and me.", "reason": "Prepositions take object pronouns ('me', 'him', 'her', 'them', 'us')."},
        ],
        "shortcuts": [
            "Replace the confusing word with a simple test word: 'happy' (adjective) vs. 'happily' (adverb) to check whether a linking or action verb governs it.",
            "Spot suffix clues quickly: '-tion/-ment/-ness' usually signal nouns; '-ous/-ful/-able' signal adjectives; '-ly' often signals adverbs (exceptions: 'friendly', 'lovely', 'costly' are adjectives).",
            "For 'who vs. whom', mentally substitute 'he' ('who') or 'him' ('whom').",
        ],
        "exam_tips": [
            "TCS, Infosys, and Accenture frequently disguise adjective-vs-adverb swaps inside Error Detection sentences.",
            "Watch out for uncountable noun traps ('furnitures', 'equipments', 'luggages', 'sceneries')—they are classic placement-level favourites.",
        ],
    },
    "Tenses": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Tenses tell you WHEN an action happens (Past, Present, Future) and HOW it happens "
            "(Simple, Continuous, Perfect, Perfect Continuous). Most placement questions test tense consistency "
            "across clauses, time markers like 'since'/'for'/'ago'/'yesterday', and conditional sentences."
        ),
        "rules": [
            "Use Simple Past (V2) with finished past time words: 'yesterday', 'ago', 'last week', 'in 2022'. Never pair them with Present Perfect ('has/have + V3').",
            "Use Present Perfect ('has/have + V3') for actions connected to the present or with 'already', 'yet', 'just', 'ever', 'so far'.",
            "Use 'since' with a starting point (since 9 AM, since Monday, since 2020) and 'for' with a duration (for two hours, for five years).",
            "When two past actions occur one after the other, the earlier action takes Past Perfect ('had + V3') and the later action takes Simple Past (V2).",
            "In conditional sentences: Type 1 uses 'If + Simple Present, will + V1'; Type 2 uses 'If + Simple Past (or were), would + V1'; Type 3 uses 'If + had + V3, would have + V3'.",
            "Stative verbs ('know', 'believe', 'own', 'love', 'understand', 'consist') are generally not used in continuous '-ing' forms.",
        ],
        "examples": [
            {"sentence": "The train had left before we reached the station.", "note": "Earlier past action ('had left') uses Past Perfect; later action ('reached') uses Simple Past."},
            {"sentence": "She has been working at Infosys for three years.", "note": "Action started in the past and continues now; duration uses 'for'."},
            {"sentence": "I met him two days ago.", "note": "'ago' requires Simple Past ('met'), never 'have met'."},
            {"sentence": "If I had studied harder, I would have cleared the cutoff.", "note": "Type 3 conditional for unreal past situations."},
        ],
        "common_mistakes": [
            {"wrong": "I have visited Bengaluru last month.", "correct": "I visited Bengaluru last month.", "reason": "Finished time marker 'last month' takes Simple Past, not Present Perfect."},
            {"wrong": "He is knowing the answer already.", "correct": "He knows the answer already.", "reason": "'know' is a stative verb and avoids the continuous form."},
            {"wrong": "If I will pass the test, I will celebrate.", "correct": "If I pass the test, I will celebrate.", "reason": "Do not use 'will' inside the 'if' clause of a first conditional."},
        ],
        "shortcuts": [
            "Circle every time-signal word first ('ago', 'yet', 'by the time', 'since', 'for', 'before', 'after')—it locks in the tense in seconds.",
            "Timeline check for two past verbs: Ask 'Which happened FIRST?' -> Give that verb 'had + V3'.",
            "With 'It is high time / It is time + subject', always use Simple Past (V2): 'It is high time we started'.",
        ],
        "exam_tips": [
            "Capgemini and Cognizant frequently test 'before/after' Past Perfect pairs and Type 2/3 conditionals.",
            "Keep sequence of tenses consistent: a past main verb generally pulls subordinate verbs into the past (except universal truths).",
        ],
    },
    "Subject-Verb Agreement": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Subject-Verb Agreement means a singular subject takes a singular verb ('He works') and a plural subject "
            "takes a plural verb ('They work'). Exams make this tricky by placing long phrases between the subject "
            "and verb or using words like 'each', 'either', 'neither', and 'along with'."
        ),
        "rules": [
            "Ignore prepositional phrases between subject and verb (e.g., 'The quality of the apples IS good', not 'are').",
            "Indefinite pronouns 'each', 'every', 'everyone', 'someone', 'nobody', 'either', and 'neither' always take singular verbs.",
            "With 'either...or', 'neither...nor', and 'not only...but also', the verb agrees with the CLOSEST subject (proximity rule).",
            "Phrases like 'along with', 'together with', 'as well as', 'in addition to', and 'accompanied by' do NOT make the subject plural; match the FIRST subject.",
            "'A number of + plural noun' takes a plural verb, whereas 'The number of + plural noun' takes a singular verb.",
            "Collective nouns ('team', 'committee', 'jury') take singular verbs when acting as one unit and plural verbs when members act individually.",
        ],
        "examples": [
            {"sentence": "Neither the manager nor the developers were informed.", "note": "Verb agrees with the nearest subject 'developers' (plural)."},
            {"sentence": "The captain, along with his teammates, has arrived.", "note": "Match the first subject 'captain' (singular)."},
            {"sentence": "The number of applicants has doubled this year.", "note": "'The number of' always takes a singular verb."},
            {"sentence": "Each of the candidates was given a unique ID.", "note": "'Each' is always singular regardless of 'candidates'."},
        ],
        "common_mistakes": [
            {"wrong": "One of my friends are moving to Pune.", "correct": "One of my friends is moving to Pune.", "reason": "The true subject is 'One' (singular), not 'friends'."},
            {"wrong": "A number of errors was found in the code.", "correct": "A number of errors were found in the code.", "reason": "'A number of' means 'several' and requires a plural verb."},
            {"wrong": "The CEO as well as the directors attend the gala.", "correct": "The CEO as well as the directors attends the gala.", "reason": "'as well as' does not form a compound plural subject."},
        ],
        "shortcuts": [
            "Cross out everything starting with 'of', 'with', 'along with', 'as well as', or 'in addition to'—match the verb directly to what remains.",
            "Remember the 'S' balance trick in Present Simple: if the subject has no '-s' (singular 'boy'), the verb usually ends in '-s' ('runs').",
            "Use 'Proximity = OR/NOR' and 'First Subject = AS WELL AS / ALONG WITH'.",
        ],
        "exam_tips": [
            "This is the #1 highest-frequency grammar topic across Infosys, TCS, Wipro, and Accenture error-spotting sections.",
            "Also remember: 'None of' is commonly singular in strict exams for uncountable nouns, and singular/plural per sense for countables—check context.",
        ],
    },
    "Articles": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Articles ('a', 'an', 'the') specify whether a noun is general or specific. "
            "Choice between 'a' and 'an' depends strictly on the INITIAL SOUND (vowel vs. consonant sound), "
            "never merely the first written letter."
        ),
        "rules": [
            "Use 'a' before singular countable nouns starting with a consonant sound ('a university', 'a European', 'a one-rupee coin').",
            "Use 'an' before singular countable nouns starting with a vowel sound ('an hour', 'an honest person', 'an MBA', 'an FIR').",
            "Use 'the' for specific/already-mentioned nouns, superlatives ('the best'), unique objects ('the sun'), musical instruments, rivers, oceans, mountain ranges, and ordinals ('the first').",
            "Use zero article (no article) before plural or uncountable nouns spoken of generally ('Honesty is the best policy', 'Books build knowledge').",
            "Do not use 'the' before proper nouns of most countries, languages, meals, or sports—exceptions include plural/republic names ('the USA', 'the Netherlands', 'the UK').",
            "Use 'the' with 'same', 'only', and comparative structures like 'The more you practice, the faster you solve'.",
        ],
        "examples": [
            {"sentence": "He is an honest engineer with an MBA degree.", "note": "'honest' starts with an 'o' sound; 'MBA' starts with an 'em' vowel sound."},
            {"sentence": "She studies at a university in Hyderabad.", "note": "'university' begins with a 'yoo' consonant sound, so it takes 'a'."},
            {"sentence": "The harder you work, the better your score becomes.", "note": "Parallel comparatives require 'the' before both comparatives."},
            {"sentence": "Knowledge is more valuable than gold.", "note": "General abstract/uncountable nouns take no article."},
        ],
        "common_mistakes": [
            {"wrong": "She waited for a hour outside the hall.", "correct": "She waited for an hour outside the hall.", "reason": "The 'h' in 'hour' is silent, producing a vowel sound."},
            {"wrong": "He speaks the English fluently.", "correct": "He speaks English fluently.", "reason": "Languages do not take 'the' unless followed by the word 'language'."},
            {"wrong": "He was elected as the chairman of the board.", "correct": "He was elected chairman of the board.", "reason": "Unique titles after 'elect/appoint/make' usually omit 'the' and 'as'."},
        ],
        "shortcuts": [
            "Say the word out loud silently in your head: starts with 'uh/ah/eh/ih/oh' sound -> 'an'; starts with 'yoo/wuh/consonant' sound -> 'a'.",
            "Check abbreviations letter-by-letter: F (ef), H (aitch), L (el), M (em), N (en), R (ar), S (es), X (eks) take 'an'!",
            "Ask: 'Does the listener know WHICH exact one?' Yes -> 'the'. Any one -> 'a/an'.",
        ],
        "exam_tips": [
            "Accenture and Wipro love 'an honest/hour/MLA' vs. 'a university/uniform/European/one-way' fill-in-the-blank items.",
            "Watch for missing 'the' before superlatives and double comparatives.",
        ],
    },
    "Prepositions": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Prepositions link nouns/pronouns to other words to express time, place, direction, cause, or fixed relationships. "
            "In placement exams, fixed prepositional collocations (e.g., 'insist on', 'comply with', 'good at') are tested "
            "far more often than basic spatial rules."
        ),
        "rules": [
            "Time rule: AT for exact times ('at 5 PM', 'at midnight'), ON for days/dates ('on Monday', 'on 15 August'), IN for months/years/seasons/longer periods ('in June', 'in 2026').",
            "Place rule: AT for specific points/addresses, ON for surfaces, IN for enclosed areas/cities/countries.",
            "Use 'between' for two distinct entities (or mutually connected ones) and 'among' for three or more collectively.",
            "Use 'beside' (next to) vs. 'besides' (in addition to); 'across' (other side / through width) vs. 'through' (inside 3D space).",
            "Latin comparatives ending in '-or' ('senior', 'junior', 'superior', 'inferior', 'prior', 'preferable') take 'TO', never 'than'.",
            "High-frequency fixed pairs: 'abide by', 'comply with', 'accused of', 'fond of', 'proficient in', 'good at', 'angry with (person) / at (thing)', 'insist on', 'cope with' (never 'cope up with').",
        ],
        "examples": [
            {"sentence": "He is senior to me by three years.", "note": "'senior' takes 'to', never 'than'."},
            {"sentence": "All employees must comply with the security policy.", "note": "'comply' always pairs with 'with'."},
            {"sentence": "The hackathon begins at 9 AM on Saturday in May.", "note": "Exact time (at), day (on), month (in)."},
            {"sentence": "She struggled to cope with the tight deadline.", "note": "Correct idiom is 'cope with', never 'cope up with'."},
        ],
        "common_mistakes": [
            {"wrong": "We discussed about the deployment plan.", "correct": "We discussed the deployment plan.", "reason": "Transitive verbs like 'discuss', 'describe', 'emphasize', 'enter', 'await' take NO preposition directly after them."},
            {"wrong": "She is good in solving puzzles.", "correct": "She is good at solving puzzles.", "reason": "Skill/ability uses 'good at' (or 'proficient in')."},
            {"wrong": "He prefers coffee than tea.", "correct": "He prefers coffee to tea.", "reason": "'prefer' takes 'to' (not 'than')."},
        ],
        "shortcuts": [
            "Memorize the 'Zero-Preposition Verb List': discuss, emphasize, order, request, marry, resemble, comprise, attack, await—never add about/to/with right after them in active voice.",
            "Time Pyramid: IN (largest: year/month) -> ON (medium: day/date) -> AT (smallest: clock time).",
            "Watch for the '-or' ending: senior/junior/superior/inferior -> always 'TO'.",
        ],
        "exam_tips": [
            "Infosys and TCS love 'discussed about', 'cope up with', 'senior than', and 'despite of' (correct: 'despite' or 'in spite of').",
            "Always read the word immediately BEFORE the blank to check for a fixed collocation.",
        ],
    },
    "Conjunctions": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Conjunctions connect words, phrases, or clauses and clarify logical relationships—addition, contrast, "
            "cause, condition, or choice. Exams heavily test paired (correlative) conjunctions and double-conjunction errors."
        ),
        "rules": [
            "Coordinating conjunctions follow FANBOYS: For, And, Nor, But, Or, Yet, So.",
            "Memorize exact correlative pairs: 'Either...or', 'Neither...nor', 'Not only...but also', 'Both...and', 'No sooner...than', 'Hardly/Scarcely...when', 'Though/Although...yet (or comma)', 'Between...and', 'From...to'.",
            "Parallelism rule: items connected by correlative or coordinating conjunctions must share the same grammatical form (noun with noun, '-ing' with '-ing', clause with clause).",
            "Do NOT pair 'although/though' with 'but'; do NOT pair 'because/since/as' with 'so/therefore' in the same sentence.",
            "Use 'unless' (if not) and 'until' (up to the time) without adding 'not' inside the clause they introduce.",
            "'Lest' expresses negative purpose and must be followed by 'should' (never 'not').",
        ],
        "examples": [
            {"sentence": "No sooner had he logged in than the server crashed.", "note": "'No sooner' pairs strictly with 'than' (not 'when' or 'then') and uses inversion."},
            {"sentence": "Hardly had the lecture begun when the power failed.", "note": "'Hardly/Scarcely' pairs strictly with 'when'."},
            {"sentence": "Although the task was difficult, she completed it on time.", "note": "Do not insert 'but' after 'Although'."},
            {"sentence": "Work carefully lest you should miss a key constraint.", "note": "'lest' already carries negation and pairs with 'should'."},
        ],
        "common_mistakes": [
            {"wrong": "No sooner did she arrive when the meeting started.", "correct": "No sooner did she arrive than the meeting started.", "reason": "'No sooner' must be followed by 'than' (not 'when' or 'then')."},
            {"wrong": "Although he was tired, but he finished the module.", "correct": "Although he was tired, he finished the module.", "reason": "Never combine 'although' and 'but'."},
            {"wrong": "Unless you do not practice, you cannot improve.", "correct": "Unless you practice, you cannot improve.", "reason": "'unless' already means 'if not'—avoid double negation."},
        ],
        "shortcuts": [
            "Spot the pair instantly: No sooner -> THAN; Hardly/Scarcely -> WHEN; Both -> AND; Whether -> OR; From -> TO; Between -> AND.",
            "Negative check: if you see 'unless', 'until', 'lest', or 'forbid', scan that same clause for a sneaky 'not' and cross it out.",
            "Check symmetry after 'not only' and 'but also': both sides must hold the same part of speech.",
        ],
        "exam_tips": [
            "Inversion after 'No sooner had + subject + V3' / 'No sooner did + subject + V1' is a classic Infosys & Cognizant trap.",
            "Double conjunctions ('because...so', 'though...but') appear almost every placement cycle.",
        ],
    },
    "Active and Passive Voice": {
        "category": "Core Grammar",
        "simple_explanation": (
            "In Active voice, the subject performs the action ('The team fixed the bug'). "
            "In Passive voice, the object becomes the grammatical subject and receives the action ('The bug was fixed by the team'). "
            "Crucial golden rule: changing voice NEVER changes the tense!"
        ),
        "rules": [
            "Passive structure always contains a form of 'be' + Past Participle (V3).",
            "Simple Present: is/am/are + V3 | Simple Past: was/were + V3 | Simple Future: will be + V3.",
            "Continuous forms insert 'being': is/am/are/was/were + being + V3. (Future Continuous & Perfect Continuous do not form natural passives.)",
            "Perfect forms insert 'been': has/have/had + been + V3 | Future Perfect: will have been + V3.",
            "Modals ('can', 'should', 'must', 'may', 'might', 'could') become: Modal + be + V3.",
            "Imperative commands use 'Let + object + be + V3' (e.g., 'Close the door' -> 'Let the door be closed') or 'You are requested/ordered to...'.",
        ],
        "examples": [
            {"sentence": "Active: The manager is reviewing the proposal. -> Passive: The proposal is being reviewed by the manager.", "note": "Present Continuous adds 'being + V3'."},
            {"sentence": "Active: Someone has stolen my laptop. -> Passive: My laptop has been stolen.", "note": "Vague agents like 'someone/people' are normally omitted in passive voice."},
            {"sentence": "Active: Who wrote this report? -> Passive: By whom was this report written?", "note": "'Who' changes to 'By whom' followed by auxiliary + subject + V3."},
            {"sentence": "Active: Submit the form immediately. -> Passive: Let the form be submitted immediately.", "note": "Standard imperative passive pattern."},
        ],
        "common_mistakes": [
            {"wrong": "The email is wrote by Rohan.", "correct": "The email is written by Rohan.", "reason": "Passive always requires V3 (past participle), not V2."},
            {"wrong": "The results were announced yesterday. -> Active: They have announced the results yesterday.", "correct": "They announced the results yesterday.", "reason": "Never shift tense from Simple Past ('were announced') to Present Perfect."},
            {"wrong": "A new feature is developing by the team.", "correct": "A new feature is being developed by the team.", "reason": "Present Continuous passive requires 'being + V3', not active '-ing'."},
        ],
        "shortcuts": [
            "Eliminate options in 3 seconds: check (1) same TENSE as original, (2) presence of 'be + V3', (3) continuous has 'being', perfect has 'been'.",
            "Check subject-verb agreement with the NEW subject (singular vs. plural object moved to the front).",
            "For 'Who' questions, look immediately for 'By whom + auxiliary + subject + V3'.",
        ],
        "exam_tips": [
            "Cognizant, Capgemini, and Wipro frequently ask 2–3 direct voice-conversion MCQs where only ONE option preserves both tense and subject-verb agreement.",
            "Watch for verbs with two objects ('gave him a prize')—either object can start the passive sentence.",
        ],
    },
    "Direct and Indirect Speech": {
        "category": "Core Grammar",
        "simple_explanation": (
            "Direct speech quotes the speaker's exact words in quotation marks. Indirect (reported) speech conveys "
            "the meaning without quoting verbatim—requiring updates to reporting verbs, pronouns, tenses (backshift), "
            "and time/place expressions."
        ),
        "rules": [
            "If the reporting verb is in the Present or Future ('says', 'will say'), do NOT backshift the tense inside the quote.",
            "If the reporting verb is in the Past ('said', 'told'), backshift: Simple Present -> Simple Past; Present Continuous -> Past Continuous; Present Perfect -> Past Perfect; Simple Past -> Past Perfect; will -> would; can -> could; may -> might.",
            "Do NOT backshift universal truths, scientific facts, or habitual truths ('The teacher said that the earth revolves around the sun').",
            "Adjust time/place words: now -> then, today -> that day, yesterday -> the previous day / the day before, tomorrow -> the next day, here -> there, this -> that, ago -> before.",
            "Questions: drop 'that', change word order to statement order (Subject + Verb), and use 'if/whether' for yes-no questions or keep the wh-word for wh-questions.",
            "'said to + object' changes to 'told + object' (statements), 'asked + object' (questions), or 'ordered/requested/advised + object + to + V1' (imperatives).",
        ],
        "examples": [
            {"sentence": "Direct: She said to me, \"I will call you tomorrow.\" -> Indirect: She told me that she would call me the next day.", "note": "'said to' -> 'told', 'will' -> 'would', 'tomorrow' -> 'the next day'."},
            {"sentence": "Direct: He asked, \"Where do you live?\" -> Indirect: He asked where I lived.", "note": "Statement word order (no 'did'), backshifted tense, no 'that'."},
            {"sentence": "Direct: Ria said, \"Are you ready?\" -> Indirect: Ria asked if I was ready.", "note": "Yes/No question takes 'if/whether' and statement order."},
            {"sentence": "Direct: He said, \"Water boils at 100°C.\" -> Indirect: He said that water boils at 100°C.", "note": "Universal truth stays in Simple Present."},
        ],
        "common_mistakes": [
            {"wrong": "He asked me that where I was going.", "correct": "He asked me where I was going.", "reason": "Never place 'that' before a wh-word or 'if/whether'."},
            {"wrong": "She asked where was I going.", "correct": "She asked where I was going.", "reason": "Indirect questions always use statement word order (Subject + Verb)."},
            {"wrong": "He told that he was busy.", "correct": "He said that he was busy. / He told me that he was busy.", "reason": "'told' requires a listener object ('told me'); 'said' does not."},
        ],
        "shortcuts": [
            "Filter options in order: (1) Reporting verb + no 'told without object', (2) Time word ('tomorrow' -> 'the next day'), (3) Backshifted tense, (4) Statement order in questions.",
            "If you see 'asked...that' or '? ' at the end of indirect speech, eliminate that option immediately.",
            "Check pronoun perspective using SON rule: 1st person -> Subject, 2nd person -> Object, 3rd person -> No change.",
        ],
        "exam_tips": [
            "Universal-truth exceptions and indirect question word order are the two favourite traps in TCS and Infosys exams.",
            "Watch whether 'Simple Past' in direct speech shifts to 'Past Perfect (had + V3)' when reporting past completed events.",
        ],
    },
    "Error Detection": {
        "category": "Exam Formats",
        "simple_explanation": (
            "Error Detection splits a sentence into parts (A, B, C, D) and asks you to pinpoint the grammatically incorrect part "
            "(or choose 'No Error'). Success comes from running a systematic checklist instead of relying solely on what 'sounds right'."
        ),
        "rules": [
            "Scan in priority order: (1) Subject-Verb Agreement, (2) Tense & Conditionals, (3) Prepositions & Phrasal Verbs, (4) Articles & Nouns, (5) Pronouns, (6) Modifiers & Parallelism.",
            "Check redundancy traps: 'return back', 'repeat again', 'revert back', 'cousin brother/sister', 'final conclusion', 'more better', 'enter into (a room)'.",
            "Verify parallelism around 'and', 'or', 'than', 'as well as', and 'not only...but also'.",
            "Check misplaced/dangling modifiers: an opening '-ing' phrase must describe the noun placed right after the comma.",
            "Check pronoun-antecedent number agreement ('Everyone must submit his or her / their form'—watch singular antecedents in strict exams).",
            "Do not force an error! Read carefully to verify whether the sentence is completely correct ('No Error').",
        ],
        "examples": [
            {"sentence": "He returned back (A) / the borrowed notes (B) / before the deadline (C) / No error (D).", "note": "Error in (A): 'returned back' is redundant—use 'returned'."},
            {"sentence": "Neither of the solutions (A) / are efficient (B) / for large inputs (C) / No error (D).", "note": "Error in (B): 'Neither' is singular, so 'are' must be 'is'."},
            {"sentence": "Walking through the park, (A) / a snake bit him (B) / on the ankle (C) / No error (D).", "note": "Dangling modifier in (A)/(B): the snake wasn't walking—say 'While he was walking...'."},
        ],
        "common_mistakes": [
            {"wrong": "Relying only on conversational Indian English ('cope up with', 'discuss about', 'revert back').", "correct": "Use standard formal grammar ('cope with', 'discuss', 'revert/reply').", "reason": "Placement exams strictly penalize colloquial redundancies."},
            {"wrong": "Stopping at the first awkward-sounding word instead of reading the whole sentence.", "correct": "Always read to the period first to spot agreement and tense pairs spanning segments.", "reason": "Clues in segment C often prove whether segment A or B is wrong."},
        ],
        "shortcuts": [
            "Use the 6-Point Scan (S-V -> Tense -> Prep -> Article -> Pronoun -> Parallelism/Redundancy) on every question.",
            "Whenever a segment holds a preposition, verb, or singular/plural pronoun, inspect it twice—over 70% of errors hide there.",
            "Check degree pairs: 'the + comparative' with 'of the two', 'prefer...to', 'more + adjective' (never double comparatives like 'more easier').",
        ],
        "exam_tips": [
            "Infosys, Wipro, and Accenture frequently blend 2 rules into one sentence—don't guess prematurely.",
            "Practice timing yourself to 35–45 seconds per Error Detection MCQ.",
        ],
    },
    "Sentence Improvement": {
        "category": "Exam Formats",
        "simple_explanation": (
            "Sentence Improvement underlines or brackets part of a sentence and asks you to choose the best replacement "
            "(or 'No improvement'). It tests BOTH grammatical correctness AND conciseness/clarity."
        ),
        "rules": [
            "Prefer the shortest option that is grammatically correct, clear, and preserves the original meaning.",
            "Check exact boundary words right before and right after the underlined phrase (prepositions, auxiliaries, commas).",
            "Maintain consistent tense, voice, and tone with the non-underlined part of the sentence.",
            "Fix awkward wordiness, double negatives, and non-parallel structures inside lists/comparisons.",
            "Compare apples to apples in comparisons ('The climate of Pune is milder than THAT OF Delhi', not 'than Delhi').",
            "Select 'No improvement' confidently when the original is already accurate, concise, and idiomatic.",
        ],
        "examples": [
            {"sentence": "Original: The population of India is larger than [Japan]. -> Improved: [that of Japan].", "note": "Compares population to population, not population to a country."},
            {"sentence": "Original: He is looking forward [to meet] you. -> Improved: [to meeting] you.", "note": "'look forward to' takes a gerund (V-ing), not base verb."},
            {"sentence": "Original: Being a rainy day, we stayed indoors. -> Improved: It being a rainy day, we stayed indoors.", "note": "Fixes the dangling participle 'Being'."},
        ],
        "common_mistakes": [
            {"wrong": "Picking a grammatically fine option that silently drops or alters key meaning.", "correct": "Always confirm the replacement means the exact same thing as the original.", "reason": "Meaning distortion eliminates otherwise fluent options."},
            {"wrong": "Falling for 'to + V1' after fixed prepositional phrases like 'used to', 'accustomed to', 'look forward to', 'dedicated to'.", "correct": "Use 'to + V-ing' (gerund) after those phrases.", "reason": "Here 'to' acts as a preposition, not an infinitive marker."},
        ],
        "shortcuts": [
            "Read the sentence WITH your chosen replacement glued straight back into place—check the seams!",
            "Spot 'gerund after to' triggers: look forward to, addicted to, committed to, object to, accustomed to, in addition to, with a view to -> always V-ing.",
            "For comparison errors, check singular ('that of') vs. plural ('those of').",
        ],
        "exam_tips": [
            "Capgemini and Accenture love gerund-vs-infinitive and faulty-comparison upgrades.",
            "Always eliminate options that introduce passive wordiness when active voice is cleaner.",
        ],
    },
    "Sentence Rearrangement": {
        "category": "Exam Formats",
        "simple_explanation": (
            "Sentence Rearrangement (Para-Jumbles) gives 4–6 shuffled sentences labeled P, Q, R, S (or A–D) and asks "
            "for the logical sequence that builds a coherent paragraph. The fastest method is finding the opening sentence "
            "and mandatory pairs instead of reading every permutation."
        ),
        "rules": [
            "Find the opener (independent sentence): introduces the main noun/topic directly, rarely starts with pronouns ('He', 'She', 'It', 'They', 'This', 'These') or contrast transitions ('However', 'Therefore', 'Also').",
            "Track Noun -> Pronoun links: the sentence introducing a full name/concept ('Dr. Kalam', 'Cloud computing') MUST come before the sentence referring to it with 'he/it/this technology'.",
            "Track Full Form -> Acronym links: 'World Health Organization' precedes 'WHO'.",
            "Follow chronological flow (past -> present -> future; problem -> cause -> solution; general -> specific).",
            "Lock mandatory pairs using transition words: 'Firstly...Secondly', 'Although...Yet', 'For example' follows the claim it illustrates, 'Therefore/Thus' often concludes.",
            "Verify cause-and-effect continuity and final concluding tone.",
        ],
        "examples": [
            {"sentence": "P: It saves time during deployment. Q: Docker packages apps in containers. R: Hence, many teams adopt it.", "note": "Opener Q introduces 'Docker'; P uses 'It'; R concludes with 'Hence' -> Q-P-R."},
            {"sentence": "P: As a result, traffic congestion dropped. Q: The city expanded its metro network last year.", "note": "Cause Q naturally precedes effect P -> Q-P."},
        ],
        "common_mistakes": [
            {"wrong": "Testing all 4 options by reading full paragraphs slowly.", "correct": "Eliminate options starting with dependent pronouns/connectors and lock 1 mandatory pair first.", "reason": "Mandatory-pair elimination cuts solving time by more than half."},
            {"wrong": "Putting an example ('For instance...') before the general rule it supports.", "correct": "General statement ALWAYS precedes its supporting example.", "reason": "Examples clarify an already stated idea."},
        ],
        "shortcuts": [
            "Check options FIRST to see which 2 letters appear as openers—compare only those two!",
            "Use the N-P-A-T chain: Noun -> Pronoun -> Acronym -> Transition ('However', 'Therefore').",
            "Pair 'this/these/such + noun' directly behind the exact sentence mentioning that noun.",
        ],
        "exam_tips": [
            "TCS, Infosys, and Cognizant frequently test 4-sentence PQRS para-jumbles—locking just ONE strong pair usually leaves only 1 valid option.",
            "Read your final chosen sequence aloud mentally to confirm smooth flow.",
        ],
    },
    "Fill in the Blanks": {
        "category": "Exam Formats",
        "simple_explanation": (
            "Fill in the Blanks tests BOTH grammar (part of speech, tense, preposition, agreement) and contextual vocabulary "
            "(tone, collocation, logical contrast). Double-blank items give you twice as many clues to eliminate distractors fast."
        ),
        "rules": [
            "First predict the blank's part of speech (noun, verb, adjective, adverb, preposition) before peeking at options.",
            "Read tone markers: 'and / moreover / similarly' keep the tone SAME; 'but / although / however / yet / despite' FLIP the tone.",
            "Check collocations—words that naturally belong together ('mitigate a risk', 'pose a challenge', 'conduct an audit', 'take a decision').",
            "For double blanks, solve whichever blank is easier/stricter first to knock out 2–3 options instantly.",
            "Check grammar compatibility with words adjacent to the blank ('an ___', '___ to', plural noun after blank).",
        ],
        "examples": [
            {"sentence": "Although the initial prototype looked ___, subsequent tests revealed several critical flaws.", "note": "'Although' flips 'critical flaws' (negative) -> blank needs a positive word like 'promising'."},
            {"sentence": "The committee took steps to ___ the impact of the supply-chain disruption.", "note": "Collocation with negative impact -> 'mitigate' / 'alleviate'."},
        ],
        "common_mistakes": [
            {"wrong": "Choosing a fancy synonym that clashes with the sentence's tone or preposition.", "correct": "Check polarity (+/-) AND the preposition immediately after the blank.", "reason": "Grammar and tone trump fancy vocabulary."},
            {"wrong": "Stopping after matching only Blank 1 in a double-blank question.", "correct": "Always confirm Blank 2 fits just as accurately.", "reason": "Distractors deliberately pair one strong word with one wrong word."},
        ],
        "shortcuts": [
            "Plug in your own simple word + polarity sign (+ or -) BEFORE reading A/B/C/D.",
            "Circle clue words: 'despite/yet/however' (= opposite); 'because/since/therefore' (= same direction).",
            "For cloze passages, read the full sentence (and the sentence after) before committing.",
        ],
        "exam_tips": [
            "Wipro, Infosys, and Accenture often test transition words and high-frequency formal verbs (mitigate, bolster, exacerbate, undermine).",
            "Use grammar elimination first—checking 'a/an' or '-ly' removes wrong parts of speech in 1 second.",
        ],
    },
    "Reading Comprehension": {
        "category": "Verbal Ability",
        "simple_explanation": (
            "Reading Comprehension (RC) evaluates how accurately and quickly you extract facts, central ideas, "
            "inferences, author's tone, and contextual word meanings from a passage—using ONLY evidence stated in the text."
        ),
        "rules": [
            "Base every answer strictly on the passage; never import outside opinions or unstated assumptions.",
            "Main-idea answers must cover the WHOLE passage—neither too narrow (one detail) nor too broad (beyond text).",
            "Inference answers must be logically guaranteed (strongly supported) by the passage, never extreme leaps.",
            "Watch extreme modifier words in options: 'always', 'never', 'only', 'all', 'completely', 'impossible'—they are usually wrong unless the passage uses equally strong phrasing.",
            "For 'tone of the author', decide polarity first (positive, negative, or neutral/objective), then pick the measured label ('analytical', 'cautious', 'critical', 'optimistic').",
            "For vocabulary-in-context, re-read the exact line and pick the meaning matching that sentence—not always the word's most common dictionary definition.",
        ],
        "examples": [
            {"sentence": "Passage: 'Automation shifts repetitive work to machines, though retraining remains vital.'", "note": "Author's tone is balanced/analytical, NOT blindly enthusiastic or hostile."},
            {"sentence": "Fact vs. Inference: 'Sales dipped 12% after the price hike' -> Safe inference: the price hike may be linked to lower demand; Unsafe: the company will go bankrupt.", "note": "Avoid extreme unsupported conclusions."},
        ],
        "common_mistakes": [
            {"wrong": "Selecting an option simply because it is true in the real world.", "correct": "Check whether the PASSAGE actually supports it.", "reason": "RC tests reading accuracy, not general knowledge."},
            {"wrong": "Choosing an extreme option like 'completely eliminates' when the text says 'reduces'.", "correct": "Match the exact strength of the author's claim.", "reason": "Placement RC distractors routinely exaggerate nuance."},
        ],
        "shortcuts": [
            "Skim question stems first (5–10 seconds) so your brain flags keywords while reading.",
            "Read the first and last sentences of each paragraph carefully—they hold the thesis and transitions.",
            "Use the 'Eliminate Extreme Words' filter when torn between two choices.",
        ],
        "exam_tips": [
            "TCS, Infosys, and Cognizant passages are usually 150–300 words with 3–5 questions mixing factual, inference, and tone.",
            "Never spend over 2 minutes stuck on a single inference item—eliminate to 2 choices and move on.",
        ],
    },
    "Vocabulary and Synonyms": {
        "category": "Verbal Ability",
        "simple_explanation": (
            "Vocabulary and Synonyms questions ask for the word closest in meaning to a target word—often inside "
            "a sentence or standalone. Knowing Greek/Latin roots, prefixes, suffixes, and tone helps you crack "
            "even unfamiliar words accurately."
        ),
        "rules": [
            "Always match the SAME part of speech (noun->noun, verb->verb, adjective->adjective).",
            "Break unfamiliar words into prefix + root + suffix (e.g., 'bene-' = good, 'mal-' = bad, 'cred' = believe, 'chron' = time, 'luc/lum' = light, 'mit/miss' = send).",
            "When given a sentence context, treat the bolded word as a blank and deduce its polarity (+/-) and meaning from surrounding clues.",
            "Match intensity/degree: 'furious' is closer to 'enraged' than to mildly 'annoyed'.",
            "Eliminate options that are actually antonyms (a common trap) or merely sound similar.",
        ],
        "examples": [
            {"sentence": "Benevolent (bene = good) ≈ Kind, Charitable, Generous.", "note": "Positive root 'bene' matches 'beneficial', 'benediction'."},
            {"sentence": "Ephemeral ≈ Short-lived, Transient, Fleeting.", "note": "High-frequency placement word across TCS & Infosys."},
            {"sentence": "Pragmatic ≈ Practical, Realistic.", "note": "Commonly contrasted with 'idealistic'."},
        ],
        "common_mistakes": [
            {"wrong": "Picking a word that looks or sounds similar ('adapt' vs 'adopt', 'elicit' vs 'illicit', 'affect' vs 'effect').", "correct": "Check exact spelling and meaning carefully.", "reason": "Confusable homophones are top placement traps."},
            {"wrong": "Ignoring secondary meanings in context (e.g., 'critical' = crucial vs. fault-finding; 'address' = tackle vs. location).", "correct": "Read the whole sentence first.", "reason": "Context overrides default definitions."},
        ],
        "shortcuts": [
            "Group new words into clusters by tone (+, -, neutral) and 1-word hooks rather than long dictionary definitions.",
            "Common negative prefixes: 'mal-', 'dys-', 'dis-', 'in-/im-/ir-/il-', 'mis-', 'anti-', 'ab-'.",
            "In MCQs, if two options mean the exact same thing as each other, neither is usually the standalone best synonym—unless nuanced.",
        ],
        "exam_tips": [
            "High-yield words to master: Ubiquitous, Pragmatic, Mitigate, Candor, Resilient, Ambiguous, Diligent, Meticulous, Ephemeral, Alleviate, Bolster, Redundant.",
            "Make your own Module C notes whenever you miss a vocabulary word in practice!",
        ],
    },
    "Antonyms": {
        "category": "Verbal Ability",
        "simple_explanation": (
            "Antonyms ask for the word OPPOSITE in meaning to a given word. The biggest exam mistake is rushing "
            "and accidentally choosing a synonym! Always verify you are flipping the polarity."
        ),
        "rules": [
            "Confirm the direction of the question: write 'OPP' mentally before looking at options.",
            "Find the target word's exact meaning and polarity (+/-) first; then hunt for the opposite polarity.",
            "Match part of speech and intensity (opposite of 'gigantic' is 'tiny', not just 'smallish' if 'tiny/minute' is available).",
            "Use prefix awareness ('benevolent' vs 'malevolent'; 'optimistic' vs 'pessimistic'; 'transparent' vs 'opaque').",
            "In contextual antonym questions, read the sentence to lock in which specific sense of the word is used.",
        ],
        "examples": [
            {"sentence": "Lucid (clear) <-> Obscure / Ambiguous (unclear).", "note": "Keep both as adjectives."},
            {"sentence": "Expand (grow larger) <-> Contract / Shrink.", "note": "Verb <-> Verb."},
            {"sentence": "Verbose (wordy) <-> Concise / Succinct.", "note": "Frequent TCS/Capgemini pair."},
        ],
        "common_mistakes": [
            {"wrong": "Carelessly clicking a synonym when stressed by the timer.", "correct": "Check the word 'opposite/antonym' in the prompt before confirming.", "reason": "Test makers intentionally place the best synonym as option A or B."},
            {"wrong": "Picking a merely 'different' word instead of a true polar opposite.", "correct": "Test the pair: 'X is NOT Y'—true antonyms sit at opposite ends of one scale.", "reason": "True antonyms share the same dimension (size, speed, clarity, attitude)."},
        ],
        "shortcuts": [
            "Tag the prompt word as (+), (-), or (Neutral), then immediately eliminate options carrying the SAME sign!",
            "Spot the 'Synonym Pair Trap': if option A and option C are synonyms of the prompt, immediately cross both out.",
            "Recall a simple phrase containing the word ('sparse crowd' -> opposite of sparse is 'dense').",
        ],
        "exam_tips": [
            "Wipro, Infosys, and Accenture frequently repeat classic pairs: Abundantly/Scarcity, Mitigate/Aggravate, Pragmatic/Idealistic, Candid/Evasive, Resilient/Fragile.",
            "Always pause 2 seconds on your selected choice to ask: 'Is this the OPPOSITE, not the synonym?'",
        ],
    },
    "Idioms and Phrases": {
        "category": "Verbal Ability",
        "simple_explanation": (
            "Idioms and Phrases are fixed figurative expressions whose combined meaning differs from the literal words "
            "(e.g., 'break the ice' means start a friendly conversation, not shatter frozen water). Placement tests "
            "favour workplace, decision-making, and communication idioms."
        ),
        "rules": [
            "Never choose the literal meaning option—idioms are almost always figurative.",
            "Use the sentence context (if provided) to deduce tone and action even if you have never seen the idiom before.",
            "Distinguish closely worded phrasal verbs: 'give up' (quit) vs 'give in' (surrender); 'call off' (cancel) vs 'put off' (postpone); 'look into' (investigate) vs 'look up to' (admire).",
            "Do not alter fixed words inside an idiom ('hit the nail on the head', not 'on the cap').",
            "Group idioms by theme (money, risk, effort, honesty, secrecy) for faster recall.",
        ],
        "examples": [
            {"sentence": "Once in a blue moon -> Very rarely.", "note": "Frequency idiom."},
            {"sentence": "Cut corners -> Do something cheaply/carelessly by skipping steps.", "note": "Workplace negative idiom."},
            {"sentence": "Burn the midnight oil -> Work or study late into the night.", "note": "Effort idiom."},
            {"sentence": "Call it a day -> Stop working for the rest of the day.", "note": "Common corporate phrase."},
        ],
        "common_mistakes": [
            {"wrong": "Picking the option repeating literal keywords from the idiom (e.g., 'ice' or 'water' for 'break the ice').", "correct": "Immediately eliminate overly literal options.", "reason": "Literal wording is the #1 distractor design in idiom MCQs."},
            {"wrong": "Confusing 'call off' (cancel) with 'put off' (postpone).", "correct": "Memory hook: 'CALL' a meeting OFF = cancel; 'PUT' it OFF = push to a later date.", "reason": "These two phrasal verbs appear constantly in Accenture & Cognizant."},
        ],
        "shortcuts": [
            "Cross out any option that mirrors the literal image (birds, rain, ice, nail, ball) word-for-word.",
            "Visualize the story behind the phrase: 'spill the beans' (secret voting beans dropped -> reveal a secret).",
            "Key phrasal verb cluster: bring up (raise), run out of (exhaust supply), come across (find by chance), turn down (reject).",
        ],
        "exam_tips": [
            "Corporate-favourite idioms: 'bite the bullet', 'back to the drawing board', 'the ball is in your court', 'hit the nail on the head', 'on the same page', 'burn bridges', 'blessing in disguise'.",
            "Review 5 idioms + 3 phrasal verbs per day and log tricky ones in your Notes tab.",
        ],
    },
}
