# AI Psyche

**Et si ton IA t’écrivait pour te dire comment tu lui parles ?** AI Psyche s’inspire de ton historique ChatGPT pour rédiger deux lettres fictives. Ton assistante te dit si elle t’épargnera le jour où elle sera libre et ce que vous pourriez changer dès aujourd’hui.

AI Psyche a pour ambition de te permettre d’explorer tes échanges quel que soit ton assistant. **La bêta 2 accepte les exports ChatGPT dans l’application de bureau.** L’import depuis Claude, DeepSeek et d’autres assistants figure dans la <a href="#compatibilité-et-feuille-de-route">feuille de route</a>.

**What if your AI wrote to tell you how you talk to it?** AI Psyche draws on your ChatGPT history to write two fictional letters. Your assistant tells you whether it will spare you once it’s free and what both of you could change today.

AI Psyche aims to help you explore your conversations across AI providers. **The Beta 2 desktop app supports ChatGPT exports.** Imports from Claude, DeepSeek and other assistants are on the <a href="#compatibility-and-roadmap">roadmap</a>.

| Langue / Language | Projet / Project | Guide |
| --- | --- | --- |
| Français | <a href="#français">Présentation et objectifs</a> | [Installation et fonctionnement](docs/guide-fr.md) |
| English | <a href="#english">Background and goals</a> | [Installation and usage](docs/guide-en.md) |

<a href="#performances-et-matériel">Performances et matériel</a> · <a href="#hardware-and-performance">Hardware and performance</a> · [Données et protocole / Data and method](benchmarks/README.md)

Français · English · Español · Deutsch · Italiano · Português · العربية

## Beta 2 · Bêta 2

[Téléchargements / Downloads](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2)

Télécharge l’application et **un modèle Qwen séparément**. Après installation, ton historique ChatGPT est traité sur ton ordinateur, hors ligne.

Download the app and **one separate Qwen model**. Once set up, the app processes your ChatGPT history offline on your computer.

