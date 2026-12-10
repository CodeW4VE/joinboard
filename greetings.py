"""How to say "welcome to <name>!" in the languages of a community.

`{name}` is where the community's name goes, so each language keeps its own
word order ("ongi etorri {name}-ra!", "{name}へようこそ!"). The greeting comes
after the player's name and a comma, so it starts in lower case where the
language allows it.

Scripts that Minecraft draws without shaping (Devanagari, Bengali, Thai: the
letters that should join come out broken) are written in Latin letters on
purpose. Cyrillic, Greek, Hebrew, Arabic and CJK render fine and stay as they are.

A language missing here is skipped and the plugin says so once in its log:
adding one is one line.
"""

# code -> (English name, greeting)
GREETINGS = {
    'en': ('English', 'welcome to {name}!'),
    'au': ('English (Aussie)', "g'day, welcome to {name}!"),
    'es': ('Spanish', '¡bienvenido a {name}!'),
    'pt': ('Portuguese', 'bem-vindo ao {name}!'),
    'fr': ('French', 'bienvenue sur {name} !'),
    'it': ('Italian', 'benvenuto su {name}!'),
    'de': ('German', 'willkommen bei {name}!'),
    'nl': ('Dutch', 'welkom bij {name}!'),
    'af': ('Afrikaans', 'welkom by {name}!'),
    'ca': ('Catalan', 'benvingut a {name}!'),
    'va': ('Valencian', 'benvingut a {name}!'),
    'gl': ('Galician', 'benvido a {name}!'),
    'eu': ('Basque', 'ongi etorri {name}-ra!'),
    'da': ('Danish', 'velkommen til {name}!'),
    'no': ('Norwegian', 'velkommen til {name}!'),
    'sv': ('Swedish', 'välkommen till {name}!'),
    'is': ('Icelandic', 'velkomin á {name}!'),
    'fi': ('Finnish', 'tervetuloa {name}-palvelimelle!'),
    'et': ('Estonian', 'tere tulemast {name}-i!'),
    'lv': ('Latvian', 'laipni lūdzam {name}!'),
    'lt': ('Lithuanian', 'sveiki atvykę į {name}!'),
    'pl': ('Polish', 'witaj na {name}!'),
    'cs': ('Czech', 'vítej na {name}!'),
    'sk': ('Slovak', 'vitaj na {name}!'),
    'hu': ('Hungarian', 'üdv a {name}-en!'),
    'ro': ('Romanian', 'bine ai venit pe {name}!'),
    'hr': ('Croatian', 'dobrodošao na {name}!'),
    'sl': ('Slovenian', 'dobrodošel na {name}!'),
    'sq': ('Albanian', 'mirë se erdhe në {name}!'),
    'ga': ('Irish', 'fáilte go {name}!'),
    'cy': ('Welsh', 'croeso i {name}!'),
    'eo': ('Esperanto', 'bonvenon al {name}!'),
    'ru': ('Russian', 'добро пожаловать на {name}!'),
    'uk': ('Ukrainian', 'ласкаво просимо на {name}!'),
    'be': ('Belarusian', 'сардэчна запрашаем на {name}!'),
    'bg': ('Bulgarian', 'добре дошъл в {name}!'),
    'sr': ('Serbian', 'добродошао на {name}!'),
    'mk': ('Macedonian', 'добредојде на {name}!'),
    'kk': ('Kazakh', '{name}-ге қош келдің!'),
    'mn': ('Mongolian', '{name}-д тавтай морил!'),
    'el': ('Greek', 'καλώς ήρθες στο {name}!'),
    'tr': ('Turkish', "{name}'e hoş geldin!"),
    'he': ('Hebrew', 'ברוך הבא ל-{name}!'),
    'ar': ('Arabic', 'أهلاً بك في {name}!'),
    'fa': ('Persian', 'به {name} خوش آمدی!'),
    'hi': ('Hindi', '{name} mein aapka swagat hai!'),
    'ur': ('Urdu', '{name} mein khush aamdeed!'),
    'bn': ('Bengali', '{name}-e swagatam!'),
    'th': ('Thai', 'yindi ton rap su {name}!'),
    'vi': ('Vietnamese', 'chào mừng đến với {name}!'),
    'id': ('Indonesian', 'selamat datang di {name}!'),
    'ms': ('Malay', 'selamat datang ke {name}!'),
    'tl': ('Filipino', 'maligayang pagdating sa {name}!'),
    'sw': ('Swahili', 'karibu {name}!'),
    'ja': ('Japanese', '{name}へようこそ!'),
    'zh': ('Chinese', '欢迎来到 {name}!'),
    'ko': ('Korean', '{name}에 오신 것을 환영합니다!'),
}
# what /profile may have stored instead of the language code (country codes and the like)
LANG_ALIASES = {
    'ua': 'uk', 'gb': 'en', 'us': 'en', 'br': 'pt', 'mx': 'es', 'cn': 'zh', 'jp': 'ja',
    'kr': 'ko', 'se': 'sv', 'dk': 'da', 'gr': 'el', 'il': 'he', 'in': 'hi', 'cz': 'cs',
    'ee': 'et', 'rs': 'sr', 'nb': 'no', 'nn': 'no', 'fil': 'tl', 'ph': 'tl', 'by': 'be',
    'ir': 'fa', 'pk': 'ur', 'bd': 'bn', 'vn': 'vi', 'kz': 'kk', 'al': 'sq', 'ie': 'ga',
}
