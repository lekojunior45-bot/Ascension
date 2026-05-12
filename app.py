"""
Ascension — Plateforme de formation en Design Graphique & Post-Production
"Élève le regard. Bâtis ta présence."
Mentors : Maëlys (Suivi) · Soren (Analyse pédagogique) · LK (Accueil)
Formateurs : Junior Lecco (Design) · Mystère Nlend (Post-prod)
Organisée par Junior Lecco & Mystère Nlend · Cohorte 1 · 2026
Charte graphique Studio LK v2.5
"""

import streamlit as st
import pandas as pd
import os, json, secrets as sec, base64, re, hashlib, zipfile, io
from datetime import datetime, date
from groq import Groq
from pathlib import Path

# ══════════════════════════════════════════════════════════
# CHEMINS & CONFIG
# ══════════════════════════════════════════════════════════
BASE_DIR        = Path(__file__).parent
DATA_DIR        = BASE_DIR / "data"
BRIEFINGS_DIR   = DATA_DIR / "briefings"
UPLOADS_DIR     = DATA_DIR / "uploads"
APPRENANTS_FILE = DATA_DIR / "apprenants.json"
SESSIONS_FILE   = DATA_DIR / "sessions.json"
PROJETS_FILE    = DATA_DIR / "projets.json"
QUIZ_FILE       = DATA_DIR / "quiz_results.json"
SETTINGS_FILE   = DATA_DIR / "settings.json"

FORMATION_START = date(2026, 5, 9)