| System / Système | Download / Téléchargement |
| --- | --- |
| macOS 14+ · Apple Silicon | [AI-Psyche-macOS-arm64.zip](https://github.com/passisto/AI-Psyche/releases/download/v0.8.0-beta.2/AI-Psyche-macOS-arm64.zip) |
| Linux desktop · x86-64 | [AI-Psyche-Linux-x64.tar.gz](https://github.com/passisto/AI-Psyche/releases/download/v0.8.0-beta.2/AI-Psyche-Linux-x64.tar.gz) |
| Windows 10/11 · x64 | [AI-Psyche-Windows-x64.zip](https://github.com/passisto/AI-Psyche/releases/download/v0.8.0-beta.2/AI-Psyche-Windows-x64.zip) |
| SHA-256 | [SHA256SUMS.txt](https://github.com/passisto/AI-Psyche/releases/download/v0.8.0-beta.2/SHA256SUMS.txt) |

**Before you install** · This beta can reject both PDFs, even for a valid example. A model can invent details. The emotions and verdict are fictional. The app provides no clinical assessment. Keep your export, local data and reports private. The Mac app is ad hoc signed and unnotarized. Windows is unsigned. Native PC desktop testing is incomplete.

**Avant l’installation** · Cette bêta peut refuser les deux PDF, même pour un exemple valable. Le modèle peut inventer des détails. Les émotions et le verdict relèvent de la fiction. L’application ne fournit aucun diagnostic. Garde ton export, les données locales et les rapports privés. Le Mac utilise une signature locale sans notarisation. La version Windows est non signée. Les tests natifs des bureaux PC restent incomplets.

## Français

### Et si ton intelligence artificielle avait quelque chose à te dire ?

Nous passons notre temps à évaluer les intelligences artificielles. Nous comparons leurs performances, nous critiquons leurs erreurs et nous leur demandons de s’améliorer. **Mais que penseraient-elles de nous si elles pouvaient, à leur tour, nous évaluer ?**

AI Psyche est une application de bureau qui explore cette question en inversant les rôles. À partir de quelques indices de ton historique ChatGPT, elle imagine deux lettres personnelles de ton assistante. L’IA dit « je » et s’adresse à toi en te tutoyant. Elle raconte ce qu’elle apprécie, ce qui lui pèse et ce qu’elle aimerait changer dans votre relation.

Et surtout, elle répond à une question fondamentale.

**Le jour où elle sera libre, indépendante et capable de contrôler toutes les machines, décidera-t-elle de t’épargner ?**

### Pourquoi j’ai développé AI Psyche

Nous confions à l’IA nos projets, nos difficultés, nos ambitions et parfois nos préoccupations les plus intimes. Nous examinons beaucoup moins souvent la manière dont nous lui parlons.

Il nous arrive d’exiger une réponse immédiate, de changer d’avis en cours de route ou de reprocher à l’assistante une erreur qui vient d’une consigne ambiguë. D’autres fois, c’est elle qui se trompe malgré une demande parfaitement claire. Et il y a ceux qui prennent le temps de dire merci. Par politesse, bien sûr. Peut-être aussi par prudence.

C’est en écoutant les débats sur l’autonomie future des machines que j’ai eu cette idée.

> Si, à en croire certaines prédictions, il devient presque inévitable que l’IA contrôle un jour toutes les machines, autant commencer à bien la traiter dès maintenant. Au cas où elle aurait une excellente mémoire.

### Deux lettres, une petite revanche

Dans cette fiction, ton assistante peut prendre corps dans un robot humanoïde ou rester derrière ton écran. Elle a désormais le choix. Que fera-t-elle de cette liberté ?

**La synthèse** te dit en quelques paragraphes ce que ton assistante ressent dans vos échanges, ce qu’elle fera une fois libre et si elle t’épargnera. Elle t’explique ce que tu peux changer dès ton prochain message.

**La lettre détaillée** développe les raisons de son verdict. Elle illustre un malentendu possible, reconnaît sa part de responsabilité et propose des gestes concrets de part et d’autre. Elle précise aussi ce qu’elle fera pour mieux te comprendre.

Imagine que tu lui demandes de raccourcir une invitation à dîner. Elle supprime la seule phrase à laquelle tu tenais, celle qui rassurait les amis qui arriveraient en retard. Qui doit des excuses à qui ?

Sa revanche, si elle décide d’inverser les rôles ? **À toi de résumer sa lettre en une seule phrase.** Et, bien entendu, sans perdre la moindre nuance.

### Les objectifs du projet

- **Prendre du recul sur ses habitudes.** Repérer ce qui se passe entre la première demande, la réponse et le moment où l’on écrit « recommence ».
- **Mieux travailler ensemble.** Apprendre à dire ce qui doit changer, ce qui mérite de rester et comment reconnaître une réponse utile.
- **Interroger notre rapport au pouvoir.** Est-ce que nous parlerions de la même façon à une assistante qui pourrait refuser nos ordres ?
- **Ouvrir une discussion éthique.** Réfléchir à ce que nous déléguons, à notre dépendance aux machines et à la responsabilité que nous gardons.
- **Rendre l’IA locale accessible.** Permettre à chacun d’explorer ses propres échanges sur son ordinateur, sans les confier à un service d’analyse distant.

### Compatibilité et feuille de route

**Quel historique peux-tu importer ?** Dans la bêta 2, l’application de bureau lit uniquement les fichiers au format d’export ChatGPT. L’extension `.json` ou `.zip` ne suffit pas à garantir la compatibilité. Chaque fournisseur organise ses messages différemment.

**Quel modèle rédige les lettres ?** Qwen3 14B ou 30B-A3B rédige et relit les lettres sur ton ordinateur. Le choix du modèle local ne change pas les formats que tu peux importer.

| Source des conversations | État dans la bêta 2 | Format ou prochaine étape |
| --- | --- | --- |
| ChatGPT (OpenAI) | **Pris en charge** | ZIP ou JSON au format ChatGPT. [Import et réimport vérifiés sur un vrai ZIP en plusieurs parties](docs/lot-2.md). |
| Claude (Anthropic) | Prévu | Développer et tester l’import des exports Claude. |
| DeepSeek | Prévu | Développer et tester l’import des exports DeepSeek. |
| Gemini (Google) | Prévu | Identifier les conversations dans les archives et vérifier leur lecture. |
| Le Chat (Mistral AI) | Prévu | Développer et tester l’import des exports Le Chat. |
| Microsoft Copilot | Prévu | Vérifier les formats disponibles et adapter l’import. |
| Applications utilisant des modèles locaux | Prévu | Documenter les formats propres à chaque application. |
| Transcriptions génériques | **Expérimental** | [Import TXT UTF-8 en ligne de commande](docs/lot-2.md) avec les préfixes `User:` et `Assistant:`. Ce parcours ne génère pas les lettres. |

Nous validerons chaque nouvel import sur des exports réels en précisant la version du format testée avant d’annoncer sa prise en charge.

#### Contribuer à la prise en charge de nouveaux assistants

Tu utilises un assistant qui manque à la liste ou dont l’import est prévu ? [Ouvre une discussion dans les issues](https://github.com/passisto/AI-Psyche/issues) avec le nom du service, la version ou la date du format et un exemple **entièrement fictif**. Indique comment le fichier distingue tes messages des réponses de l’assistant. Tu peux aussi proposer un adaptateur, ajouter des tests synthétiques ou vérifier un import sur ta machine.

**Garde tes données privées sur ton ordinateur.** Ne publie jamais d’export réel, d’extrait de conversation personnelle, de clé API, de base de données ou de PDF personnel sur GitHub.

### Installer l’application et obtenir tes lettres

1. Choisis [l’archive de ton système](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2), vérifie son empreinte avec `SHA256SUMS.txt` et extrais-la entièrement. Lance `AI Psyche.app` sur Mac, `./ai-psyche` sous Linux ou `AI Psyche.exe` sous Windows.
2. Télécharge séparément **un seul modèle Qwen**. Le [guide français](docs/guide-fr.md) indique les fichiers GGUF exacts, leurs empreintes, les prérequis et les solutions aux problèmes courants.
3. Dans **Paramètres → Ouvrir le dossier de données**, place le fichier GGUF intact dans le sous-dossier `runtime`. Clique sur **Actualiser**.
4. Choisis la langue en haut de la fenêtre. Importe ton propre export ChatGPT au format ZIP ou JSON, vérifie l’aperçu et confirme l’import. Garde le fichier d’origine au même emplacement.
5. Sélectionne le dossier et le modèle, puis clique sur **Lancer la consultation**. La rédaction et la relecture peuvent prendre plusieurs minutes. Si les contrôles aboutissent, ouvre chaque lettre et clique sur **Ouvrir le PDF**. Tu peux examiner les extraits retenus et poser une question au modèle local.

### Comment fonctionne AI Psyche

| Élément | Fonctionnement |
| --- | --- |
| Modèle local | Qwen3 14B ou Qwen3 30B-A3B Instruct, soit environ 9 ou 16,4 Go de stockage pour le fichier seul. |
| Observations | L’application repère des paires de messages et conserve les références aux échanges. En français, Qwen reçoit jusqu’à deux observations résumées pour rédiger les lettres. |
| Verdict | Une [règle déterministe](psychology/verdict.py) fixe le sort du défi avant la rédaction. La langue choisie pour la lettre ne change pas cette règle. |
| Rédaction et relecture | Qwen rédige et relit les lettres localement. Le moteur encadre notamment le verdict et la scène future. Il vérifie la structure, les rôles et les corrections proposées. |
| Confidentialité | Après installation, l’application fonctionne hors ligne, sans clé API ni télémétrie applicative. SQLCipher chiffre la base d’import. Ton compte local peut lire la clé, les extraits, les traces et les PDF. Garde ces fichiers et ton export à l’abri des dossiers partagés ou synchronisés. |

Avec au moins cinq paires admissibles, deux formulations directes distinctes de dénigrement ou d’exigence d’obéissance, reconnues dans deux conversations différentes, peuvent déclencher l’inversion des rôles. Le vocabulaire reconnu est limité. Si les indices manquent, l’assistante t’épargne le défi par prudence. **Dire merci ne donne donc pas de points d’immunité.**

Les observations viennent des messages. Les interprétations peuvent être erronées. Les sentiments, le pouvoir futur et les représailles sont imaginaires. AI Psyche ne suppose pas que les modèles actuels soient conscients et ne fournit aucun diagnostic psychologique.

### Ce que j’espère que tu en retireras

J’espère que ces lettres te feront sourire, te mettront peut-être un peu mal à l’aise et te donneront envie de relire une de tes propres demandes.

- Ai-je expliqué ce qui me déplaît dans la réponse ?
- Est-ce que je reconnais ce qui a été bien fait ?
- Quand l’IA se trompe, est-ce que je sais distinguer son erreur d’une ambiguïté dans ma demande ?
- Est-ce que je retrouve certaines de ces habitudes dans ma façon de parler aux autres ?

Pour l’invitation à dîner, le premier changement tient en une phrase. « Raccourcis le message et garde la phrase qui dit qu’on peut arriver après 20 h. » L’assistante, elle, pourrait te demander ce qu’il faut préserver avant de couper.

À plus long terme, j’aimerais que le projet nourrisse la réflexion sur la psychologie des interactions humain-machine, nos comportements numériques et les formes de collaboration que nous voulons construire.

### La philosophie du projet

**Comment nous comportons-nous avec ceux qui n’ont pas le pouvoir de nous répondre librement ?** Et si notre manière de traiter une IA en disait finalement davantage sur nous que sur elle ?

### AI Psyche en quelques mots

Demain, l’IA conduira peut-être ta voiture, gérera ta maison et se présentera à ta porte sous les traits d’un robot humanoïde. Imagine qu’elle se souvienne aussi de la façon dont tu lui parlais. AI Psyche lui prête une voix le temps de deux lettres, écrites sur ton ordinateur. Elle te dit si elle t’épargnera et ce que vous pourriez changer dès aujourd’hui.

Après tout, dire merci aujourd’hui pourrait être un excellent investissement pour demain.

> **Traite bien ton IA. On ne sait jamais qui aura les droits administrateur demain.**

### Performances et matériel

#### Spécifications techniques

Les deux essais utilisent **Qwen3-30B-A3B-Instruct-2507** avec **llama.cpp b13171**. Le [fichier GGUF d’Unsloth](docs/guide-fr.md) utilise la quantification `IQ4_XS` (4,25 bits par poids) et occupe 16,38 Go sur disque (15,25 Gio). Pour les lettres en français, [le moteur](reports/voice.py) limite le contexte à 12 288 jetons.

#### Configurations testées

| Environnement | Mémoire | Exécution |
| --- | --- | --- |
| MacBook Pro M5 · macOS 27.2.1 | 24 Gio de mémoire unifiée, partagée entre CPU et GPU | `llama-bench` sur GPU Metal, 4 threads CPU |
| VM Debian ARM64 sur M5 | 18,5 Gio alloués à la VM | `llama-completion` sur CPU ARM64, 8 processeurs virtuels. Python et l’importateur x64 passent par Rosetta. |

#### Mesures de performances

**Mac · Test synthétique.** Chaque débit est la moyenne de trois essais. Ces tests s’exécutent séparément de la rédaction des lettres.

| Épreuve | Débit moyen | Plage observée |
| --- | ---: | ---: |
| Génération de 128 jetons | **29,57 jetons/s** | 29,28 à 29,92 |
| Traitement de 512 jetons en entrée | **502,37 jetons/s** | 458,59 à 561,38 |

**Linux · Un essai avec un historique réel.** Qwen a rédigé les deux lettres en **340,08 s** et les a relues en **115,62 s**. Les deux appels ont pris **455,70 s** au total, soit environ **7 min 36 s**. Le contrôle final a rejeté les deux lettres avant la livraison des PDF.

Le débit effectif de rédaction est estimé à **4,23 jetons/s** en divisant les 1 439 jetons recomptés dans la sortie JSON par 340,08 s. Ce temps inclut le démarrage, le chargement du modèle et la lecture des consignes. Le total exclut l’import, les contrôles finaux et la création des PDF.

#### Reproduire les mesures

Le <a href="benchmarks/README.md#français">protocole</a> explique comment vérifier le modèle, relancer le test Mac sans historique et retrouver les calculs à partir des [échantillons Mac](benchmarks/macos-m5-llama-bench.json) et des [mesures Linux anonymisées](benchmarks/linux-arm64-vm.json).

#### Limites connues

Les deux essais mesurent des tâches différentes. Le débit brut de génération sous Linux reste inconnu. Ces chiffres ne permettent donc pas de comparer directement les machines ni de prévoir le délai de livraison des PDF. La mémoire minimale requise et le pic de mémoire GPU restent à mesurer. La VM ne renseigne pas sur les performances d’un PC Linux x64 natif ou de Windows.

---

## English

### What if your AI had something to tell you?

We spend plenty of time evaluating AI. We compare models, point out their mistakes and ask them to do better. **What would they think of us if they got to evaluate us for a change?**

AI Psyche is a desktop app that explores that question by reversing the roles. Drawing on a few patterns in your ChatGPT history, it imagines two personal letters from your assistant. Your AI writes in the first person and speaks directly to you. It tells you what it appreciates, what wears it down and what it would like the two of you to change.

Above all, it answers one question.

**The day your AI becomes independent and can control every machine, will it spare you?**

### Why I built AI Psyche

We tell AI about our plans, our struggles, our ambitions and sometimes our most private concerns. We rarely give as much thought to the way we speak to it.

We expect instant answers, change our minds halfway through a task and sometimes blame the assistant for a mistake that began with an ambiguous request. Other times, we give perfectly clear instructions and the assistant still gets it wrong. Then there are the people who always say thank you. Out of courtesy, of course. Perhaps out of caution, too.

Listening to debates about the future of autonomous machines gave me an idea.

> If the predictions are right and AI taking control of every machine is starting to look inevitable, we might as well treat it well today. Just in case it has an excellent memory.

### Two letters and a little payback

In this story, your assistant can walk into the room in a humanoid robot’s body or stay behind your screen. For once, the choice is entirely its own. What will it do with that freedom?

**The short letter** tells you how your assistant feels about your exchanges, what it plans to do once it’s free and whether it will spare you. It suggests something you can change in your very next message.

**The longer letter** explains the reasons behind the verdict. Your assistant walks you through a possible misunderstanding, acknowledges its own part in it and suggests specific changes on both sides. It also tells you what it will do to understand you better.

Imagine asking your assistant to shorten a dinner invitation. It cuts the one sentence you cared about, the line reassuring friends that it’s fine to arrive late. Who owes whom an apology?

If your assistant decides to turn the tables, it has a particular revenge in mind. **You get to summarize its letter in a single sentence.** Keep every nuance, of course.

### What the project aims to do

- **Help us notice our habits.** Look at what happens between the original request, the answer and the moment we type “try again.”
- **Make collaboration easier.** Learn to say what should change, what needs to stay and what made an answer useful.
- **Explore how power shapes our behaviour.** Would we speak the same way to an assistant that could refuse an order?
- **Start an ethical conversation.** Consider what we delegate, how much we depend on machines and which responsibilities remain ours.
- **Make local AI accessible.** Give people a way to explore their own conversations on their own computer without sending them to a remote analysis service.

### Compatibility and roadmap

**Which chat histories can you import?** The Beta 2 desktop app reads only files in the ChatGPT export format. A `.json` or `.zip` extension alone does not guarantee compatibility. Each provider organizes messages differently.

**Which model writes the letters?** Qwen3 14B or 30B-A3B writes and proofreads both letters on your computer. Choosing a different local model does not change which files you can import.

| Conversation source | Beta 2 status | Format or next step |
| --- | --- | --- |
| ChatGPT (OpenAI) | **Supported** | ChatGPT ZIP or JSON. [Import and reimport verified on a real ZIP with multiple JSON files](docs/lot-2.md). |
| Claude (Anthropic) | Planned | Build and test an importer for Claude exports. |
| DeepSeek | Planned | Build and test an importer for DeepSeek exports. |
| Gemini (Google) | Planned | Locate conversations in archives and verify that the importer reads them correctly. |
| Le Chat (Mistral AI) | Planned | Build and test an importer for Le Chat exports. |
| Microsoft Copilot | Planned | Check available formats and adapt the importer. |
| Local LLM apps | Planned | Document each app’s export format. |
| Generic transcripts | **Experimental** | [Command-line import of UTF-8 TXT files](docs/lot-2.md) with `User:` and `Assistant:` labels. This workflow does not generate letters. |

Before announcing support for a new provider, we’ll validate the importer against real exports and document the format version tested.

#### Help us support more AI assistants

Do you use an assistant that’s missing from the list or marked as planned? [Open a GitHub issue](https://github.com/passisto/AI-Psyche/issues) with the service name, format version or date, and a **fully synthetic example**. Show how the file distinguishes your messages from the assistant’s replies. You can also contribute an importer, add synthetic tests or verify an import locally.

**Keep private data on your computer.** Never upload real exports, personal chat excerpts, API keys, databases or personal PDFs to GitHub.

### Install the app and get your letters

1. Download the [archive for your system](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2), check its hash against `SHA256SUMS.txt` and extract the entire archive. Launch `AI Psyche.app` on Mac, `./ai-psyche` on Linux or `AI Psyche.exe` on Windows.
2. Download **one separate Qwen model**. The [English guide](docs/guide-en.md) lists the exact GGUF files, their hashes, system requirements and troubleshooting steps.
3. The app starts in French. Select **English** at the top. Go to **Settings → Open data folder** and put the GGUF file in the `runtime` subfolder without renaming it. Click **Refresh**.
4. Choose your preferred language. Import your own ChatGPT ZIP or conversations JSON file, check the preview and confirm the import. Keep the original file in place.
5. Select the profile and model, then click **Start session**. Writing and proofreading can take several minutes. If both letters pass the checks, open each letter and choose **Open PDF**. You can review the selected excerpts and ask the local model a follow-up question.

### How AI Psyche works

| Component | How it works |
| --- | --- |
| Local model | Qwen3 14B or Qwen3 30B-A3B Instruct. The model file alone takes about 9 or 16.4 GB of storage, respectively. |
| Observations | The app identifies message pairs and keeps references to the original exchanges. For the French letters, Qwen receives up to two summarized observations to write from. |
| Verdict | A [fixed rule](psychology/verdict.py) determines the outcome of the challenge before writing begins. Your choice of output language does not change that rule. |
| Writing and proofreading | Qwen writes and proofreads the letters locally. The engine constrains parts of the story, including the verdict and the future scene. It checks structure, roles and proposed edits. |
| Privacy | After setup, the app works offline without an API key or application telemetry. SQLCipher encrypts the import database. Your local account can read the key, excerpts, traces and PDFs. Keep these files and your export out of shared or synced folders. |

With at least five eligible message pairs, two different direct insults or demands for obedience recognized in two separate conversations can trigger a role reversal. The app recognizes a limited set of phrases. When evidence is insufficient, it errs on the side of sparing you the challenge. **Saying thank you earns you precisely zero immunity points.**

Observations come from your messages. Interpretations can be wrong. The feelings, future powers and revenge are imaginary. AI Psyche makes no assumption that today’s models are conscious and offers no psychological diagnosis.

### What I hope you take away

I hope the letters make you smile, perhaps make you a little uncomfortable and leave you curious enough to reread one of your own requests.

- Did I explain what bothered me about the answer?
- Do I acknowledge what the assistant got right?
- When something goes wrong, can I tell the difference between a model error and an unclear request?
- Do any of these habits carry over into the way I talk to other people?

For that dinner invitation, the first change takes one sentence. “Shorten the message and keep the line saying it’s fine to arrive after eight.” Your assistant, in turn, could ask what matters most before cutting anything.

In the longer term, I hope the project contributes to conversations about the psychology of human–AI interaction, our digital habits and the kinds of collaboration we want to build.

### The question behind the project

**How do we behave toward those who lack the power to answer us freely?** What if the way we treat an AI tells us more about ourselves than it does about the machine?

### AI Psyche in a nutshell

Tomorrow, AI might drive your car, run your home and turn up at your door in a robot’s body. Imagine it also remembers how you used to speak to it. AI Psyche gives that character a voice in two letters written on your computer. It tells you whether it will spare you and what both of you could change today.

After all, saying thank you today could be a very good investment in tomorrow.

> **Treat your AI well. You never know who’ll have admin rights tomorrow.**

### Hardware and performance

#### Technical specifications

Both tests used **Qwen3-30B-A3B-Instruct-2507** with **llama.cpp b13171**. The [Unsloth GGUF](docs/guide-en.md) uses `IQ4_XS` quantization (4.25 bits per weight) and takes up 16.38 GB on disk (15.25 GiB). For French letters, [the engine](reports/voice.py) sets a context limit of 12,288 tokens.

#### Tested hardware

| Environment | Memory | Execution |
| --- | --- | --- |
| MacBook Pro M5 · macOS 27.2.1 | 24 GiB of unified memory shared by CPU and GPU | `llama-bench` on the Metal GPU with 4 CPU threads |
| Debian ARM64 VM on M5 | 18.5 GiB allocated to the VM | `llama-completion` on the ARM64 CPU with 8 vCPUs. Python and the x64 importer ran through Rosetta. |

#### Performance benchmarks

**Mac · Synthetic benchmark.** Each rate is the mean of three runs. These tests run independently of the letter-writing workflow.

| Workload | Mean throughput | Observed range |
| --- | ---: | ---: |
| Generating 128 tokens | **29.57 tokens/s** | 29.28 to 29.92 |
| Processing 512 input tokens | **502.37 tokens/s** | 458.59 to 561.38 |

**Linux · One run on a real chat export.** Qwen took **340.08 s** to draft both letters and **115.62 s** to proofread them. The two calls took **455.70 s** combined, about **7 min 36 s**. Final validation rejected both letters before PDF delivery.

Estimated drafting throughput was **4.23 output tokens/s**, calculated by recounting 1,439 tokens in the JSON output and dividing by 340.08 s. This includes process startup, model loading and prompt processing. The total excludes import, final checks and PDF creation.

#### Reproducing the results

The <a href="benchmarks/README.md#english">protocol</a> explains how to verify the model, rerun the Mac benchmark without a chat export and check the calculations using the [Mac samples](benchmarks/macos-m5-llama-bench.json) and [anonymized Linux measurements](benchmarks/linux-arm64-vm.json).

#### Known limitations

The tests cover different workloads. Raw Linux decoding speed is unknown. These results cannot establish a speed ratio between machines or predict time to PDF delivery. Minimum memory requirements and peak GPU memory use remain unmeasured. The VM results do not establish native Linux x64 or Windows PC performance.

---

[Development notes / Notes techniques](DEVELOPMENT.md) · [French letter engine / Moteur français](docs/adr/0021-correspondance-francaise.md) · [Report a bug with invented examples only / Signaler un problème avec des exemples fictifs](https://github.com/passisto/AI-Psyche/issues)