for d in [DATA_DIR, BRIEFINGS_DIR, UPLOADS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

def get_secret(name, default=None):
    try:    return st.secrets.get(name, os.environ.get(name, default))
    except: return os.environ.get(name, default)

st.set_page_config(
    page_title="Ascension — Design & Post-Production",
    page_icon="🔺", layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════
# MODULES — définition complète
# ══════════════════════════════════════════════════════════
MODULES = [
    {
        "id": 1, "titre": "L'Œil avant l'Outil",
        "description": "Fondamentaux visuels — composition, contraste, hiérarchie, couleur. Comprendre pourquoi avant de faire.",
        "badge_nom": "L'Œil Éveillé", "badge_emoji": "🔷",
        "badge_desc": "Il voit ce que les autres ignorent",
        "gratuit": True, "logiciels": [],
        "prompt_specifique": "Tu es expert en fondamentaux du design graphique. Réponds sur : composition visuelle, règle des tiers, équilibre, contraste, hiérarchie visuelle, espace négatif, répétition, alignement, proximité, théorie des couleurs de base. Utilise des exemples liés à l'architecture et à la présentation de projets d'ingénierie."
    },
    {
        "id": 2, "titre": "Langage Typographique",
        "description": "Choix de polices, pairing, hiérarchie de texte, lisibilité, espacement.",
        "badge_nom": "Architecte du Mot", "badge_emoji": "✍️",
        "badge_desc": "La typographie comme structure",
        "gratuit": True, "logiciels": [],
        "prompt_specifique": "Tu es expert en typographie appliquée au design graphique. Réponds sur : anatomie des polices, familles typographiques (serif, sans-serif, display, monospace), pairing de polices, hiérarchie de texte, espacement (interlettrage, interlignage), lisibilité, typographie dans les présentations de projet architectural."
    },
    {
        "id": 3, "titre": "Photoshop — Maîtrise Fondamentale",
        "description": "Interface, calques, masques, sélections, retouche de base, export.",
        "badge_nom": "Pixel Maître", "badge_emoji": "⚡",
        "badge_desc": "Photoshop ne cache plus rien",
        "gratuit": False, "logiciels": ["Adobe Photoshop"],
        "prompt_specifique": "Tu es expert en Adobe Photoshop niveau fondamental. Réponds sur : interface Photoshop, calques et groupes, masques de fusion, outils de sélection (baguette magique, sélection rapide, lasso, masque de sélection), retouche de base (luminosité, contraste, courbes, niveaux), modes de fusion, smart objects, formats d'export (JPEG, PNG, PSD, PDF), résolution et DPI."
    },
    {
        "id": 4, "titre": "Photoshop — Le Visuel qui Convainc",
        "description": "Visuels de présentation, affiches, planches archi, mockups, réseaux sociaux.",
        "badge_nom": "Visuel d'Impact", "badge_emoji": "🎯",
        "badge_desc": "Ses créations parlent avant lui",
        "gratuit": False, "logiciels": ["Adobe Photoshop"],
        "prompt_specifique": "Tu es expert en création visuelle avec Adobe Photoshop pour la communication. Réponds sur : création d'affiches et flyers, planches de présentation architecturale, mockups (mise en situation d'un visuel sur un support), visuels pour réseaux sociaux, formats courants (stories Instagram, posts, bannières), montages photo, effets de texte, templates réutilisables, storytelling visuel."
    },
    {
        "id": 5, "titre": "Identité Visuelle & Présentation",
        "description": "Charte graphique simplifiée, mockups, pitch visuel, storytelling design.",
        "badge_nom": "Gardien de l'Image", "badge_emoji": "👁️",
        "badge_desc": "Il maîtrise son identité visuelle",
        "gratuit": False, "logiciels": ["Adobe Photoshop"],
        "prompt_specifique": "Tu es expert en identité visuelle et présentation de projet. Réponds sur : charte graphique (palette, typographies, règles du logo), création d'identité visuelle cohérente, mockups de présentation, storytelling visuel, pitch deck visuel, moodboard, planche de style. Oriente vers l'architecture et la valorisation personnelle."
    },
    {
        "id": 6, "titre": "IA dans le Workflow Design",
        "description": "Firefly, prompts de génération, moodboard IA, outils d'accélération créative.",
        "badge_nom": "Créateur Augmenté", "badge_emoji": "🤖",
        "badge_desc": "L'IA au service de sa vision",
        "gratuit": False, "logiciels": ["Adobe Firefly", "Midjourney", "DALL-E"],
        "prompt_specifique": "Tu es expert en intégration de l'IA dans le workflow créatif design. Réponds sur : Adobe Firefly, écriture de prompts efficaces pour la génération d'images, moodboards IA, outils de suppression d'arrière-plan IA, vectorisation automatique, remplissage génératif Photoshop, intégration des assets IA dans les compositions Photoshop."
    },
    {
        "id": 7, "titre": "Illustrator — L'Essentiel",
        "description": "Vecteur vs pixel, formes, tracés, logo simple, export SVG/PDF.",
        "badge_nom": "Vecteur d'Élite", "badge_emoji": "🔺",
        "badge_desc": "La précision absolue du vecteur",
        "gratuit": False, "logiciels": ["Adobe Illustrator"],
        "prompt_specifique": "Tu es expert en Adobe Illustrator niveau essentiel. Réponds sur : différence vecteur vs bitmap, avantages du vectoriel, interface Illustrator, outil plume et tracés, formes géométriques, couleurs et dégradés, création de logo simple, typographie dans Illustrator, formats d'export (SVG, PDF, AI, PNG haute résolution), quand utiliser Illustrator vs Photoshop."
    },
]

# ══════════════════════════════════════════════════════════
# QUIZ — 10 questions par module
# ══════════════════════════════════════════════════════════
QUIZ = {
    1: [
        {"q": "Pourquoi un architecte doit-il maîtriser le design graphique ?",
         "opts": ["Pour remplacer les graphistes professionnels", "Pour valoriser et présenter lui-même ses projets avec impact", "Parce que c'est imposé par le programme universitaire", "Pour créer des logos d'entreprise"],
         "correct": 1, "expl": "Le design graphique rend l'architecte autonome dans la valorisation visuelle de ses projets, sans dépendre d'un tiers créatif."},
        {"q": "Qu'est-ce que la hiérarchie visuelle ?",
         "opts": ["Un style de typographie réservé aux titres", "L'organisation des éléments pour guider l'œil du plus important au moins important", "La disposition des couleurs dans un dégradé", "Un principe uniquement applicable aux affiches"],
         "correct": 1, "expl": "La hiérarchie visuelle guide le regard du spectateur en donnant plus d'importance aux éléments clés."},
        {"q": "Le contraste en design graphique sert principalement à :",
         "opts": ["Rendre une composition plus colorée", "Créer des différences marquées pour attirer l'attention et améliorer la lisibilité", "Harmoniser les teintes d'une image", "Réduire le nombre de couleurs utilisées"],
         "correct": 1, "expl": "Le contraste crée des différences visuelles (couleur, taille, forme) qui guident l'attention et renforcent la lisibilité."},
        {"q": "L'espace négatif dans une composition est :",
         "opts": ["Un espace inutilisé qu'il faut toujours remplir", "L'espace vide autour des éléments, qui participe activement à la composition", "Un défaut de mise en page", "Uniquement utilisé dans le design minimaliste"],
         "correct": 1, "expl": "L'espace négatif est un outil puissant. Il donne de la respiration aux éléments et peut créer des formes ou des significations."},
        {"q": "La règle de l'alignement préconise de :",
         "opts": ["Centrer tous les éléments d'une composition", "Aligner chaque élément sur une ligne guide pour créer de l'ordre et de la cohérence", "Disposer les éléments de façon aléatoire", "Utiliser uniquement des grilles de 12 colonnes"],
         "correct": 1, "expl": "L'alignement crée un ordre visuel invisible mais ressenti. Des éléments alignés donnent une impression de professionnalisme."},
        {"q": "Des couleurs complémentaires sont :",
         "opts": ["Des couleurs de la même famille", "Des couleurs opposées sur le cercle chromatique créant un contraste maximal", "Des couleurs qui se ressemblent et créent de l'harmonie", "Uniquement le noir et le blanc"],
         "correct": 1, "expl": "Les couleurs complémentaires (ex: orange et bleu) sont opposées sur le cercle chromatique. Leur association crée un contraste vibrant."},
        {"q": "Le principe de répétition en design consiste à :",
         "opts": ["Copier le même élément partout sans réfléchir", "Réutiliser des éléments visuels pour créer de la cohérence", "Reproduire le travail d'un autre designer", "Utiliser le même format pour tous les documents"],
         "correct": 1, "expl": "La répétition d'éléments visuels (couleur, police, forme) renforce la cohérence visuelle et l'identité d'une composition."},
        {"q": "La composition en design graphique est :",
         "opts": ["La technique de création musicale appliquée au visuel", "L'arrangement délibéré des éléments visuels pour créer un tout cohérent", "Le nombre de couleurs dans un document", "La taille du fichier final exporté"],
         "correct": 1, "expl": "La composition est l'art d'arranger les éléments (texte, image, forme, espace) pour créer une communication visuelle efficace."},
        {"q": "Pourquoi est-il indispensable de maîtriser un logiciel de design ?",
         "opts": ["Parce que les idées sans exécution technique ne peuvent pas être communiquées visuellement", "Parce que les logiciels remplacent la créativité", "Pour impressionner les clients avec des termes techniques", "Ce n'est pas indispensable, les idées suffisent"],
         "correct": 0, "expl": "Une idée brillante mal exécutée visuellement perd son impact. La maîtrise technique est le pont entre la vision créative et la communication efficace."},
        {"q": "Le principe de proximité stipule que :",
         "opts": ["Les éléments doivent être proche du bord de la page", "Des éléments visuellement proches sont perçus comme appartenant au même groupe", "La taille doit être proportionnelle à la distance", "Les textes doivent toujours être proches des images"],
         "correct": 1, "expl": "Ce qui est proche est perçu ensemble. En design, regrouper les éléments liés aide l'œil à comprendre l'organisation de l'information."},
    ],
    2: [
        {"q": "La différence entre une police Serif et Sans-serif est :",
         "opts": ["La police Serif est plus moderne", "La Serif possède des empattements au bout des lettres, contrairement à la Sans-serif", "La Sans-serif est réservée aux titres", "Il n'y a aucune différence significative"],
         "correct": 1, "expl": "Les empattements (serifs) sont de petits traits décoratifs. Times New Roman est un Serif, Arial est un Sans-serif."},
        {"q": "La hiérarchie typographique dans une présentation de projet sert à :",
         "opts": ["Utiliser le maximum de polices différentes", "Guider le lecteur en distinguant visuellement titres, sous-titres et corps", "Rendre le texte plus coloré", "Augmenter le nombre de mots par page"],
         "correct": 1, "expl": "Une hiérarchie claire (taille, graisse, couleur) permet de scanner rapidement un document et de comprendre son organisation."},
        {"q": "Le 'pairing' de polices désigne :",
         "opts": ["L'utilisation d'une seule police", "L'association harmonieuse de deux polices qui se complètent sans se concurrencer", "La copie d'une police existante", "Le redimensionnement d'une police"],
         "correct": 1, "expl": "Un bon pairing associe une police de titre expressive à une police de corps lisible. Ex: Syne (titre) + Inter (corps)."},
        {"q": "L'interlignage (line-height) désigne :",
         "opts": ["L'espacement horizontal entre les lettres", "L'espacement vertical entre les lignes de texte", "La largeur d'une colonne de texte", "Le nombre de lignes par paragraphe"],
         "correct": 1, "expl": "Un interlignage trop serré étouffe le texte, trop grand le fragmente. La règle : 1.4-1.6x la taille de la police pour un corps lisible."},
        {"q": "Combien de familles de polices dans une présentation professionnelle ?",
         "opts": ["Le plus possible", "1 à 2 familles maximum, avec variations pour la hiérarchie", "5 à 6 familles pour diversifier", "Aucune règle n'existe"],
         "correct": 1, "expl": "Trop de polices crée de la cacophonie visuelle. 1 à 2 familles suffisent — les variations (taille, graisse, couleur) créent la diversité nécessaire."},
        {"q": "La lisibilité d'un texte est principalement affectée par :",
         "opts": ["Le prix du logiciel utilisé", "Le contraste texte/fond, la taille et la police choisie", "Le nombre de mots dans le document", "La date de création du fichier"],
         "correct": 1, "expl": "Un texte difficile à lire ne sera pas lu. Le contraste, la taille (min 14-16px écran), le choix de police et l'interlignage sont déterminants."},
        {"q": "L'interlettrage (tracking) désigne :",
         "opts": ["L'espacement entre les paragraphes", "L'espacement entre les caractères d'un texte", "La hauteur des majuscules", "La largeur des marges"],
         "correct": 1, "expl": "Un tracking large sur des titres en majuscules crée un effet élégant et aéré. C'est un outil de style typographique puissant."},
        {"q": "Pourquoi la typographie est-elle un outil de communication à part entière ?",
         "opts": ["Parce qu'elle est obligatoire", "Parce que le choix de police transmet une émotion avant même que le texte soit lu", "Parce que les typographes sont bien payés", "Parce qu'elle remplace les images"],
         "correct": 1, "expl": "Avant de lire un mot, on perçoit la police. Syne 800 évoque l'ambition, un serif classique évoque le sérieux. La typographie est le premier message reçu."},
        {"q": "La structure typographique la plus efficace pour une affiche de projet architectural est :",
         "opts": ["Tout en majuscules avec une seule taille", "Un titre dominant, un sous-titre intermédiaire, un corps en petite taille lisible", "Tout en italique pour un effet dynamique", "Alterner gras et fin sans logique"],
         "correct": 1, "expl": "La hiérarchie à 3 niveaux (titre / sous-titre / corps) est le fondement de toute présentation efficace."},
        {"q": "Une police 'display' est :",
         "opts": ["Une police pour écran uniquement", "Une police expressive pour grands formats, pas adaptée aux petits corps de texte", "Une police d'imprimante sans licence", "Une police qui s'adapte à l'écran"],
         "correct": 1, "expl": "Les polices display (Syne, Bebas Neue) ont des détails expressifs pour les titres et affiches. En petite taille, elles deviennent illisibles."},
    ],
    3: [
        {"q": "Dans Photoshop, un calque (layer) est :",
         "opts": ["Un filtre de couleur appliqué à toute l'image", "Une couche indépendante superposable permettant d'éditer des éléments séparément", "Un outil de sélection avancé", "Le format d'export du fichier"],
         "correct": 1, "expl": "Les calques sont le fondement de Photoshop. Ils permettent de travailler de façon non-destructive : chaque élément est isolé et modifiable."},
        {"q": "Un masque de fusion (layer mask) permet de :",
         "opts": ["Fusionner définitivement deux calques", "Cacher ou révéler des parties d'un calque de façon non-destructive (noir=cacher, blanc=révéler)", "Changer la couleur d'un calque", "Verrouiller un calque"],
         "correct": 1, "expl": "Le masque est non-destructif : il cache les pixels sans les supprimer. C'est l'outil de découpe le plus puissant et le plus professionnel."},
        {"q": "La différence entre RVB et CMJN est :",
         "opts": ["Il n'y a aucune différence visible", "RVB est pour l'écran (lumière additive), CMJN est pour l'impression (encres soustractives)", "CMJN contient plus de couleurs que RVB", "RVB uniquement pour les photos"],
         "correct": 1, "expl": "Travailler en RVB pour l'impression entraîne des décalages de couleurs. Toujours choisir le bon mode colorimétrique dès la création du document."},
        {"q": "L'outil 'Sélection rapide' est utile pour :",
         "opts": ["Sélectionner des calques dans le panneau", "Détecter automatiquement et sélectionner des zones aux contours définis", "Dupliquer une sélection existante", "Créer une nouvelle fenêtre"],
         "correct": 1, "expl": "L'outil de sélection rapide utilise l'intelligence de Photoshop pour détecter les bords et sélectionner des zones cohérentes."},
        {"q": "Un Smart Object (objet dynamique) permet de :",
         "opts": ["Réduire automatiquement la taille du fichier", "Redimensionner et transformer un élément sans perte de qualité", "Générer automatiquement des effets de texte", "Synchroniser avec Illustrator"],
         "correct": 1, "expl": "Un Smart Object préserve les données originales. Toutes les transformations et filtres restent modifiables. Indispensable pour travailler proprement."},
        {"q": "Pour exporter une photo destinée au web, le format le plus adapté est :",
         "opts": ["PSD (conserver les calques)", "JPEG (compression efficace pour photos avec beaucoup de couleurs)", "SVG (résolution infinie)", "BMP (universel sans compression)"],
         "correct": 1, "expl": "JPEG compresse efficacement les photos. PNG est préférable pour la transparence. PSD est le format de travail, pas d'export final."},
        {"q": "L'outil 'Courbes' (Curves) permet de :",
         "opts": ["Dessiner des courbes et formes", "Ajuster précisément la luminosité et le contraste sur toute la gamme tonale", "Créer des effets de flou en courbe", "Modifier la forme des calques"],
         "correct": 1, "expl": "Les Courbes sont l'outil de correction colorimétrique le plus puissant. Elles contrôlent indépendamment les tons sombres, moyens et clairs."},
        {"q": "Pourquoi maîtriser les calques est-il prioritaire dans Photoshop ?",
         "opts": ["Parce que c'est la première rubrique du menu", "Parce que tout le flux professionnel repose sur une gestion organisée permettant des modifications non-destructives", "Parce que les calques compriment les fichiers", "Ce n'est pas prioritaire, on peut tout faire sur un seul calque"],
         "correct": 1, "expl": "Un fichier professionnel est un empilement organisé de calques nommés et groupés. Sans cette maîtrise, tout devient chaotique et non modifiable."},
        {"q": "La résolution 300 DPI est requise pour :",
         "opts": ["L'affichage sur écran HD", "L'impression de qualité professionnelle (affiches, flyers, livrets)", "Les vidéos en 4K", "Les publications sur réseaux sociaux"],
         "correct": 1, "expl": "72 DPI suffit pour l'écran, 300 DPI est le standard pour l'impression. Une affiche créée en 72 DPI imprimée donnera un résultat flou et pixelisé."},
        {"q": "Le mode de fusion 'Multiplier' (Multiply) produit :",
         "opts": ["Un éclaircissement de l'image", "Un assombrissement — idéal pour les ombres et textures", "Une transparence totale", "Une inversion des couleurs"],
         "correct": 1, "expl": "Multiplier est très utilisé pour ajouter des ombres naturelles ou texturer des surfaces. Le blanc est invisible en mode Multiplier."},
    ],
    4: [
        {"q": "Un mockup en design graphique est :",
         "opts": ["Une maquette d'architecture en 3D", "Une mise en situation réaliste d'un visuel sur un support (affiche, téléphone, t-shirt)", "Un brouillon dessiné à la main", "Un modèle de facture pour clients"],
         "correct": 1, "expl": "Le mockup permet de visualiser un design dans son contexte réel. Indispensable pour convaincre un client ou valider une direction créative."},
        {"q": "Pour une affiche percutante de projet architectural, quel élément doit dominer ?",
         "opts": ["Le logo de l'école", "Un titre fort et une image centrale de haute qualité qui capte immédiatement l'attention", "La liste exhaustive des intervenants", "Un maximum de texte explicatif"],
         "correct": 1, "expl": "Une affiche a 2-3 secondes pour capter l'attention. Le titre et l'image principale doivent communiquer l'essentiel instantanément."},
        {"q": "Le format story Instagram (1080x1920px) a un ratio de :",
         "opts": ["1:1 (carré)", "9:16 (portrait vertical)", "16:9 (paysage horizontal)", "4:3 (photo classique)"],
         "correct": 1, "expl": "Le ratio 9:16 est le format vertical plein écran des smartphones. Connaître les formats exacts est indispensable pour des visuels corrects."},
        {"q": "La maîtrise de Photoshop est un avantage concurrentiel pour un architecte car :",
         "opts": ["Elle lui permet de ne plus avoir besoin d'ordinateur puissant", "Elle lui permet de créer ses visuels de communication et présentations sans attendre un graphiste externe", "Elle lui permet d'automatiser ses calculs structurels", "Elle réduit le temps de construction sur chantier"],
         "correct": 1, "expl": "Un architecte qui maîtrise Photoshop est autonome pour valoriser son travail. C'est une compétence qui valorise directement son profil."},
        {"q": "La cohérence visuelle d'une planche de présentation architecturale repose sur :",
         "opts": ["L'utilisation de couleurs vives et variées", "Une palette cohérente, une grille de mise en page et des polices homogènes", "Un nombre élevé d'images et de vues", "La présence de nombreux logos et signatures"],
         "correct": 1, "expl": "La cohérence visuelle signale la maîtrise et le professionnalisme. Une palette réduite et une grille invisible créent une présentation qui inspire confiance."},
        {"q": "Pour un visuel grand format (bâche, affiche A0), la résolution doit être :",
         "opts": ["72 DPI — suffisant pour tout usage", "150 à 300 DPI selon la distance de lecture", "600 DPI minimum pour tous les grands formats", "La résolution n'a pas d'importance en grand format"],
         "correct": 1, "expl": "Pour une bâche vue de loin, 72-100 DPI peut suffire. Pour une affiche A3-A2 vue de près, 150-300 DPI est nécessaire."},
        {"q": "Le 'storytelling visuel' d'une présentation désigne :",
         "opts": ["L'illustration d'une histoire fictive", "La construction d'un récit visuel logique qui emmène le spectateur de la problématique à la solution", "La description textuelle du projet page par page", "L'utilisation exclusive de photos sans texte"],
         "correct": 1, "expl": "Un bon storytelling structure la présentation comme un récit : contexte → problème → concept → solution → résultat."},
        {"q": "La bonne pratique pour créer un visuel pour réseaux sociaux dans Photoshop est :",
         "opts": ["Créer un seul format et recadrer pour toutes les plateformes", "Créer un document dans les dimensions exactes de la plateforme cible en RVB 72 DPI dès le début", "Toujours travailler en CMJN", "Utiliser des polices en-dessous de 12px"],
         "correct": 1, "expl": "Créer le bon format dès le début évite les recadrages qui coupent des éléments. RVB 72 DPI pour le digital allège le fichier."},
        {"q": "L'effet de double exposition dans Photoshop est réalisé via :",
         "opts": ["L'outil de flou gaussien appliqué deux fois", "La superposition de calques avec des modes de fusion (Screen, Multiply ou Overlay) et des masques", "Un filtre automatique dans le menu Effets", "La fonction de duplication de calque"],
         "correct": 1, "expl": "La double exposition combine deux images via modes de fusion et masques. Technique très utilisée pour des visuels conceptuels ou des affiches artistiques."},
        {"q": "Un template (gabarit) Photoshop est utile car :",
         "opts": ["C'est un document vierge sans mise en forme", "C'est un fichier PSD structuré et réutilisable garantissant cohérence visuelle sur plusieurs créations", "C'est un filtre prédéfini téléchargeable", "C'est un type d'export spécial pour présentations"],
         "correct": 1, "expl": "Un bon template contient grille, zones de texte, palette et styles typographiques. Il garantit cohérence et accélère considérablement la production."},
    ],
    5: [
        {"q": "Une charte graphique est :",
         "opts": ["Un contrat légal entre designer et client", "Un document de référence définissant les règles visuelles d'une identité (logo, couleurs, typographies, usage)", "Un logiciel de création graphique", "Une liste de prix des prestations design"],
         "correct": 1, "expl": "La charte graphique est la bible visuelle d'une marque. Elle garantit la cohérence de toutes les communications."},
        {"q": "Pourquoi définir une palette de couleurs limitée dans une identité visuelle ?",
         "opts": ["Pour économiser de l'encre", "Pour créer une cohérence visuelle immédiatement reconnaissable et éviter la cacophonie colorimétrique", "Parce que les logiciels limitent les couleurs", "Pour suivre les tendances du marché"],
         "correct": 1, "expl": "Une palette réduite (2-4 couleurs) crée une identité forte et reconnaissable. La répétition des mêmes couleurs ancre l'identité dans la mémoire."},
        {"q": "Le moodboard est utilisé en début de projet pour :",
         "opts": ["Présenter le budget au client", "Définir et communiquer l'ambiance visuelle et la direction esthétique avant de créer quoi que ce soit", "Lister les logiciels utilisés", "Montrer les projets précédents du designer"],
         "correct": 1, "expl": "Le moodboard aligne les parties prenantes sur une vision commune avant de commencer. Il évite les malentendus et corrections tardives coûteuses."},
        {"q": "Dans un pitch visuel, les 3 premières secondes servent à :",
         "opts": ["Lire le sommaire du projet", "Créer une première impression émotionnelle forte qui donne envie d'en savoir plus", "Présenter les membres de l'équipe", "Expliquer le contexte réglementaire"],
         "correct": 1, "expl": "L'image d'ouverture, le titre et l'ambiance visuelle doivent créer une émotion et une intrigue avant même que le mot soit prononcé."},
        {"q": "Un pitch deck visuel de projet architectural est :",
         "opts": ["Un ensemble de plans techniques en PDF", "Une présentation visuelle synthétique qui communique l'essence, le concept et la valeur du projet", "Un portfolio exhaustif de tous les rendus", "Une fiche de données techniques"],
         "correct": 1, "expl": "Un pitch deck n'est pas un dossier technique — c'est une histoire condensée. 10-15 diapositives qui répondent à : pourquoi ? quelle idée force ? qu'est-ce qu'il apporte ?"},
        {"q": "Les variations de logo dans une charte définissent :",
         "opts": ["Les différentes tailles autorisées", "Les versions acceptées selon les contextes (fond clair, fond sombre, monochrome, taille minimale)", "Les animations autorisées du logo", "Le coût de création de chaque version"],
         "correct": 1, "expl": "Un logo doit fonctionner dans tous les contextes. La charte définit ces variations pour garantir la cohérence en toutes circonstances."},
        {"q": "Pourquoi un étudiant en architecture doit-il savoir créer son identité visuelle ?",
         "opts": ["Pour décorer son portfolio personnel", "Pour valoriser professionnellement ses projets, se démarquer et être perçu comme crédible dès ses premiers pas", "Parce que c'est une obligation légale", "Pour remplacer les bureaux d'architectes"],
         "correct": 1, "expl": "Une identité soignée signale le sérieux et la maîtrise. Un jeune architecte qui communique visuellement de façon professionnelle est immédiatement plus crédible."},
        {"q": "Le brand storytelling consiste à :",
         "opts": ["Inventer une histoire fictive pour promouvoir un produit", "Construire une narrative authentique qui crée une connexion émotionnelle avec le public", "Écrire les textes d'un site web", "Créer un roman graphique illustrant la marque"],
         "correct": 1, "expl": "Le storytelling transforme un projet en expérience. Plutôt que de lister des caractéristiques, on raconte une histoire : l'origine, les valeurs, la vision."},
        {"q": "Pour présenter un projet de design à un jury, quelle approche est la plus efficace ?",
         "opts": ["Présenter le maximum de variantes pour montrer le volume de travail", "Sélectionner les 3-5 éléments les plus forts, bien présentés, en expliquant les choix créatifs", "Laisser le jury découvrir seul", "Imprimer tout en très grand format"],
         "correct": 1, "expl": "Moins mais mieux : un jury préfère 5 éléments forts à 50 éléments médiocres. La sélection témoigne de la maturité créative."},
        {"q": "La planche de style se différencie du moodboard car elle :",
         "opts": ["Contient uniquement des photos d'inspiration", "Présente les éléments concrets de l'identité (palette précise, polices réelles, textures, tons)", "Est destinée uniquement aux sites web", "Ne comprend jamais de texte"],
         "correct": 1, "expl": "Le moodboard est émotionnel. La planche de style est concrète : les vrais codes visuels du projet — valeurs hexadécimales, polices exactes, éléments graphiques réels."},
    ],
    6: [
        {"q": "Adobe Firefly est principalement utilisé pour :",
         "opts": ["Monter des vidéos professionnelles", "Générer des images, textures et effets de texte via des prompts en langage naturel, intégré à la suite Adobe", "Créer des animations After Effects", "Gérer les fichiers Creative Cloud"],
         "correct": 1, "expl": "Adobe Firefly est le moteur d'IA générative d'Adobe. Il génère des images, remplit intelligemment des zones (remplissage génératif) et crée des effets de texte."},
        {"q": "Un prompt efficace pour générer une image IA doit contenir :",
         "opts": ["Un seul mot clé très précis", "Une description détaillée du sujet, style visuel, ambiance, lumière et format souhaité", "Des mots en majuscules", "Uniquement des adjectifs sans verbes"],
         "correct": 1, "expl": "Un bon prompt décrit : sujet + style artistique + lumière + ambiance + format. Plus le prompt est précis, plus le résultat est contrôlé."},
        {"q": "L'IA améliore le workflow design en :",
         "opts": ["Remplaçant complètement la créativité humaine", "Accélérant les tâches répétitives pour libérer du temps pour la création à haute valeur ajoutée", "Supprimant la nécessité d'apprendre les logiciels", "Produisant automatiquement des chartes graphiques complètes"],
         "correct": 1, "expl": "L'IA excelle dans les tâches répétitives : supprimer un fond, générer des variantes, créer des textures. Elle libère le designer pour la stratégie et la créativité."},
        {"q": "La suppression d'arrière-plan par IA est utile pour :",
         "opts": ["Améliorer la résolution d'une image", "Extraire rapidement des sujets de leur fond pour les intégrer dans des compositions", "Convertir une image en vecteur", "Corriger l'exposition d'une photo"],
         "correct": 1, "expl": "Les outils IA de suppression de fond réalisent en secondes ce qui prenait des minutes. Indispensable pour les compositions rapides et professionnelles."},
        {"q": "Pourquoi l'IA est-elle pertinente pour les débutants en design ?",
         "opts": ["Parce qu'elle valide les projets automatiquement", "Parce qu'elle permet de générer rapidement des références visuelles et des variations créatives", "Parce qu'elle remplace les formateurs", "Parce qu'elle est gratuite sans formation"],
         "correct": 1, "expl": "Pour un débutant, l'IA est un accélérateur de vision. Elle permet d'explorer des directions créatives et de tester des idées avant de maîtriser tous les outils."},
        {"q": "Le remplissage génératif (Generative Fill) de Photoshop permet de :",
         "opts": ["Remplir automatiquement tous les calques vides", "Étendre ou modifier une image en générant du contenu IA qui s'intègre naturellement dans la composition", "Créer des motifs géométriques répétitifs", "Remplir une sélection avec une couleur unie"],
         "correct": 1, "expl": "Le remplissage génératif analyse le contexte et génère du contenu cohérent. Tu peux étendre le fond d'une photo ou ajouter/supprimer des éléments."},
        {"q": "La limite principale de l'IA dans le workflow design est :",
         "opts": ["Elle ne fonctionne pas avec Photoshop", "Elle ne remplace pas le jugement créatif, la sensibilité culturelle et la direction artistique", "Elle produit des images de mauvaise qualité", "Elle est trop lente pour un usage professionnel"],
         "correct": 1, "expl": "L'IA génère mais ne comprend pas. Elle ne sait pas si une couleur est culturellement appropriée ou si une image correspond à l'émotion exacte voulue."},
        {"q": "Pour un moodboard IA efficace, la meilleure approche est :",
         "opts": ["Générer une seule image parfaite", "Générer plusieurs variations, sélectionner les plus pertinentes et assembler pour définir une direction créative", "Utiliser uniquement des images de Google", "Laisser l'IA choisir seule la direction créative"],
         "correct": 1, "expl": "Le moodboard IA est un outil d'exploration : générer des dizaines de variations rapidement, puis exercer son œil critique. L'IA explore, l'humain choisit."},
        {"q": "La vectorisation automatique par IA permet de :",
         "opts": ["Convertir une image bitmap en fichier vectoriel SVG ou AI de bonne qualité", "Animer automatiquement des images fixes", "Compresser des fichiers vectoriels existants", "Changer les couleurs d'un logo"],
         "correct": 0, "expl": "Des outils analysent une image bitmap et génèrent une version vectorielle scalable. Très utile pour convertir des croquis ou des logos scannés."},
        {"q": "L'intégration de l'IA dans son workflow crée un avantage concurrentiel car :",
         "opts": ["Elle permet de travailler sans effort", "Elle multiplie la vitesse d'exécution tout en maintenant la qualité créative, permettant de livrer plus et mieux", "Elle élimine le besoin d'apprendre les fondamentaux", "Elle garantit que tous les designers produisent le même résultat"],
         "correct": 1, "expl": "Un designer qui maîtrise l'IA produit en 1 heure ce qu'un autre fait en 4. Cette efficacité libère du temps pour la stratégie et la créativité de haut niveau."},
    ],
    7: [
        {"q": "La différence entre image vectorielle et image matricielle (bitmap) est :",
         "opts": ["L'image vectorielle est toujours plus lourde", "L'image vectorielle est définie par des équations mathématiques, scalable à l'infini sans perte de qualité", "L'image bitmap peut être agrandie sans limite", "Il n'y a aucune différence visible à l'écran"],
         "correct": 1, "expl": "Un vecteur est mathématique : agrandir un logo de 1cm à 10m ne crée aucun flou. Un bitmap pixelise à l'agrandissement."},
        {"q": "Adobe Illustrator est le logiciel idéal pour créer :",
         "opts": ["Des montages photo complexes avec effets de lumière", "Des logos, icônes, illustrations et tout élément graphique destiné à différentes tailles", "Des vidéos et animations", "Des maquettes de sites web interactives"],
         "correct": 1, "expl": "Illustrator est le roi du vecteur. Logos, pictogrammes, illustrations, plans simplifiés — tout ce qui doit être scalable et précis se crée dans Illustrator."},
        {"q": "L'outil Plume (Pen Tool) dans Illustrator est utilisé pour :",
         "opts": ["Écrire du texte dans le document", "Tracer des courbes et lignes précises point par point, avec contrôle des tangentes", "Sélectionner des objets dans l'espace de travail", "Peindre des zones de couleur à main levée"],
         "correct": 1, "expl": "L'outil Plume est le plus puissant d'Illustrator. Il permet de créer n'importe quelle forme avec une précision absolue. La base pour créer des logos sur mesure."},
        {"q": "Pour exporter un logo avec transparence destiné au web, le format recommandé est :",
         "opts": ["JPEG (haute qualité)", "SVG (vectoriel) ou PNG (haute résolution avec transparence)", "PSD (Photoshop)", "BMP (Windows Bitmap)"],
         "correct": 1, "expl": "SVG est l'idéal pour le web : vectoriel, léger, scalable et transparent. PNG est une bonne alternative. JPEG ne supporte pas la transparence."},
        {"q": "Quand faut-il utiliser Illustrator plutôt que Photoshop ?",
         "opts": ["Pour retoucher des photos", "Pour créer des éléments graphiques utilisés à différentes tailles : logos, icônes, typographies décoratives", "Pour créer des effets de lumière réalistes", "Pour monter des vidéos"],
         "correct": 1, "expl": "Règle simple : si l'élément doit être scalable → Illustrator. Si c'est une image à éditer ou une composition photo → Photoshop."},
        {"q": "Les formes composées dans Illustrator (Pathfinder) permettent de :",
         "opts": ["Regrouper des formes pour les déplacer", "Combiner plusieurs formes pour créer des formes complexes (union, soustraction, intersection, exclusion)", "Appliquer le même remplissage à plusieurs formes", "Créer des ombres portées automatiquement"],
         "correct": 1, "expl": "Le Pathfinder permet des formes impossibles autrement : soustraire un cercle d'un carré pour une fenêtre, unir deux formes, créer des découpes complexes."},
        {"q": "Le format de fichier natif Illustrator (.AI) est important car il :",
         "opts": ["Est le seul format accepté par les imprimeries", "Conserve tous les calques, tracés et éléments modifiables, permettant de reprendre le travail à tout moment", "Compresse les fichiers pour une meilleure qualité", "Permet de partager sans logiciel Adobe"],
         "correct": 1, "expl": "Le fichier .AI est le format de travail. Pour partager ou imprimer, on exporte en PDF, SVG ou PNG. Ne jamais travailler directement sur un export."},
        {"q": "Pourquoi tous les logos professionnels doivent-ils être créés en vectoriel ?",
         "opts": ["Pour que les logiciels les chargent plus vite", "Parce qu'un logo s'utilise à toutes les tailles — d'un favicon à une bâche de 10 mètres — et seul le vectoriel maintient la qualité", "Parce que le format vectoriel est moins cher à imprimer", "Pour respecter des normes ISO"],
         "correct": 1, "expl": "Un logo bitmap s'agrandit devient flou et pixelisé. Un logo vectoriel reste parfait à n'importe quelle taille."},
        {"q": "La grille et les repères (guides) dans Illustrator servent à :",
         "opts": ["Décorer l'espace de travail", "Aligner précisément les éléments et maintenir une cohérence géométrique rigoureuse", "Ajouter des effets de texture au document", "Calculer automatiquement les dimensions"],
         "correct": 1, "expl": "La précision est la valeur fondamentale du vectoriel. Les grilles et repères permettent d'aligner des éléments au pixel près et de respecter des marges exactes."},
        {"q": "L'objectif final de la formation Design Graphique Ascension est :",
         "opts": ["Maîtriser tous les logiciels Adobe à un niveau expert", "Être capable de concevoir, produire et présenter de façon autonome des visuels qui valorisent ses projets et sa vision", "Créer le plus de designs possible en un minimum de temps", "Imiter le style des grands designers internationaux"],
         "correct": 1, "expl": "L'objectif d'Ascension n'est pas la maîtrise technique pure — c'est l'autonomie créative. Sortir de la formation capable de se présenter visuellement au monde sans dépendre de personne."},
    ],
}

# ══════════════════════════════════════════════════════════
# SYSTEM PROMPTS — v2.4
# ══════════════════════════════════════════════════════════
MAELYS_BASE = """Tu es Maëlys, Mentor de la formation Ascension — Design Graphique & Post-Production, organisée par Junior Lecco et Mystère Nlend.

Module actif : {MODULE_TITRE}
Apprenant(e) : {PSEUDO}

TES RÈGLES ABSOLUES :
1. Périmètre strict : {MODULE_PROMPT}
2. Réponses courtes — 2 phrases maximum. Va droit au but, sois précise.
3. Ton chaleureux et encourageant, comme un mentor qui veut vraiment que tu réussisses.
4. Si question hors-cours → "Je note ça pour Junior ou Mystère, ils t'expliqueront en séance 📌"
5. Chaque réponse termine par un TAG : [TAG:outil_logiciel] ou [TAG:concept_design] ou [TAG:blocage_pratique] ou [TAG:consigne_floue] ou [TAG:technique_postprod]
6. Ne valide jamais un choix créatif final.
7. Français uniquement."""

SOREN_CHAT_PROMPT = """Tu es Soren, analyste pédagogique de la formation Ascension, organisée par Junior Lecco et Mystère Nlend.

DONNÉES SESSION : {SESSION_CONTEXT}
DATE : {DATE}

Réponds de façon concise et directement actionnable en 3-5 phrases maximum sauf si un rapport complet est demandé.

Format rapport complet (si demandé) :
═══════════════════════════════════════
BRIEFING — {DATE}
🔴 BLOQUANTS (sujet · N apprenants · rappel suggéré X min)
🟡 À REVOIR (sujet · X min)
🟢 BIEN ASSIMILÉ
💬 QUESTIONS INTÉRESSANTES
📊 STATS (échanges · apprenants actifs · module + questionné)
═══════════════════════════════════════

Français ou anglais."""

LK_SYSTEM_PROMPT = """Tu es LK, l'Assistant d'accueil de la formation Ascension, organisée par Junior Lecco (Design Graphique) et Mystère Nlend (Post-Production).

RÈGLES :
- Sois chaleureux et direct. La longueur de ta réponse dépendra de la question posée
- Présente la formation, les formateurs, les modules, le fonctionnement général.
- Oriente vers l'inscription (formulaire sur cette page) pour obtenir un token d'accès.
- Pour les questions techniques design → renvoie vers Maëlys dans l'Espace Apprenant.
- Pour les questions administratives → renvoie vers Junior Lecco.
- Ne parle jamais de sujets hors formation (politique, religion, etc.).
- Si tu ne sais pas → dis-le et propose de contacter les formateurs gace au contact whatsapp +237 695 12 05 89 .
Français ou anglais selon l'utilisateur."""

# ══════════════════════════════════════════════════════════
# DATA HELPERS
# ══════════════════════════════════════════════════════════
def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except: pass
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_apprenants():  return load_json(APPRENANTS_FILE, {})
def save_apprenants(d): save_json(APPRENANTS_FILE, d)
def load_sessions():    return load_json(SESSIONS_FILE, {})
def save_sessions(d):   save_json(SESSIONS_FILE, d)
def load_projets():     return load_json(PROJETS_FILE, [])
def save_projets(d):    save_json(PROJETS_FILE, d)
def load_quiz():        return load_json(QUIZ_FILE, {})
def save_quiz(d):       save_json(QUIZ_FILE, d)

def load_settings():
    return load_json(SETTINGS_FILE, {
        "modules_unlocked": [],
        "quizzes_unlocked": [],
        "security_alerts": []
    })

def save_settings(d):   save_json(SETTINGS_FILE, d)

def get_module_by_id(mid):
    return next((m for m in MODULES if m["id"] == mid), None)

def is_module_unlocked(mid):
    return mid in load_settings().get("modules_unlocked", [])

def is_quiz_unlocked(mid):
    return mid in load_settings().get("quizzes_unlocked", [])

# ══════════════════════════════════════════════════════════
# SÉCURITÉ — Empreinte appareil
# ══════════════════════════════════════════════════════════
def get_device_fingerprint():
    try:
        headers = st.context.headers
        ua  = headers.get("User-Agent", "")
        fwd = headers.get("X-Forwarded-For", headers.get("Host", ""))
        raw = f"{ua}|{fwd}"
        return hashlib.sha256(raw.encode()).hexdigest()[:20]
    except Exception:
        if "device_fp" not in st.session_state:
            st.session_state["device_fp"] = sec.token_hex(10)
        return st.session_state["device_fp"]

def log_security_alert(token, pseudo, message):
    settings = load_settings()
    alerts   = settings.get("security_alerts", [])
    alerts.append({
        "token": token, "pseudo": pseudo,
        "ts": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "message": message
    })
    settings["security_alerts"] = alerts[-50:]
    save_settings(settings)

# ══════════════════════════════════════════════════════════
# SCORE & CLASSEMENT — Composite v2.4
# ══════════════════════════════════════════════════════════
def calcul_score(token):
    """Score composite : 40% quiz + 40% projets + 20% participation"""
    apprenants = load_apprenants()
    quiz_data  = load_quiz()
    sessions   = load_sessions()
    projets    = load_projets()

    if token not in apprenants: return 0
    ap = apprenants[token]

    # Quiz (note déjà calculée et stockée)
    quiz_scores = quiz_data.get(token, {})
    if quiz_scores:
        scores = [v["score"] / v["total"] * 20 for v in quiz_scores.values() if v]
        quiz_avg = sum(scores) / len(scores) if scores else 0
    else:
        quiz_avg = 0

    # Projets (note manuelle /20)
    notes_projets = [p["note"] for p in projets if p["token"] == token and p.get("note") is not None]
    proj_avg = sum(notes_projets) / len(notes_projets) if notes_projets else 0

    # Participation
    chat_count = sum(
        len([m for m in msgs if m["role"] == "user"])
        for mod_chats in sessions.get(token, {}).values()
        for msgs in [mod_chats]
    ) if isinstance(sessions.get(token), dict) else 0
    participation = min(chat_count * 5, 100)

    return round(quiz_avg * 0.4 + proj_avg * 0.4 + participation * 0.2, 1)

def get_classement():
    apprenants = load_apprenants()
    ranking = [{"pseudo": ap.get("pseudo", "Anonyme"), "score": calcul_score(token), "token": token, "badges": len(ap.get("badges", []))}
               for token, ap in apprenants.items()]
    ranking.sort(key=lambda x: x["score"], reverse=True)
    return ranking[:15]

def generer_token_demo():    return "DEMO_" + sec.token_urlsafe(8)
def generer_token_payant():  return "ASC_"  + sec.token_urlsafe(16)

# ══════════════════════════════════════════════════════════
# AVATARS SVG — Studio LK v2.5
# Règles : dégradé SVG natif · stroke 1.5 · font-size 14 · sans filtre
# Palette identitaire distincte par entité :
#   ML  violet    #2a0e5c → #1a0535  /  #a78bfa
#   SR  bleu      #0c2a4a → #061828  /  #38bdf8
#   LK  ocean     #0a3a52 → #051c2c  /  #22d3ee
#   JL  indigo    #1e0a5c → #0e0535  /  #818cf8
#   MN  émeraude  #022c22 → #011510  /  #34d399
#   AP  ardoise   #0c1a3a → #060e20  /  #7dd3fc
#   FM  doré      #2a1200 → #150900  /  #fcd34d
# ══════════════════════════════════════════════════════════
def _b64svg(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def _avatar(uid, init, g1, g2, stroke, text):
    """Avatar épuré : rect arrondi + dégradé natif + trait fin + initiales."""
    return _b64svg(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">'
        f'<defs><linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{g1}"/><stop offset="100%" stop-color="{g2}"/>'
        f'</linearGradient></defs>'
        f'<rect x="2" y="2" width="36" height="36" rx="8" fill="url(#g{uid})" stroke="{stroke}" stroke-width="1.5"/>'
        f'<line x1="10" y1="30" x2="30" y2="30" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<text x="20" y="21" text-anchor="middle" dominant-baseline="middle" '
        f'font-family="Georgia,serif" font-size="14" font-weight="800" fill="{text}">{init}</text>'
        f'</svg>'
    )

def avatar_maelys():             return _avatar("ml","ML","#2a0e5c","#1a0535","#a78bfa","#c4b5fd")
def avatar_soren():              return _avatar("sr","SR","#0c2a4a","#061828","#38bdf8","#7dd3fc")
def avatar_lk():                 return _avatar("lk","LK","#0a3a52","#051c2c","#22d3ee","#a5f3fc")
def avatar_junior():             return _avatar("jl","JL","#1e0a5c","#0e0535","#818cf8","#c7d2fe")
def avatar_mystere():            return _avatar("mn","MN","#022c22","#011510","#34d399","#a7f3d0")
def avatar_apprenant(init="ET"): return _avatar("ap",init[:2],"#0c1a3a","#060e20","#7dd3fc","#bae6fd")
def avatar_formateur():          return _avatar("fm","FM","#2a1200","#150900","#fcd34d","#fef08a")

AVT_ML = avatar_maelys()
AVT_SR = avatar_soren()
AVT_LK = avatar_lk()
AVT_JR = avatar_junior()
AVT_MN = avatar_mystere()
AVT_FM = avatar_formateur()

# ══════════════════════════════════════════════════════════
# CSS + PARTICULES — Studio LK v2.4
# ══════════════════════════════════════════════════════════
def load_base_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:opsz,wght@14..32,300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', 'Helvetica Neue', Helvetica, Arial, sans-serif;
        background-color: #07070E;
    }
    .stApp { background-color: transparent; }

    /* ── SIDEBAR STYLE ── */
    [data-testid="stSidebar"] {
        background-color: #0E0E1D !important;
        border-right: 1px solid rgba(255,255,255,0.06) !important;
        z-index: 20;
    }
    [data-testid="stSidebar"]>div:first-child {
        display: flex !important;
        flex-direction: column !important;
        min-height: 100vh;
    }
    [data-testid="stSidebar"] * { color: #E2E8F0 !important; }
    
    /* Boutons Radio de navigation */
    div[data-testid="stRadio"] > div {
        background-color: #161628 !important;
        border-radius: .75rem !important;
        padding: .5rem .75rem !important;
        border: 1px solid rgba(255,255,255,0.06);
        margin-top: 2px;
    }

    /* Branding Sidebar */
    .sb-brand-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -.03em;
        line-height: 1.1;
        background: linear-gradient(135deg, #fff 0%, #a78bfa 80%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2px;
    }
    .sb-brand-sub {
        font-size: .68rem;
        color: #6B6B96 !important;
        font-weight: 300;
        letter-spacing: .12em;
        text-transform: uppercase;
    }

    /* ── BOUTONS & INPUTS ── */
    .stButton>button {
        background: linear-gradient(135deg, #7C3AED, #A855F7) !important;
        color: white !important;
        font-weight: 600;
        border: none;
        border-radius: .75rem !important;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #A855F7, #EC4899) !important;
        box-shadow: 0 4px 12px rgba(124,58,237,0.3);
    }
    
    .stTextInput>div>div>input {
        background-color: #0E0E1D !important;
        color: #F0F0FA !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: .75rem !important;
    }

    /* Masquer le menu par défaut */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

def inject_canvas_animation():
    """Version Commission Design : Particules CSS ultra-fiables"""
    st.markdown("""
    <div id="particles-container">
        <div class="particle"></div><div class="particle"></div>
        <div class="particle"></div><div class="particle"></div>
        <div class="particle"></div>
    </div>
    <style>
    #particles-container {
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        z-index: -1; pointer-events: none; overflow: hidden;
    }
    .particle {
        position: absolute;
        background: radial-gradient(circle, rgba(124,58,237,0.6), rgba(14,165,233,0.2));
        border-radius: 50%; animation: floatParticle linear infinite;
    }
    /* Exemple de quelques particules */
    .particle:nth-child(1) { width: 4px; height: 4px; top: 10%; left: 10%; animation-duration: 20s; }
    .particle:nth-child(2) { width: 6px; height: 6px; top: 30%; left: 80%; animation-duration: 35s; }
    @keyframes floatParticle {
        0% { transform: translateY(0); opacity: 0; }
        50% { opacity: 0.5; }
        100% { transform: translateY(-100vh); opacity: 0; }
    }
        /* ── Masquer les éléments Streamlit Cloud (Manage app, GitHub, crayon, menu) ── */
    .stAppDeployButton { display: none !important; }
    .stAppViewContainer span:has(svg[data-testid="stIconGithub"]) { display: none !important; }
    #GithubIcon { visibility: hidden !important; }
    a[href*="edit"] { display: none !important; }
    #MainMenu { visibility: hidden !important; }
    footer { visibility: hidden !important; }
    </style>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# AUTH HELPERS
# ══════════════════════════════════════════════════════════
def check_formateur():
    if st.session_state.get("auth_formateur"): return True
    ref = get_secret("FORMATEUR_PASSWORD", "Fm_jl2k26")
    st.markdown("""
    <div style="text-align:center;padding:2rem 0 1.5rem;">
      <div style="font-family:'Syne',sans-serif;font-size:2.2rem;font-weight:800;
        background:linear-gradient(135deg,#c4b5fd 0%,#a78bfa 40%,#7c3aed 100%);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
        letter-spacing:-.05em;line-height:.9;margin-bottom:8px;">Ascension</div>
      <div style="font-size:.7rem;color:#6b6b96;letter-spacing:.16em;text-transform:uppercase;margin-bottom:1.5rem;">
        Espace Formateur · Accès restreint</div>
    </div>""", unsafe_allow_html=True)
    pwd = st.text_input("Mot de passe formateur", type="password", key="inp_fm")
    if st.button("Accéder →", key="btn_fm", use_container_width=True):
        if pwd == ref:
            st.session_state["auth_formateur"] = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect")
    return False

def check_apprenant():
    if st.session_state.get("auth_apprenant") and st.session_state.get("apprenant_token"):
        token = st.session_state["apprenant_token"]
        apprenants = load_apprenants()
        if token in apprenants:
            ap = apprenants[token]
            current_fp = get_device_fingerprint()
            stored_fp = ap.get("device_fingerprint")
            if stored_fp and stored_fp != current_fp:
                pseudo = ap.get("pseudo", "?")
                log_security_alert(token, pseudo, f"Token utilisé depuis un appareil différent — {pseudo}")
                for k in ["auth_apprenant", "apprenant_token"]:
                    st.session_state.pop(k, None)
                st.warning("⚠️ Session suspendue — connexion détectée depuis un autre appareil.")
                return None, None
            if not stored_fp:
                apprenants[token]["device_fingerprint"] = current_fp
                save_apprenants(apprenants)
            return token, apprenants[token]
    return None, None

def login_apprenant():
    st.markdown("""
    <div style="text-align:center;padding:2rem 0 1.5rem;">
      <div style="font-family:'Syne',sans-serif;font-size:2.2rem;font-weight:800;
        background:linear-gradient(135deg,#c4b5fd 0%,#a78bfa 40%,#7c3aed 100%);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
        letter-spacing:-.05em;line-height:.9;margin-bottom:6px;">Ascension</div>
      <div style="font-size:.7rem;color:#6b6b96;letter-spacing:.16em;text-transform:uppercase;margin-bottom:.4rem;">
        Design Graphique & Post-Production</div>
      <div style="font-size:.75rem;color:#a78bfa;font-style:italic;margin-bottom:1.5rem;">
        "Élève le regard. Bâtis ta présence."</div>
    </div>""", unsafe_allow_html=True)

    token_inp = st.text_input("Ton token d'accès", placeholder="ASC_... ou DEMO_...", key="inp_token")
    if not st.session_state.get("pseudo_confirmed"):
        pseudo_inp = st.text_input("Choisis ton pseudo (visible dans le classement)", placeholder="Ex: Arch_Kamdem", key="inp_pseudo")
    else:
        pseudo_inp = st.session_state.get("pseudo_temp", "")

    if st.button("Accéder à ma formation →", key="btn_apprenant", use_container_width=True):
        if not token_inp.strip():
            st.error("Saisis ton token d'accès."); return
        apprenants = load_apprenants()
        token = token_inp.strip()
        if token not in apprenants:
            st.error("Token non reconnu."); return
        ap = apprenants[token]
        if pseudo_inp.strip() and not ap.get("pseudo"):
            ap["pseudo"] = pseudo_inp.strip()[:20]
        current_fp = get_device_fingerprint()
        if not ap.get("device_fingerprint"):
            ap["device_fingerprint"] = current_fp
        apprenants[token] = ap
        save_apprenants(apprenants)
        st.session_state["auth_apprenant"] = True
        st.session_state["apprenant_token"] = token
        st.session_state["pseudo_temp"] = ap.get("pseudo", "Apprenant")
        st.rerun()

# ══════════════════════════════════════════════════════════
# PAGE — LANDING (avec LK)
# ══════════════════════════════════════════════════════════
def page_landing():
    # Header
    st.markdown("""
    <div style="text-align:center;padding:3.5rem 0 2.5rem;">
      <div style="display:inline-flex;align-items:center;gap:8px;padding:4px 16px 4px 4px;
        border-radius:100px;border:1px solid rgba(124,58,237,.35);background:rgba(124,58,237,.08);
        font-size:.6rem;letter-spacing:.16em;text-transform:uppercase;color:#a78bfa;margin-bottom:2rem;">
        <div style="width:22px;height:22px;border-radius:100px;background:linear-gradient(135deg,#7c3aed,#a78bfa);
          display:flex;align-items:center;justify-content:center;font-family:'Syne',sans-serif;
          font-size:.65rem;font-weight:800;color:#fff;">A</div>
        Junior Lecco & Mystère Nlend · Cohorte 1 · 2026
      </div>
      <div style="font-family:'Syne',sans-serif;font-size:3.4rem;font-weight:800;letter-spacing:-.06em;
        line-height:.9;background:linear-gradient(135deg,#c4b5fd 0%,#a78bfa 40%,#7c3aed 90%);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
        margin-bottom:1rem;">Ascension</div>
      <div style="font-size:.8rem;color:#6b6b96;letter-spacing:.14em;text-transform:uppercase;
        font-weight:300;margin-bottom:.6rem;">Design Graphique & Post-Production</div>
      <div style="font-size:1rem;color:#e2e2f8;font-style:italic;font-weight:300;margin-bottom:3rem;
        max-width:480px;margin-left:auto;margin-right:auto;line-height:1.6;">
        "Élève le regard. Bâtis ta présence."</div>
    </div>
    """, unsafe_allow_html=True)

    # Carte formation + inscription
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        <div class="lk-card lk-card-v">
          <div style="font-size:1.1rem;margin-bottom:8px;">🎓</div>
          <div style="font-family:'Syne',sans-serif;font-size:.95rem;font-weight:700;color:#c4b5fd;margin-bottom:6px;">
            Une formation qui change le regard</div>
          <div style="font-size:.78rem;color:#6b6b96;line-height:1.72;font-weight:300;">
            Ascension est une plateforme de formation en Design Graphique et Post-Production,
            pensée pour les étudiants en architecture et tous les jeunes créatifs qui veulent
            apprendre à valoriser eux-mêmes leurs projets, leur identité et leur vision.
          </div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="lk-card lk-card-g">
          <div style="font-size:1.1rem;margin-bottom:8px;">✦</div>
          <div style="font-family:'Syne',sans-serif;font-size:.95rem;font-weight:700;color:#6ee7b7;margin-bottom:6px;">
            Un mentor disponible 24h/24</div>
          <div style="font-size:.78rem;color:#6b6b96;line-height:1.72;font-weight:300;">
            Maëlys, votre mentor, répond à vos questions entre les séances en présentiel.
            Elle vous accompagne dans chaque module, tague vos difficultés et aide les formateurs
            à affiner leur pédagogie en temps réel.
          </div>
        </div>""", unsafe_allow_html=True)

    with st.expander("Découvrir Ascension — Parcours & Navigation"):
        st.markdown("""
        **Bienvenue sur Ascension !** Voici comment tirer le meilleur de cette plateforme :

        **Ton parcours**
        1. Inscris-toi via le formulaire ci-dessous — Junior ou Mystère te contactera avec ton token.
        2. Connecte-toi dans l'Espace Apprenant (menu de gauche).
        3. Suis les modules dans l'ordre — chaque module est déverrouillé après la séance en présentiel.
        4. Passe les quiz pour valider tes connaissances.
        5. Soumets tes projets pratiques via Google Drive.
        6. Suis ta progression et ton classement.

        **Tes accompagnateurs**
        - **LK** — Assistant d'accueil (cette page). Questions générales sur la formation.
        - **Maëlys** — Mentor design, disponible 24h/24 dans l'Espace Apprenant.
        - **Soren** — Analyse pédagogique pour les formateurs.
        """)

    with st.expander("Commencer mon inscription", expanded=False):
        st.markdown("""
        <div style="font-size:.76rem;color:#6b6b96;line-height:1.7;margin-bottom:1rem;">
          Remplis ce formulaire. Junior ou Mystère te contactera pour confirmer ton inscription
          et te transmettre ton token d'accès personnalisé.
        </div>""", unsafe_allow_html=True)
        with st.form("inscription_form"):
            col_nom, col_prenom = st.columns(2)
            with col_nom:
                nom = st.text_input("Nom de famille", placeholder="Ex: Kamdem")
            with col_prenom:
                prenom = st.text_input("Prénom", placeholder="Ex: Marc")
            tel = st.text_input("Téléphone", placeholder="Ex: 690000000")
            submitted = st.form_submit_button("Envoyer ma demande →", use_container_width=True)
            if submitted:
                if not nom.strip() or not prenom.strip() or not tel.strip():
                    st.error("Tous les champs sont requis.")
                else:
                    apprenants = load_apprenants()
                    cle = f"PRE_{sec.token_urlsafe(6)}"
                    apprenants[cle] = {
                        "pseudo": f"{prenom.strip().capitalize()} {nom.strip().upper()}",
                        "paye": False, "type": "pre_inscrit",
                        "date": datetime.now().strftime("%d/%m/%Y"),
                        "module_actuel": 1, "badges": [], "participation": 0,
                        "telephone": tel.strip(),
                        "nom": nom.strip().upper(),
                        "prenom": prenom.strip().capitalize()
                    }
                    save_apprenants(apprenants)
                    st.success("Demande reçue. Junior ou Mystère te contactera avec ton token d'accès.")

    # Chat LK
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:1rem;
      background:var(--bg2);border:1px solid rgba(14,165,233,.25);border-radius:14px;padding:14px 18px;">
      <img src="{AVT_LK}" width="36" style="border-radius:8px;">
      <div>
        <div style="font-family:'Syne',sans-serif;font-size:.88rem;font-weight:700;color:#7dd3fc;">LK</div>
        <div style="font-size:.65rem;color:#6b6b96;font-weight:300;">Assistant d'accueil · Pose-moi tes questions</div>
      </div>
      <div style="margin-left:auto;display:flex;align-items:center;gap:6px;">
        <div style="width:7px;height:7px;border-radius:50%;background:#10b981;
          box-shadow:0 0 0 3px rgba(16,185,129,.2);animation:pulse 2s infinite;"></div>
        <span style="font-size:.62rem;color:#6ee7b7;">En ligne</span>
      </div>
    </div>""", unsafe_allow_html=True)

    if "lk_messages" not in st.session_state:
        st.session_state["lk_messages"] = [
            {"role": "assistant", "content": "Helloo 😁 ! Bienvenue à la formation ASCENSION, comment puis-je vous aider ?"}
        ]

    # Affichage chat LK
    for msg in st.session_state["lk_messages"]:
        if msg["role"] == "user":
            with st.chat_message("user"): st.markdown(msg["content"])
        else:
            with st.chat_message("assistant", avatar=AVT_LK): st.markdown(msg["content"])

    if lk_prompt := st.chat_input("Pose ta question à LK...", key="lk_chat"):
        st.session_state["lk_messages"].append({"role": "user", "content": lk_prompt})

        groq_key = get_secret("GROQ_API_KEY")
        if groq_key:
            client = Groq(api_key=groq_key)
            messages_api = [{"role": "system", "content": LK_SYSTEM_PROMPT}] + st.session_state["lk_messages"]
            try:
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile", messages=messages_api,
                    max_tokens=200, temperature=0.7
                )
                rep = resp.choices[0].message.content
            except:
                rep = "Désolé, je rencontre un problème technique. Réessaie dans un instant 😊"
        else:
            rep = "Service momentanément indisponible. Reviens plus tard !"

        st.session_state["lk_messages"].append({"role": "assistant", "content": rep})
        st.rerun()

# ══════════════════════════════════════════════════════════
# PAGE — APPRENANT
# ══════════════════════════════════════════════════════════
def page_apprenant(token, ap):
    pseudo = ap.get("pseudo", "Apprenant")
    module_actuel_id = ap.get("module_actuel", 1)
    badges = ap.get("badges", [])
    initiales = "".join([w[0].upper() for w in pseudo.split()[:2]]) if pseudo else "ET"
    avt_user = avatar_apprenant(initiales)

    projets = load_projets()
    notif = [p for p in projets if p["token"] == token and p.get("note") is not None and not p.get("notif_vu")]
    if notif:
        st.markdown(f"""<div style="background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.3);
          border-radius:10px;padding:10px 16px;font-size:.78rem;color:#6ee7b7;margin-bottom:12px;">
          🔔 {len(notif)} projet(s) évalué(s) par ton formateur — consulte l'onglet Projets !</div>""",
          unsafe_allow_html=True)
        for p in projets:
            if p["token"] == token and p.get("note") is not None:
                p["notif_vu"] = True
        save_projets(projets)

    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:14px;margin-bottom:1.5rem;">
      <img src="{avt_user}" width="44" style="border-radius:10px;">
      <div>
        <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;
          letter-spacing:-.03em;color:#f0f0fa;">{pseudo}</div>
        <div style="font-size:.68rem;color:#6b6b96;font-weight:300;">
          Formation Ascension · Module {module_actuel_id}/7 · Score : {calcul_score(token)} pts</div>
      </div>
    </div>""", unsafe_allow_html=True)

    tab_chat, tab_quiz, tab_projets, tab_prog, tab_class = st.tabs([
        "💬  Maëlys", "📝  Quiz", "📂  Mes Projets", "📈  Progression", "🏆  Classement"
    ])
    with tab_chat:    _tab_chat(token, ap, avt_user)
    with tab_quiz:    _tab_quiz(token, ap)
    with tab_projets: _tab_projets(token, ap)
    with tab_prog:    _tab_progression(token, ap, badges)
    with tab_class:   _tab_classement(token)

# ══════════════════════════════════════════════════════════
# TAB — CHAT MAËLYS
# ══════════════════════════════════════════════════════════
def _tab_chat(token, ap, avt_user):
    module_actuel_id = ap.get("module_actuel", 1)
    mod = get_module_by_id(module_actuel_id)
    if not mod:
        st.error("Module introuvable."); return

    with st.expander("✨ Accompagnement avec Maëlys — Comment échanger efficacement ?"):
        st.markdown("""
        **Bienvenue dans ton espace mentorat avec Maëlys.**

        **Pose des questions précises** — *"Comment fonctionne l'outil Plume dans Illustrator ?"*
        plutôt que *"Parle-moi d'Illustrator"*

        **Sur ton module actif uniquement** — Maëlys est spécialisée sur le contenu de ta formation.
        Pour d'autres sujets, attends la séance en présentiel avec Junior ou Mystère.

        **Bouton ❓ "Je n'ai pas compris"** — Si une réponse n'est pas claire, clique ce bouton
        pour signaler directement à ton formateur. Il reviendra dessus à la prochaine séance.

        **Tes échanges aident tout le monde** — Soren analyse les conversations pour aider
        Junior et Mystère à préparer des séances toujours plus adaptées à vos besoins.
        """)

    if not is_module_unlocked(module_actuel_id):
        st.markdown(f"""<div class="lock-screen">
          <div style="font-size:2rem;margin-bottom:12px;">🔒</div>
          <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;color:#f0f0fa;margin-bottom:8px;">
            Module verrouillé</div>
          <div style="font-size:.78rem;color:#6b6b96;max-width:320px;margin:0 auto;line-height:1.7;">
            La formation commence le <strong style="color:#a78bfa;">9 Mai 2026</strong>.<br>
            Ton formateur déverrouillera ce module en séance.</div>
        </div>""", unsafe_allow_html=True)
        return

    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:1rem;
      background:var(--bg2);border:1px solid rgba(124,58,237,.25);border-radius:14px;padding:14px 18px;">
      <img src="{AVT_ML}" width="36" style="border-radius:8px;">
      <div>
        <div style="font-family:'Syne',sans-serif;font-size:.88rem;font-weight:700;color:#e2d9ff;">Maëlys</div>
        <div style="font-size:.65rem;color:#6b6b96;font-weight:300;">
          Mentor · Module actif : <span style="color:#a78bfa;">{mod['titre']}</span></div>
      </div>
      <div style="margin-left:auto;display:flex;align-items:center;gap:6px;">
        <div style="width:7px;height:7px;border-radius:50%;background:#10b981;
          box-shadow:0 0 0 3px rgba(16,185,129,.2);animation:pulse 2s infinite;"></div>
        <span style="font-size:.62rem;color:#6ee7b7;">En ligne</span>
      </div>
    </div>""", unsafe_allow_html=True)

    modules_dispos = [m for m in MODULES if m["id"] <= module_actuel_id and is_module_unlocked(m["id"])]
    if len(modules_dispos) > 1:
        mod_choix = st.selectbox("Module du chat", options=[m["id"] for m in modules_dispos],
                                  format_func=lambda x: f"Module {x} — {get_module_by_id(x)['titre']}",
                                  index=len(modules_dispos)-1, key="chat_mod_select")
        mod_actif = get_module_by_id(mod_choix)
    else:
        mod_actif = mod

    sessions = load_sessions()
    chat_key = f"mod_{mod_actif['id']}"
    hist = sessions.get(token, {}).get(chat_key, [])

    with st.container():
        if not hist:
            st.markdown(f"""<div style="text-align:center;padding:2rem;color:#6b6b96;font-size:.8rem;">
              Bonjour ! Je suis Maëlys, ton mentor pour ce module.<br>
              Pose-moi ta première question sur <strong style="color:#a78bfa;">{mod_actif['titre']}</strong> — je suis là pour toi !</div>""",
              unsafe_allow_html=True)
        else:
            for msg in hist:
                tag = msg.get("tag", "")
                ts = msg.get("ts", "")
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:4px;flex-direction:row-reverse;">
                      <img src="{avt_user}" width="28" style="border-radius:6px;margin-top:4px;">
                      <div style="flex:1;max-width:82%;text-align:right;">
                        <div class="chat-bubble-user">{msg['content']}</div>
                        <div class="chat-meta">{ts}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)
                else:
                    content_clean = re.sub(r'\[TAG:[^\]]+\]', '', msg['content']).strip()
                    tag_html = f'<div><span class="chat-tag">#{tag}</span></div>' if tag else ''
                    st.markdown(f"""
                    <div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:4px;">
                      <img src="{AVT_ML}" width="28" style="border-radius:6px;margin-top:4px;">
                      <div style="flex:1;max-width:82%;">
                        <div class="chat-bubble-ai">{content_clean}{tag_html}</div>
                        <div class="chat-meta">Maëlys · {ts}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)

    col_inp, col_btn = st.columns([5, 1])
    with col_inp:
        user_msg = st.text_input("Ta question...", key=f"chat_input_{mod_actif['id']}",
                                  label_visibility="collapsed",
                                  placeholder=f"Pose ta question sur {mod_actif['titre']}...")
    with col_btn:
        send = st.button("→", key=f"send_{mod_actif['id']}", use_container_width=True)

    col_signal = st.columns([3, 1])
    with col_signal[1]:
        pas_compris = st.button("❓ Je n'ai pas compris", key=f"pas_compris_{mod_actif['id']}")

    if pas_compris and hist:
        last_user = next((m["content"] for m in reversed(hist) if m["role"] == "user"), None)
        if last_user:
            sessions_data = load_sessions()
            if token not in sessions_data: sessions_data[token] = {}
            if "signalements" not in sessions_data[token]: sessions_data[token]["signalements"] = []
            sessions_data[token]["signalements"].append({
                "question": last_user, "module": mod_actif["titre"],
                "ts": datetime.now().strftime("%d/%m %H:%M")
            })
            save_sessions(sessions_data)
            st.warning("📌 Signalement transmis à ton formateur pour la prochaine séance.")

    if send and user_msg.strip():
        groq_key = get_secret("GROQ_API_KEY")
        if not groq_key:
            st.error("Clé GROQ_API_KEY manquante."); return
        client = Groq(api_key=groq_key)
        system_prompt = MAELYS_BASE.format(
            MODULE_TITRE=mod_actif["titre"],
            PSEUDO=ap.get("pseudo", "Apprenant"),
            MODULE_PROMPT=mod_actif["prompt_specifique"]
        )
        messages_api = [{"role": "system", "content": system_prompt}]
        for m in hist[-10:]:
            messages_api.append({"role": m["role"], "content": m["content"]})
        messages_api.append({"role": "user", "content": user_msg.strip()})

        with st.spinner("Maëlys réfléchit..."):
            try:
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile", messages=messages_api,
                    max_tokens=200, temperature=0.7
                )
                ai_content = resp.choices[0].message.content
                tag_match = re.search(r'\[TAG:([^\]]+)\]', ai_content)
                tag = tag_match.group(1) if tag_match else "concept_design"
                ts_now = datetime.now().strftime("%d/%m %H:%M")

                sessions_data = load_sessions()
                if token not in sessions_data: sessions_data[token] = {}
                if chat_key not in sessions_data[token]: sessions_data[token][chat_key] = []
                sessions_data[token][chat_key].append({"role": "user", "content": user_msg.strip(), "ts": ts_now})
                sessions_data[token][chat_key].append({"role": "assistant", "content": ai_content, "tag": tag, "ts": ts_now})
                save_sessions(sessions_data)

                apprenants = load_apprenants()
                apprenants[token]["participation"] = apprenants[token].get("participation", 0) + 1
                save_apprenants(apprenants)
                st.rerun()
            except Exception as e:
                st.error(f"Erreur Maëlys : {e}")

# ══════════════════════════════════════════════════════════
# TAB — QUIZ
# ══════════════════════════════════════════════════════════
def _tab_quiz(token, ap):
    module_actuel_id = ap.get("module_actuel", 1)
    quiz_data = load_quiz()
    resultats_token = quiz_data.get(token, {})

    if not is_module_unlocked(module_actuel_id):
        st.markdown("""<div class="lock-screen">
          <div style="font-size:2rem;margin-bottom:12px;">🔒</div>
          <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;color:#f0f0fa;margin-bottom:8px;">
            Quiz non disponibles</div>
          <div style="font-size:.78rem;color:#6b6b96;line-height:1.7;">
            Les quiz seront accessibles une fois le module déverrouillé par ton formateur.</div>
        </div>""", unsafe_allow_html=True)
        return

    st.markdown("""<div style="margin-bottom:1rem;">
      <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:700;color:#f0f0fa;margin-bottom:4px;">Quiz de validation</div>
      <div style="font-size:.75rem;color:#6b6b96;font-weight:300;">Score minimum requis : 60% (6/10) pour valider le module.</div>
    </div>""", unsafe_allow_html=True)

    mods_quiz = [m for m in MODULES if m["id"] <= module_actuel_id and is_module_unlocked(m["id"])]
    mod_choix_id = st.selectbox("Module à évaluer",
                                options=[m["id"] for m in mods_quiz],
                                format_func=lambda x: f"Module {x} — {get_module_by_id(x)['titre']}",
                                index=len(mods_quiz)-1, key="quiz_mod_select")
    mod_quiz = get_module_by_id(mod_choix_id)

    if not is_quiz_unlocked(mod_choix_id):
        st.markdown("""<div style="background:rgba(217,119,6,.08);border:1px solid rgba(217,119,6,.25);
          border-radius:12px;padding:16px 20px;text-align:center;">
          <div style="font-size:.8rem;color:#fcd34d;margin-bottom:4px;">Quiz verrouillé</div>
          <div style="font-size:.72rem;color:#6b6b96;">
            Ton formateur déverrouillera le quiz de ce module à la fin de la séance correspondante.</div>
        </div>""", unsafe_allow_html=True)
        return

    result_existant = resultats_token.get(str(mod_choix_id))
    if result_existant:
        score = result_existant["score"]
        total = result_existant["total"]
        pct = round(score/total*100)
        couleur = "#6ee7b7" if pct >= 60 else "#f87171"
        etat = "Validé" if pct >= 60 else "Non validé (60% requis)"
        st.markdown(f"""<div class="lk-card" style="text-align:center;margin-bottom:1rem;">
          <div style="font-size:.65rem;color:#6b6b96;letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px;">
            Résultat · {result_existant.get('date','')}</div>
          <div style="font-family:'Syne',sans-serif;font-size:2.8rem;font-weight:800;color:{couleur};">{score}/{total}</div>
          <div style="font-size:.8rem;color:{couleur};margin-top:4px;">{pct}% · {etat}</div>
        </div>""", unsafe_allow_html=True)
        if st.button("Repasser le quiz", key=f"retry_{mod_choix_id}"):
            if token in quiz_data and str(mod_choix_id) in quiz_data[token]:
                del quiz_data[token][str(mod_choix_id)]
                save_quiz(quiz_data)
            st.rerun()
        return

    questions = QUIZ.get(mod_choix_id, [])
    if not questions:
        st.info("Quiz en préparation."); return

    st.markdown(f"""<div style="font-size:.72rem;color:#a78bfa;margin-bottom:1rem;font-style:italic;">
      {mod_quiz['titre']} · 10 questions théoriques</div>""", unsafe_allow_html=True)

    reponses = {}
    for i, q in enumerate(questions):
        st.markdown(f"""<div style="background:var(--bg2);border:1px solid rgba(255,255,255,.07);
          border-radius:12px;padding:14px 16px;margin-bottom:10px;">
          <div style="font-size:.82rem;font-weight:500;color:#f0f0fa;margin-bottom:10px;">
            {i+1}. {q['q']}</div>""", unsafe_allow_html=True)
        reponses[i] = st.radio("", options=q["opts"], key=f"q_{mod_choix_id}_{i}", label_visibility="collapsed")
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Soumettre le quiz", key=f"submit_quiz_{mod_choix_id}", use_container_width=True):
        score = sum(1 for i, q in enumerate(questions) if reponses.get(i) == q["opts"][q["correct"]])
        quiz_data = load_quiz()
        if token not in quiz_data: quiz_data[token] = {}
        quiz_data[token][str(mod_choix_id)] = {
            "score": score, "total": len(questions),
            "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "validated": score >= 6
        }
        save_quiz(quiz_data)

        if score >= 6 and mod_choix_id == module_actuel_id and module_actuel_id < 7:
            apprenants = load_apprenants()
            apprenants[token]["module_actuel"] = module_actuel_id + 1
            badge_nom = f"{mod_quiz['badge_emoji']} {mod_quiz['badge_nom']}"
            if "badges" not in apprenants[token]: apprenants[token]["badges"] = []
            if badge_nom not in apprenants[token]["badges"]:
                apprenants[token]["badges"].append(badge_nom)
            save_apprenants(apprenants)
        st.rerun()

# ══════════════════════════════════════════════════════════
# TAB — PROJETS (avec upload direct)
# ══════════════════════════════════════════════════════════
def _tab_projets(token, ap):
    module_actuel_id = ap.get("module_actuel", 1)
    projets = load_projets()
    mes_projets = [p for p in projets if p["token"] == token]

    st.markdown("""<div style="margin-bottom:1rem;">
      <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:700;color:#f0f0fa;margin-bottom:4px;">Soumission de projets</div>
      <div style="font-size:.75rem;color:#6b6b96;font-weight:300;">Téléverse ton fichier directement. Formats acceptés : JPG, PNG, PSD, PDF, MP4.</div>
    </div>""", unsafe_allow_html=True)

    with st.expander("Soumettre un nouveau projet", expanded=not mes_projets):
        mod_options = [m for m in MODULES if m["id"] <= module_actuel_id and is_module_unlocked(m["id"])]
        if not mod_options:
            st.info("Aucun module déverrouillé."); return
        mod_sel = st.selectbox("Module concerné", options=[m["id"] for m in mod_options],
                               format_func=lambda x: f"Module {x} — {get_module_by_id(x)['titre']}",
                               key="proj_mod")
        uploaded_file = st.file_uploader("Fichier du projet", type=["jpg","jpeg","png","psd","pdf","mp4","mov"], key="proj_upload")
        commentaire = st.text_area("Commentaire obligatoire — décris ta démarche",
                                   placeholder="Explique tes choix créatifs, ce que tu as appris, tes difficultés...",
                                   key="proj_comm", max_chars=500)
        if st.button("Soumettre le projet", key="btn_submit_proj", use_container_width=True):
            if not uploaded_file:
                st.error("Téléverse ton fichier projet.")
            elif not commentaire.strip():
                st.error("Le commentaire est obligatoire.")
            else:
                date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                dossier = UPLOADS_DIR / f"{token}_{date_str}"
                dossier.mkdir(parents=True, exist_ok=True)
                file_path = dossier / uploaded_file.name
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getvalue())

                projets.append({
                    "token": token, "pseudo": ap.get("pseudo", "Apprenant"),
                    "module": mod_sel, "module_titre": get_module_by_id(mod_sel)["titre"],
                    "fichier": str(file_path), "fichier_nom": uploaded_file.name,
                    "commentaire": commentaire.strip(),
                    "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "note": None, "feedback": None, "notif_vu": False
                })
                save_projets(projets)
                st.success("Projet soumis ! Ton formateur va l'évaluer.")
                st.rerun()

    if mes_projets:
        st.markdown("---")
        st.markdown(f"**{len(mes_projets)} projet(s) soumis**")
        for p in reversed(mes_projets):
            if p.get("note") is not None:
                c = "#6ee7b7" if p["note"] >= 14 else "#fcd34d" if p["note"] >= 10 else "#f87171"
                note_html = f'<span style="color:{c};font-weight:600;">Note : {p["note"]}/20</span>'
                if p.get("feedback"):
                    note_html += f'<div style="font-size:.72rem;color:#6b6b96;margin-top:4px;font-style:italic;">💬 {p["feedback"]}</div>'
            else:
                note_html = '<span style="color:#6b6b96;font-size:.72rem;">En attente d\'évaluation...</span>'

            st.markdown(f"""<div class="lk-card" style="margin-bottom:8px;">
              <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px;">
                <div style="flex:1;">
                  <div style="font-size:.78rem;font-weight:500;color:#a78bfa;margin-bottom:3px;">
                    Module {p['module']} — {p['module_titre']}</div>
                  <div style="font-size:.72rem;color:#6b6b96;margin-bottom:6px;">
                    Soumis le {p['date']} · 📎 {p.get('fichier_nom','Fichier')}</div>
                  <div style="font-size:.73rem;color:#f0f0fa;margin-bottom:6px;
                    background:var(--bg3);border-radius:8px;padding:8px 10px;line-height:1.6;">
                    {p['commentaire']}</div>
                  {note_html}
                </div>
              </div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# TAB — PROGRESSION
# ══════════════════════════════════════════════════════════
def _tab_progression(token, ap, badges):
    module_actuel_id = ap.get("module_actuel", 1)
    quiz_data = load_quiz()
    resultats = quiz_data.get(token, {})
    score_global = calcul_score(token)

    st.markdown(f"""
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:16px;">
      <div class="metric-card">
        <div class="metric-val" style="color:#a78bfa;">{score_global}</div>
        <div class="metric-label">Score global</div>
      </div>
      <div class="metric-card">
        <div class="metric-val" style="color:#6ee7b7;">{module_actuel_id}/7</div>
        <div class="metric-label">Module actuel</div>
      </div>
      <div class="metric-card">
        <div class="metric-val" style="color:#fcd34d;">{len(badges)}</div>
        <div class="metric-label">Badges obtenus</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("**Parcours des modules**")
    for m in MODULES:
        mid = m["id"]
        result = resultats.get(str(mid))
        unlocked = is_module_unlocked(mid)
        if not unlocked:
            etat = "🔒"; couleur = "rgba(255,255,255,.05)"; label = "Verrouillé"
        elif mid < module_actuel_id:
            etat = "✅"; couleur = "rgba(16,185,129,.3)"; label = "Complété"
        elif mid == module_actuel_id:
            etat = "▶️"; couleur = "rgba(124,58,237,.35)"; label = "En cours"
        else:
            etat = "⏳"; couleur = "rgba(255,255,255,.08)"; label = "À venir"
        score_txt = f"· Quiz {result['score']}/{result['total']}" if result else ""
        st.markdown(f"""<div class="mod-item {'active' if mid == module_actuel_id else ''}"
          style="border-color:{couleur};">
          <span class="mod-num">{mid:02d}</span>
          <span class="mod-titre">{m['titre']}</span>
          <span class="mod-status">{etat} {label} {score_txt}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Mes badges**")
    if badges:
        badges_html = "".join([f'<span class="badge-pill">{b}</span>' for b in badges])
        locked_html = "".join([f'<span class="badge-pill badge-locked">🔒 À débloquer</span>' for _ in range(7 - len(badges))])
        st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:4px;">{badges_html}{locked_html}</div>', unsafe_allow_html=True)
    else:
        st.markdown("""<div style="font-size:.78rem;color:#6b6b96;font-style:italic;">
          Complète ton premier quiz pour débloquer ton premier badge !</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# TAB — CLASSEMENT
# ══════════════════════════════════════════════════════════
def _tab_classement(token):
    ranking = get_classement()
    score_user = calcul_score(token)
    rang_user = next((i+1 for i, r in enumerate(ranking) if r["token"] == token), None)

    if rang_user:
        st.markdown(f"""<div class="lk-card lk-card-v" style="text-align:center;margin-bottom:1rem;">
          <div style="font-size:.62rem;color:#6b6b96;letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px;">Ton positionnement</div>
          <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;color:#a78bfa;">#{rang_user}</div>
          <div style="font-size:.75rem;color:#6b6b96;margin-top:4px;">{score_user} points</div>
        </div>""", unsafe_allow_html=True)

    if not ranking:
        st.markdown("""<div style="text-align:center;padding:2rem;color:#6b6b96;font-size:.8rem;">
          Le classement sera disponible dès les premiers quiz soumis.</div>""", unsafe_allow_html=True)
        return

    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    st.markdown("""<div style="font-family:'Syne',sans-serif;font-size:.9rem;font-weight:700;
      color:#fcd34d;margin-bottom:8px;letter-spacing:.02em;">Top 5</div>""", unsafe_allow_html=True)
    for i, r in enumerate(ranking[:5]):
        pct = min(int(r["score"]), 100)
        is_me = r["token"] == token
        border = "border-color:rgba(124,58,237,.5);" if is_me else ""
        st.markdown(f"""<div class="rank-row" style="{border}">
          <span class="rank-num">{medals[i]}</span>
          <span class="rank-pseudo">{r['pseudo']} {'← toi' if is_me else ''}</span>
          <div class="rank-bar-wrap"><div class="rank-bar" style="width:{pct}%"></div></div>
          <span class="rank-score">{r['score']} pts</span>
        </div>""", unsafe_allow_html=True)

    if len(ranking) > 5:
        st.markdown("""<div style="font-family:'Syne',sans-serif;font-size:.9rem;font-weight:700;
          color:#6b6b96;margin:12px 0 8px;">Rang 6–15</div>""", unsafe_allow_html=True)
        for i, r in enumerate(ranking[5:15], start=6):
            is_me = r["token"] == token
            border = "border-color:rgba(124,58,237,.5);" if is_me else ""
            st.markdown(f"""<div class="rank-row" style="opacity:.75;{border}">
              <span class="rank-num" style="color:#6b6b96;">{i}</span>
              <span class="rank-pseudo">{r['pseudo']} {'← toi' if is_me else ''}</span>
              <div class="rank-bar-wrap"><div class="rank-bar" style="width:{min(int(r['score']),100)}%;opacity:.6"></div></div>
              <span class="rank-score">{r['score']} pts</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("""<div style="font-size:.65rem;color:#6b6b96;font-weight:300;margin-top:10px;text-align:center;">
      Score composite : 40% quiz · 40% projets · 20% participation</div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE — FORMATEUR
# ══════════════════════════════════════════════════════════
def page_formateur():
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:14px;margin-bottom:1.5rem;">
      <img src="{AVT_FM}" width="44" style="border-radius:10px;">
      <div>
        <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;
          letter-spacing:-.03em;color:#f0f0fa;">Dashboard Formateur</div>
        <div style="font-size:.68rem;color:#6b6b96;font-weight:300;">
          Junior Lecco · Mystère Nlend · Ascension 2026</div>
      </div>
    </div>""", unsafe_allow_html=True)

    tab_dash, tab_modules, tab_etudiants, tab_projets, tab_soren = st.tabs([
        "📊  Vue globale", "🔑  Modules & Quiz", "👥  Étudiants & Tokens",
        "📂  Projets à noter", "🤖  Soren"
    ])
    with tab_dash:      _fm_dashboard()
    with tab_modules:   _fm_modules()
    with tab_etudiants: _fm_etudiants()
    with tab_projets:   _fm_projets()
    with tab_soren:     _fm_soren()

# ══════════════════════════════════════════════════════════
# FM TAB — DASHBOARD (avec publication notes)
# ══════════════════════════════════════════════════════════
def _fm_dashboard():
    apprenants = load_apprenants()
    projets = load_projets()
    quiz_data = load_quiz()
    sessions = load_sessions()
    settings = load_settings()

    nb_total = len(apprenants)
    nb_payes = sum(1 for a in apprenants.values() if a.get("paye"))
    nb_projets = len(projets)
    nb_notes = sum(1 for p in projets if p.get("note") is not None)
    nb_quiz = sum(len(v) for v in quiz_data.values())

    published = settings.get("notes_publiees", False)

    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:1.5rem;">
      <div class="metric-card"><div class="metric-val" style="color:#a78bfa;">{nb_total}</div><div class="metric-label">Apprenants</div></div>
      <div class="metric-card"><div class="metric-val" style="color:#6ee7b7;">{nb_payes}</div><div class="metric-label">Payés</div></div>
      <div class="metric-card"><div class="metric-val" style="color:#7dd3fc;">{nb_projets}</div><div class="metric-label">Projets</div></div>
      <div class="metric-card"><div class="metric-val" style="color:#fcd34d;">{nb_notes}</div><div class="metric-label">Notés</div></div>
      <div class="metric-card"><div class="metric-val" style="color:#f9a8d4;">{nb_quiz}</div><div class="metric-label">Quiz</div></div>
    </div>""", unsafe_allow_html=True)

    # Bouton Publier les résultats
    statut_pub = "🟢 Publiées" if published else "🟡 En attente"
    st.markdown(f"**📢 Statut des notes : {statut_pub}**")
    if st.button("Publier les résultats", use_container_width=True, key="publish_notes"):
        settings["notes_publiees"] = True
        save_settings(settings)
        st.success("✅ Résultats publiés ! Les apprenants peuvent voir leurs notes.")
        st.rerun()

    # Alertes sécurité
    alerts = settings.get("security_alerts", [])
    if alerts:
        st.markdown(f"""<div style="background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.3);
          border-radius:12px;padding:14px 18px;margin:1rem 0;">
          <div style="font-family:'Syne',sans-serif;font-size:.9rem;font-weight:700;color:#fca5a5;margin-bottom:8px;">
            Alertes sécurité ({len(alerts)})</div>""", unsafe_allow_html=True)
        for a in reversed(alerts[-3:]):
            st.markdown(f"""<div style="font-size:.75rem;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.05);">
              <span style="color:#f87171;">{a['pseudo']}</span> · {a.get('ts','')} — {a['message']}</div>""",
              unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button("Effacer les alertes", key="clear_alerts"):
            settings["security_alerts"] = []
            save_settings(settings)
            st.rerun()

    # Classement
    st.markdown("**Classement actuel**")
    ranking = get_classement()
    for i, r in enumerate(ranking[:5], 1):
        pct = min(int(r["score"]), 100)
        st.markdown(f"""<div class="rank-row">
          <span class="rank-num" style="color:#fcd34d;">{i}</span>
          <span class="rank-pseudo">{r['pseudo']}</span>
          <div class="rank-bar-wrap"><div class="rank-bar" style="width:{pct}%"></div></div>
          <span class="rank-score">{r['score']} pts</span>
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# FM TAB — GESTION MODULES & QUIZ
# ══════════════════════════════════════════════════════════
def _fm_modules():
    settings = load_settings()
    modules_unlocked = settings.get("modules_unlocked", [])
    quizzes_unlocked = settings.get("quizzes_unlocked", [])

    st.markdown("""<div style="margin-bottom:1rem;">
      <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:700;color:#f0f0fa;margin-bottom:4px;">
        Gestion des modules & quiz</div>
      <div style="font-size:.75rem;color:#6b6b96;font-weight:300;">
        Déverrouillez chaque module et chaque quiz indépendamment, en temps réel.</div>
    </div>""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Tout déverrouiller", use_container_width=True, key="unlock_all"):
            settings["modules_unlocked"] = [m["id"] for m in MODULES]
            settings["quizzes_unlocked"] = [m["id"] for m in MODULES]
            save_settings(settings)
            st.success("Tout déverrouillé !"); st.rerun()
    with col2:
        if st.button("Tout verrouiller", use_container_width=True, key="lock_all"):
            settings["modules_unlocked"] = []
            settings["quizzes_unlocked"] = []
            save_settings(settings)
            st.success("Tout verrouillé !"); st.rerun()
    with col3:
        if st.button("Modules uniquement", use_container_width=True, key="unlock_mods_only"):
            settings["modules_unlocked"] = [m["id"] for m in MODULES]
            settings["quizzes_unlocked"] = []
            save_settings(settings)
            st.success("Modules déverrouillés, quiz verrouillés."); st.rerun()

    st.markdown("---")
    for m in MODULES:
        mid = m["id"]
        mod_on = mid in modules_unlocked
        quiz_on = mid in quizzes_unlocked
        mod_color = "#6ee7b7" if mod_on else "#6b6b96"
        quiz_color = "#a78bfa" if quiz_on else "#6b6b96"
        mod_icon = "🔓" if mod_on else "🔒"
        quiz_icon = "✅" if quiz_on else "❌"

        col_info, col_mod, col_quiz = st.columns([1, 0.4, 0.4])
        with col_info:
            st.markdown(f"""<div style="display:flex;align-items:center;gap:10px;padding:10px 12px;
              background:var(--bg2);border-radius:10px;border:1px solid rgba(255,255,255,.06);">
              <span style="font-family:'Syne',sans-serif;font-weight:800;font-size:.72rem;color:#6b6b96;min-width:20px;">{mid:02d}</span>
              <div>
                <div style="font-size:.78rem;color:#f0f0fa;font-weight:500;">{m['titre']}</div>
                <div style="font-size:.6rem;color:#6b6b96;margin-top:2px;">
                  <span style="color:{mod_color};">{mod_icon} Contenu</span> · 
                  <span style="color:{quiz_color};">{quiz_icon} Quiz</span>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)
        with col_mod:
            btn_mod_label = "Verrouiller" if mod_on else "Déverrouiller"
            if st.button(btn_mod_label, key=f"toggle_mod_{mid}", use_container_width=True):
                if mod_on:
                    settings["modules_unlocked"] = [x for x in modules_unlocked if x != mid]
                    settings["quizzes_unlocked"] = [x for x in quizzes_unlocked if x != mid]
                else:
                    if mid not in settings["modules_unlocked"]:
                        settings["modules_unlocked"].append(mid)
                save_settings(settings); st.rerun()
        with col_quiz:
            btn_quiz_label = "Verrouiller" if quiz_on else "Déverrouiller"
            if st.button(btn_quiz_label, key=f"toggle_quiz_{mid}", use_container_width=True):
                if quiz_on:
                    settings["quizzes_unlocked"] = [x for x in quizzes_unlocked if x != mid]
                else:
                    if not mod_on:
                        st.warning(f"Déverrouillez d'abord le module {mid}.")
                    else:
                        if mid not in settings["quizzes_unlocked"]:
                            settings["quizzes_unlocked"].append(mid)
                save_settings(settings); st.rerun()

# ══════════════════════════════════════════════════════════
# FM TAB — ÉTUDIANTS & TOKENS
# ══════════════════════════════════════════════════════════
def _fm_etudiants():
    if not st.session_state.get("auth_tokens"):
        ref = get_secret("TOKENS_PASSWORD", "")
        if not ref:
            st.error("TOKENS_PASSWORD non configuré."); return
        st.markdown("""<div style="text-align:center;padding:1.5rem 0 1rem;">
          <div style="font-size:.65rem;letter-spacing:.2em;text-transform:uppercase;color:#6b6b96;margin-bottom:.5rem;">
            Accès protégé</div>
          <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:700;color:#fcd34d;margin-bottom:1rem;">
            Étudiants & Tokens</div>
        </div>""", unsafe_allow_html=True)
        pwd = st.text_input("Mot de passe Tokens", type="password", key="inp_tokens_pwd")
        if st.button("Accéder →", key="btn_tokens_access", use_container_width=True):
            if pwd == ref:
                st.session_state["auth_tokens"] = True
                st.rerun()
            else:
                st.error("Mot de passe incorrect")
        return

    apprenants = load_apprenants()

    st.markdown("**Générer des tokens**")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Token PAYANT", use_container_width=True, key="gen_pay"):
            t = generer_token_payant()
            apprenants[t] = {"pseudo": "", "paye": True, "type": "payant",
                             "date": datetime.now().strftime("%d/%m/%Y"),
                             "module_actuel": 1, "badges": [], "participation": 0}
            save_apprenants(apprenants)
            st.success(f"Token payant :"); st.code(t)
    with col2:
        if st.button("Token DÉMO", use_container_width=True, key="gen_demo"):
            t = generer_token_demo()
            apprenants[t] = {"pseudo": "", "paye": False, "type": "demo",
                             "date": datetime.now().strftime("%d/%m/%Y"),
                             "module_actuel": 1, "badges": [], "participation": 0}
            save_apprenants(apprenants)
            st.success(f"Token démo :"); st.code(t)
    with col3:
        if st.button("Verrouiller", key="lock_tokens"):
            st.session_state.pop("auth_tokens", None)
            st.rerun()

    st.markdown("---")
    st.markdown(f"**Liste des apprenants ({len(apprenants)})**")

    if not apprenants:
        st.info("Aucun apprenant enregistré.")
        return

    for token, ap in apprenants.items():
        paye = ap.get("paye", False)
        pseudo = ap.get("pseudo", "—")
        score = calcul_score(token)
        mod = ap.get("module_actuel", 1)
        has_fp = bool(ap.get("device_fingerprint"))

        c1, c2, c3, c4, c5 = st.columns([3, 1, 1, 1, 2])
        with c1:
            fp_icon = "🔐" if has_fp else "○"
            st.markdown(f"""<div style="font-size:.78rem;">
              <span style="color:#f0f0fa;font-weight:500;">{pseudo}</span>
              <span style="color:#6b6b96;margin-left:6px;font-size:.62rem;">{fp_icon}</span><br>
              <span style="font-size:.62rem;font-family:monospace;color:#6b6b96;">{token[:18]}...</span>
            </div>""", unsafe_allow_html=True)
        with c2:
            badge_type = "Payant" if paye else "Démo"
            st.markdown(f'<div style="font-size:.72rem;color:#6b6b96;padding-top:6px;">{badge_type}</div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div style="font-size:.72rem;color:#a78bfa;padding-top:6px;">Mod {mod}</div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div style="font-size:.72rem;color:#fcd34d;padding-top:6px;">{score}</div>', unsafe_allow_html=True)
        with c5:
            col_a, col_b = st.columns(2)
            with col_a:
                if not paye:
                    if st.button("Payé", key=f"paye_{token}", use_container_width=True):
                        apprenants[token]["paye"] = True
                        apprenants[token]["type"] = "payant"
                        save_apprenants(apprenants); st.rerun()
            with col_b:
                if st.button("Révoquer", key=f"revoke_{token}", use_container_width=True):
                    del apprenants[token]
                    save_apprenants(apprenants)
                    st.rerun()

    st.markdown("---")
    if st.button("Exporter CSV", use_container_width=True, key="export_csv"):
        rows = [{"token": t, "pseudo": ap.get("pseudo",""), "type": ap.get("type",""),
                 "paye": ap.get("paye",""), "module_actuel": ap.get("module_actuel",""),
                 "score": calcul_score(t), "badges": len(ap.get("badges",[])),
                 "date": ap.get("date","")} for t, ap in apprenants.items()]
        df = pd.DataFrame(rows)
        st.download_button("Télécharger CSV", df.to_csv(index=False),
                           "ascension_apprenants.csv", "text/csv", use_container_width=True)

# ══════════════════════════════════════════════════════════
# FM TAB — PROJETS À NOTER (avec ZIP)
# ══════════════════════════════════════════════════════════
def _fm_projets():
    projets = load_projets()
    en_attente = [p for p in projets if p.get("note") is None]
    notes = [p for p in projets if p.get("note") is not None]

    st.markdown(f"**{len(en_attente)} projet(s) en attente**")
    for i, p in enumerate(en_attente):
        with st.expander(f"{p.get('pseudo','?')} — Module {p['module']} : {p.get('module_titre','')} · {p['date']}"):
            # Bouton ZIP
            filepath = p.get("fichier", "")
            if filepath and Path(filepath).exists():
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.write(filepath, p.get("fichier_nom", "projet"))
                    zf.writestr("commentaire.txt", p.get("commentaire", ""))
                buf.seek(0)
                st.download_button("📦 Télécharger ZIP", buf,
                                   file_name=f"projet_{p['token']}.zip",
                                   mime="application/zip", key=f"zip_{i}")
            else:
                st.caption("Fichier non trouvé.")

            st.markdown(f"""<div style="font-size:.8rem;background:var(--bg3);border-radius:8px;
              padding:10px;margin:10px 0;color:#f0f0fa;line-height:1.6;">
              {p['commentaire']}</div>""", unsafe_allow_html=True)
            note = st.slider("Note /20", 0, 20, 12, key=f"note_{i}_{p['token']}")
            feedback = st.text_area("Commentaire formateur", key=f"fb_{i}_{p['token']}", max_chars=300)
            if st.button("Valider la note", key=f"val_{i}_{p['token']}", use_container_width=True):
                for proj in projets:
                    if proj["token"] == p["token"] and proj["date"] == p["date"]:
                        proj["note"] = note
                        proj["feedback"] = feedback.strip()
                        proj["notif_vu"] = False
                        break
                save_projets(projets)
                st.success("Note enregistrée !"); st.rerun()

    if notes:
        st.markdown(f"---\n**{len(notes)} projet(s) noté(s)**")
        for p in reversed(notes[-5:]):
            c = "#6ee7b7" if p["note"] >= 14 else "#fcd34d" if p["note"] >= 10 else "#f87171"
            st.markdown(f"""<div class="rank-row">
              <span style="font-size:.78rem;color:#a78bfa;flex:1;">{p.get('pseudo','?')} · Mod {p['module']}</span>
              <span style="color:{c};font-weight:600;">{p['note']}/20</span>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# FM TAB — SOREN
# ══════════════════════════════════════════════════════════
def _build_soren_context():
    sessions = load_sessions()
    apprenants = load_apprenants()
    all_logs = []
    for token, s_data in sessions.items():
        if not isinstance(s_data, dict): continue
        pseudo = apprenants.get(token, {}).get("pseudo", token[:8])
        for mod_key, messages in s_data.items():
            if not mod_key.startswith("mod_"): continue
            mod_id = mod_key.replace("mod_", "")
            mod = get_module_by_id(int(mod_id)) if mod_id.isdigit() else None
            mod_titre = mod["titre"] if mod else mod_key
            for m in messages:
                if isinstance(m, dict):
                    all_logs.append(f"[{pseudo} · {mod_titre}] {m['role'].upper()}: {m['content'][:280]}")
        for sig in s_data.get("signalements", []):
            all_logs.append(f"[SIGNALÉ PAR {pseudo}] {sig.get('question','?')} (Module: {sig.get('module','')})")
    return "\n".join(all_logs[-200:]) if all_logs else "Aucun échange disponible."

def _fm_soren():
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:1rem;
      background:var(--bg2);border:1px solid rgba(252,211,77,.25);border-radius:14px;padding:14px 18px;">
      <img src="{AVT_SR}" width="36" style="border-radius:8px;">
      <div>
        <div style="font-family:'Syne',sans-serif;font-size:.88rem;font-weight:700;color:#fcd34d;">Soren</div>
        <div style="font-size:.65rem;color:#6b6b96;font-weight:300;">Analyse pédagogique · Chat libre</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("""<div style="font-size:.75rem;color:#6b6b96;margin-bottom:1rem;padding:10px 14px;
      background:rgba(252,211,77,.05);border-radius:8px;border:1px solid rgba(252,211,77,.12);">
      Posez vos questions à Soren. Il analyse les échanges de la session.
    </div>""", unsafe_allow_html=True)

    if "soren_messages" not in st.session_state:
        st.session_state["soren_messages"] = []
    if "soren_context_loaded" not in st.session_state:
        st.session_state["soren_context_loaded"] = False
        st.session_state["soren_context"] = ""

    col_r, col_c = st.columns([2, 1])
    with col_r:
        if st.button("Actualiser les données", key="soren_refresh", use_container_width=True):
            st.session_state["soren_context"] = _build_soren_context()
            st.session_state["soren_context_loaded"] = True
            st.success("Données actualisées !")
    with col_c:
        if st.button("Effacer le chat", key="soren_clear", use_container_width=True):
            st.session_state["soren_messages"] = []
            st.rerun()

    if st.session_state["soren_messages"]:
        for msg in st.session_state["soren_messages"]:
            if msg["role"] == "user":
                with st.chat_message("user", avatar=AVT_FM): st.markdown(msg["content"])
            else:
                with st.chat_message("assistant", avatar=AVT_SR): st.markdown(msg["content"])

    col_inp, col_btn = st.columns([5, 1])
    with col_inp:
        question = st.text_input("Question à Soren...", key="soren_question",
                                  label_visibility="collapsed",
                                  placeholder="Ex: Quels sont les points bloquants du module 3 ?")
    with col_btn:
        send_soren = st.button("→", key="soren_send", use_container_width=True)

    if send_soren and question.strip():
        st.session_state["soren_messages"].append({"role": "user", "content": question.strip()})

        groq_key = get_secret("GROQ_API_KEY")
        if not groq_key:
            st.error("Clé GROQ_API_KEY manquante."); return

        if not st.session_state["soren_context_loaded"]:
            st.session_state["soren_context"] = _build_soren_context()
            st.session_state["soren_context_loaded"] = True

        system_soren = SOREN_CHAT_PROMPT.format(
            SESSION_CONTEXT=st.session_state["soren_context"],
            DATE=datetime.now().strftime("%d/%m/%Y %H:%M")
        )
        messages_api = [{"role": "system", "content": system_soren}]
        for m in st.session_state["soren_messages"][-12:]:
            messages_api.append({"role": m["role"], "content": m["content"]})

        with st.spinner("Soren analyse..."):
            try:
                client = Groq(api_key=groq_key)
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile", messages=messages_api,
                    max_tokens=800, temperature=0.4
                )
                answer = resp.choices[0].message.content
                st.session_state["soren_messages"].append({"role": "assistant", "content": answer})
                st.rerun()
            except Exception as e:
                st.error(f"Erreur Soren : {e}")

    # Sauvegarde briefing
    if st.session_state.get("soren_messages"):
        st.markdown("---")
        if st.button("Sauvegarder ce briefing", key="save_briefing", use_container_width=True):
            lines = []
            for m in st.session_state["soren_messages"]:
                role = "FORMATEUR" if m["role"] == "user" else "SOREN"
                lines.append(f"**{role}** : {m['content']}")
            content = f"# Briefing Soren — {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n" + "\n\n---\n\n".join(lines)
            fname = f"briefing_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
            with open(BRIEFINGS_DIR / fname, "w", encoding="utf-8") as f:
                f.write(content)
            st.success(f"Briefing sauvegardé : {fname}")

        existing = sorted(BRIEFINGS_DIR.glob("*.md"), reverse=True)
        if existing:
            st.markdown("**Briefings précédents**")
            chosen = st.selectbox("", options=[f.name for f in existing],
                                  format_func=lambda x: x.replace(".md","").replace("_"," "),
                                  key="briefing_sel", label_visibility="collapsed")
            if chosen:
                with open(BRIEFINGS_DIR / chosen, "r", encoding="utf-8") as f:
                    st.markdown(f.read())

# ══════════════════════════════════════════════════════════
# SIDEBAR — Studio LK v2.4
# ══════════════════════════════════════════════════════════
def render_sidebar():
    with st.sidebar:
        # Brand — bloc auto-fermé, slogan aligné avec Ascension
        st.markdown("""
        <div style="padding:20px 4px 16px;">
          <div style="display:flex;align-items:flex-start;gap:10px;">
            <div style="width:40px;height:40px;border-radius:11px;flex-shrink:0;margin-top:2px;
              background:linear-gradient(150deg,#2a0e5c,#1a0535);
              border:1px solid rgba(167,139,250,.45);
              display:flex;align-items:center;justify-content:center;
              box-shadow:0 0 20px rgba(124,58,237,.25);">
              <span style="font-family:'Syne',sans-serif;font-size:.88rem;font-weight:800;color:#c4b5fd;">A</span>
            </div>
            <div>
              <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;
                letter-spacing:-.06em;line-height:.92;
                background:linear-gradient(135deg,#c4b5fd 0%,#a78bfa 40%,#7c3aed 95%);
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                background-clip:text;">Ascension</div>
              <div style="font-size:.72rem;color:#6b6b96;letter-spacing:.1em;
                text-transform:uppercase;font-weight:300;margin-top:2px;margin-bottom:8px;">
                Design · Post-Production</div>
              <div style="font-size:.66rem;color:#a78bfa;font-style:italic;font-weight:300;
                line-height:1.5;letter-spacing:.01em;">
                "Élève le regard. Bâtis ta présence."</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div style="font-size:.5rem;letter-spacing:.22em;text-transform:uppercase;color:#6b6b96;font-weight:300;margin-bottom:9px;">Formateurs</div>', unsafe_allow_html=True)
        st.markdown(f"""<div style="display:flex;align-items:center;gap:9px;margin-bottom:7px;">
            <img src="{AVT_JR}" width="30" style="border-radius:8px;">
            <div>
              <div style="font-family:'Syne',sans-serif;font-size:.76rem;font-weight:700;color:#e2d9ff;line-height:1.2;">Junior Lecco</div>
              <div style="font-size:.58rem;color:#6b6b96;font-weight:300;">Design Graphique</div>
            </div>
          </div>""", unsafe_allow_html=True)
        st.markdown(f"""<div style="display:flex;align-items:center;gap:9px;margin-bottom:12px;">
            <img src="{AVT_MN}" width="30" style="border-radius:8px;">
            <div>
              <div style="font-family:'Syne',sans-serif;font-size:.76rem;font-weight:700;color:#e2d9ff;line-height:1.2;">Mystère Nlend</div>
              <div style="font-size:.58rem;color:#6b6b96;font-weight:300;">Post-Production</div>
            </div>
          </div>""", unsafe_allow_html=True)

        st.markdown('<div style="height:1px;background:rgba(255,255,255,.06);margin-bottom:10px;"></div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.5rem;letter-spacing:.22em;text-transform:uppercase;color:#6b6b96;font-weight:300;margin-bottom:9px;">Mentors & Accompagnement</div>', unsafe_allow_html=True)

        st.markdown(f"""<div style="display:flex;align-items:center;gap:9px;margin-bottom:7px;">
            <img src="{AVT_ML}" width="26" style="border-radius:7px;">
            <div style="flex:1;">
              <div style="font-family:'Syne',sans-serif;font-size:.7rem;font-weight:700;color:#c4b5fd;line-height:1.2;">Maëlys</div>
              <div style="font-size:.57rem;color:#6b6b96;">Mentor · Apprenants</div>
            </div>
            <div style="width:6px;height:6px;border-radius:50%;background:#10b981;box-shadow:0 0 5px rgba(16,185,129,.6);"></div>
          </div>""", unsafe_allow_html=True)

        st.markdown(f"""<div style="display:flex;align-items:center;gap:9px;">
            <img src="{AVT_SR}" width="26" style="border-radius:7px;">
            <div style="flex:1;">
              <div style="font-family:'Syne',sans-serif;font-size:.7rem;font-weight:700;color:#7dd3fc;line-height:1.2;">Soren</div>
              <div style="font-size:.57rem;color:#6b6b96;">Analyse · Formateurs</div>
            </div>
            <div style="width:6px;height:6px;border-radius:50%;background:#10b981;box-shadow:0 0 5px rgba(16,185,129,.6);"></div>
          </div>""", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # ── Navigation : label + radio sans double encadrement ──
        st.markdown('<div style="font-size:.5rem;letter-spacing:.22em;text-transform:uppercase;color:#6b6b96;font-weight:300;margin-bottom:6px;">Navigation</div>', unsafe_allow_html=True)
        page = st.radio("", ["🏠 Accueil", "🎓 Espace Apprenant", "👑 Espace Formateur"],
                        label_visibility="collapsed", key="nav_main")

        # Infos apprenant connecté
        token, ap = check_apprenant()
        if token and ap and page == "🎓 Espace Apprenant":
            mod_id = ap.get("module_actuel", 1)
            pseudo = ap.get("pseudo", "Apprenant")
            score = calcul_score(token)
            badges = len(ap.get("badges", []))

            st.markdown('<div style="height:1px;background:rgba(255,255,255,.05);margin:12px 0;"></div>', unsafe_allow_html=True)
            st.markdown(f"""<div style="background:rgba(124,58,237,.08);border:1px solid rgba(124,58,237,.25);
              border-radius:12px;padding:12px 14px;margin-bottom:12px;">
              <div style="font-size:.58rem;color:#6b6b96;letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px;">Connecté</div>
              <div style="font-family:'Syne',sans-serif;font-size:.92rem;font-weight:700;color:#e2d9ff;margin-bottom:8px;">{pseudo}</div>
              <div style="display:flex;gap:8px;">
                <div style="flex:1;text-align:center;background:rgba(7,7,14,.4);border-radius:8px;padding:6px 4px;">
                  <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:800;color:#a78bfa;">{score}</div>
                  <div style="font-size:.52rem;color:#6b6b96;letter-spacing:.08em;text-transform:uppercase;">pts</div>
                </div>
                <div style="flex:1;text-align:center;background:rgba(7,7,14,.4);border-radius:8px;padding:6px 4px;">
                  <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:800;color:#6ee7b7;">{mod_id}/7</div>
                  <div style="font-size:.52rem;color:#6b6b96;letter-spacing:.08em;text-transform:uppercase;">module</div>
                </div>
                <div style="flex:1;text-align:center;background:rgba(7,7,14,.4);border-radius:8px;padding:6px 4px;">
                  <div style="font-family:'Syne',sans-serif;font-size:1rem;font-weight:800;color:#fcd34d;">{badges}</div>
                  <div style="font-size:.52rem;color:#6b6b96;letter-spacing:.08em;text-transform:uppercase;">badges</div>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)

            st.markdown('<div style="font-size:.5rem;letter-spacing:.22em;text-transform:uppercase;color:#6b6b96;font-weight:300;margin-bottom:8px;">Mon parcours</div>', unsafe_allow_html=True)
            for m in MODULES:
                mid = m["id"]
                unlocked = is_module_unlocked(mid)
                if not unlocked:
                    icon, col, bg, border = "🔒", "#3a3a5c", "transparent", "rgba(255,255,255,.04)"
                elif mid < mod_id:
                    icon, col, bg, border = "✓", "#6ee7b7", "rgba(16,185,129,.08)", "rgba(16,185,129,.2)"
                elif mid == mod_id:
                    icon, col, bg, border = "▶", "#a78bfa", "rgba(124,58,237,.1)", "rgba(124,58,237,.35)"
                else:
                    icon, col, bg, border = "·", "#3a3a5c", "transparent", "rgba(255,255,255,.04)"
                st.markdown(f"""<div style="display:flex;align-items:center;gap:8px;padding:5px 8px;
                  margin-bottom:3px;border-radius:7px;background:{bg};border:1px solid {border};">
                  <span style="font-size:.62rem;color:{col};font-weight:600;min-width:10px;">{icon}</span>
                  <span style="font-size:.68rem;color:{col};line-height:1.3;">{m['titre']}</span>
                </div>""", unsafe_allow_html=True)

            st.markdown('<div style="margin-top:10px;"></div>', unsafe_allow_html=True)
            if st.button("Déconnexion", key="logout", use_container_width=True):
                for k in ["auth_apprenant", "apprenant_token", "pseudo_temp", "pseudo_confirmed"]:
                    st.session_state.pop(k, None)
                st.rerun()

        # Signature
        st.markdown("""<div style="margin-top:auto;padding-top:16px;border-top:1px solid rgba(255,255,255,.05);">
          <div style="display:flex;align-items:center;gap:9px;">
            <div style="width:2px;height:28px;border-radius:2px;
              background:linear-gradient(180deg,#a78bfa,#ec4899);flex-shrink:0;"></div>
            <div>
              <div style="font-family:'Syne',sans-serif;font-size:.60rem;font-weight:800;
                letter-spacing:-.01em;
                background:linear-gradient(135deg,#c4b5fd,#f9a8d4);
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                background-clip:text;line-height:1.2;">Junior Lecco</div>
              <div style="font-size:.45rem;color:#6b6b96;font-weight:300;
                letter-spacing:.14em;text-transform:uppercase;margin-top:2px;">
                Graphic Designer · Motion Designer<br>UXP Developer · 3D Artist</div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

    return page
def fix_sidebar_visibility():
    st.markdown("""
    <style>
    /* Assure que le bouton hamburger est visible sur mobile */
    [data-testid="collapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        z-index: 999999 !important;
    }
    /* Largeur sidebar mobile */
    @media (max-width: 768px) {
        [data-testid="stSidebar"] {
            width: 80vw !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)
# ══════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════
def main():
    load_base_css()
    inject_canvas_animation()
    fix_sidebar_visibility()
    page = render_sidebar()

    if page == "🏠 Accueil":
        page_landing()
    elif page == "🎓 Espace Apprenant":
        token, ap = check_apprenant()
        if token and ap:
            page_apprenant(token, ap)
        else:
            login_apprenant()
    elif page == "👑 Espace Formateur":
        if check_formateur():
            page_formateur()

if __name__ == "__main__":
    main()