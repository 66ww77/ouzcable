# -*- coding: utf-8 -*-
"""Universal page builder: generates a marketing page (same style as solutions/ai-computing)
from a PAGE data module. Reuses CSS/topbar/contact/footer/JS framework from ai-computing.html
and the contact/footer i18n keys from it."""
import json, re, sys

SRC = 'ai-computing.html'
LANGS = ['en','ru','es','ar','zh','fr','uk','tr','de','pt','mn','it','nl','pl']

def load_src():
    html = open(SRC, encoding='utf-8').read()
    style = html[html.find('<style>'):html.find('</style>') + 8]
    topbar = html[html.find('<div class="topbar">'):html.find('</div>\n</div>', html.find('<div class="topbar">')) + 15]
    contact = html[html.find('<section class="section" id="contact">'):html.find('</section>', html.find('<section class="section" id="contact">')) + 10]
    footer = html[html.find('<footer>'):html.find('</footer>') + 9]
    applyjs = html[html.find('<script>\nvar I18N'):html.find('</script>', html.find('<script>\nvar I18N')) + 9]
    return style, topbar, contact, footer, applyjs

def extract_common_i18n(html):
    """Extract contact.* + cta.email/phone/whatsapp/telegram + footer.* keys for 11 langs from ai-computing.html"""
    m = re.search(r'var I18N=.*?\n\};', html, re.S)
    js = m.group(0)
    langs = LANGS
    common_keys = ['cta.email','cta.phone','cta.whatsapp','cta.telegram',
                   'contact.email','contact.phone','contact.whatsapp','contact.telegram',
                   'contact.hq','contact.hqval','contact.web','footer.back','footer.rights']
    out = {}
    for lang in langs:
        start = js.find(f'{lang}:{{')
        end = js.find(f'\n{langs[langs.index(lang)+1]}:{{') if langs.index(lang)+1 < len(langs) else js.find('\nfunction setLang')
        seg = js[start:end]
        d = {}
        for k in common_keys:
            pat = re.search(rf'"{k}":"((?:[^"\\]|\\.)*)"', seg)
            if pat:
                d[k] = pat.group(1).replace('\\"', '"').replace('\\u2019', '\u2019').replace('\\u2018', '\u2018').replace('\\u2014', '\u2014').replace('\\u00e9', '\u00e9').replace('\\u00e8', '\u00e8').replace('\\u00e0', '\u00e0').replace('\\u00ee', '\u00ee').replace('\\u2019', '\u2019').replace('\\u2014', '\u2014')
            else:
                pass
        out[lang] = d
    for lang in langs:
        if lang in NEW_COMMON and not out.get(lang):
            out[lang] = dict(NEW_COMMON[lang])
        elif lang in NEW_COMMON:
            for k, v in NEW_COMMON[lang].items():
                out[lang].setdefault(k, v)
    return out

def jsval(s):
    return json.dumps(s, ensure_ascii=False)

def build_hero(cfg, d):
    return f'''<section class="hero">
  <div class="container">
    <span class="eyebrow" data-i18n="hero.eyebrow">{d.get('hero.eyebrow','')}</span>
    <h1 data-i18n="hero.title">{d.get('hero.title','')}</h1>
    <div class="sub" data-i18n="hero.sub">{d.get('hero.sub','')}</div>
    <p class="lead" data-i18n="hero.lead">{d.get('hero.lead','')}</p>
    <div class="hero-cta">
      <a class="btn" href="#contact" data-i18n="hero.cta1">{d.get('hero.cta1','')}</a>
      <a class="btn btn-outline" href="{cfg['cta2_href']}" data-i18n="hero.cta2">{d.get('hero.cta2','')}</a>
    </div>
  </div>
</section>'''

def build_cards(sec, d):
    n = int(sec.get('n', 4))
    out = [f'''<section class="section">
  <div class="container">
    <h2 data-i18n="{sec['title']}">{d.get(sec['title'],'')}</h2>
    <p data-i18n="{sec['p']}">{d.get(sec['p'],'')}</p>
    <div class="grid">''']
    for i in range(1, n+1):
        out.append(f'''      <div class="card">
        <div class="num">0{i}</div>
        <div class="t" data-i18n="{sec['c']}{i}t">{d.get(f"{sec['c']}{i}t",'')}</div>
        <div class="d" data-i18n="{sec['c']}{i}d">{d.get(f"{sec['c']}{i}d",'')}</div>
      </div>''')
    out.append('  </div>\n  </div>\n</section>')
    return '\n'.join(out)

def build_table(sec, d):
    cols = sec.get('cols', 2)
    out = [f'''<section class="section">
  <div class="container">
    <h2 data-i18n="{sec['title']}">{d.get(sec['title'],'')}</h2>
    <p data-i18n="{sec['p']}">{d.get(sec['p'],'')}</p>
    <table>''']
    if sec.get('th'):
        ths = []
        for i in range(1, cols+1):
            k = f"{sec['th']}{i}"
            ths.append(f'<th data-i18n="{k}">{d.get(k,"")}</th>')
        out.append('  <tr>' + ''.join(ths) + '</tr>')
    for row in sec['rows']:
        tds = []
        for i, k in enumerate(row):
            tds.append(f'<td data-i18n="{k}">{d.get(k,"")}</td>')
        out.append('  <tr>' + ''.join(tds) + '</tr>')
    out.append('  </table>\n  </div>\n</section>')
    return '\n'.join(out)

def build_steps(sec, d):
    out = [f'''<section class="section">
  <div class="container">
    <h2 data-i18n="{sec['title']}">{d.get(sec['title'],'')}</h2>
    <p data-i18n="{sec['p']}">{d.get(sec['p'],'')}</p>
    <div class="steps">''']
    for i in range(1, sec.get('n',5)+1):
        out.append(f'''      <div class="step"><div class="t" data-i18n="{sec['s']}{i}t">{d.get(f"{sec['s']}{i}t",'')}</div><div class="d" data-i18n="{sec['s']}{i}d">{d.get(f"{sec['s']}{i}d",'')}</div></div>''')
    out.append('  </div>\n  </div>\n</section>')
    return '\n'.join(out)

def build_highlight(sec, d):
    return f'''<section class="section">
  <div class="container">
    <h2 data-i18n="{sec['title']}">{d.get(sec['title'],'')}</h2>
    <div class="highlight-box" data-i18n="{sec['p']}">{d.get(sec['p'],'')}</div>
  </div>
</section>'''

def build_faq(sec, d):
    out = [f'''<section class="section">
  <div class="container">
    <h2 data-i18n="{sec['title']}">{d.get(sec['title'],'')}</h2>''']
    for i in range(1, sec.get('n',5)+1):
        out.append(f'''    <div class="faq-item">
      <div class="q" data-i18n="faq.q{i}">{d.get(f'faq.q{i}','')}</div>
      <div class="a" data-i18n="faq.a{i}">{d.get(f'faq.a{i}','')}</div>
    </div>''')
    out.append('  </div>\n</section>')
    return '\n'.join(out)

def build_body(cfg, d):
    parts = []
    for sec in cfg['sections']:
        t = sec['type']
        if t == 'hero': parts.append(build_hero(cfg, d))
        elif t == 'cards': parts.append(build_cards(sec, d))
        elif t == 'table': parts.append(build_table(sec, d))
        elif t == 'steps': parts.append(build_steps(sec, d))
        elif t == 'highlight': parts.append(build_highlight(sec, d))
        elif t == 'faq': parts.append(build_faq(sec, d))
    return '\n'.join(parts)


NEW_COMMON = {
'it': {
 'cta.email': 'Email: info@ouzcable.com', 'cta.phone': 'Telefono: +998 99 851 6999',
 'cta.whatsapp': 'WhatsApp: +998 99 851 6999', 'cta.telegram': 'Telegram: @H99G99',
 'contact.email': 'Email:', 'contact.phone': 'Telefono:', 'contact.whatsapp': 'WhatsApp:',
 'contact.telegram': 'Telegram:', 'contact.hq': 'Sede:', 'contact.hqval': 'Cina · Export mondiale',
 'contact.web': 'Sito web:', 'footer.back': '← Torna alla home di OUZHI Cable',
 'footer.rights': 'Tutti i diritti riservati.',
},
'nl': {
 'cta.email': 'E-mail: info@ouzcable.com', 'cta.phone': 'Telefoon: +998 99 851 6999',
 'cta.whatsapp': 'WhatsApp: +998 99 851 6999', 'cta.telegram': 'Telegram: @H99G99',
 'contact.email': 'E-mail:', 'contact.phone': 'Telefoon:', 'contact.whatsapp': 'WhatsApp:',
 'contact.telegram': 'Telegram:', 'contact.hq': 'Hoofdkantoor:', 'contact.hqval': 'China · Wereldwijde export',
 'contact.web': 'Website:', 'footer.back': '← Terug naar de OUZHI Cable-homepage',
 'footer.rights': 'Alle rechten voorbehouden.',
},
'pl': {
 'cta.email': 'E-mail: info@ouzcable.com', 'cta.phone': 'Telefon: +998 99 851 6999',
 'cta.whatsapp': 'WhatsApp: +998 99 851 6999', 'cta.telegram': 'Telegram: @H99G99',
 'contact.email': 'E-mail:', 'contact.phone': 'Telefon:', 'contact.whatsapp': 'WhatsApp:',
 'contact.telegram': 'Telegram:', 'contact.hq': 'Siedziba:', 'contact.hqval': 'Chiny · Eksport globalny',
 'contact.web': 'Strona:', 'footer.back': '← Powrót do strony głównej OUZHI Cable',
 'footer.rights': 'Wszelkie prawa zastrzeżone.',
},
}


LANG_LABELS = {'en':'English','zh':'中文','ru':'Русский','ar':'العربية','fr':'Français','de':'Deutsch',
               'uk':'Українська','es':'Español','tr':'Türkçe','pt':'Português','mn':'Монгол',
               'it':'Italiano','nl':'Nederlands','pl':'Polski'}

def rebuild_topbar(topbar, langs):
    opts = '\n'.join(f'        <option value="{l}">{LANG_LABELS[l]}</option>' for l in langs)
    return re.sub(r'(<select id="langSelect"[^>]*>).*?(</select>)', lambda m: m.group(1) + '\n' + opts + '\n      ' + m.group(2), topbar, flags=re.S)

REL_ITEMS = [
    ('wind-power-cable.html', 'rel.i1', 'rel.d1'),
    ('solar-pv-cable.html', 'rel.i2', 'rel.d2'),
    ('data-center-power.html', 'rel.i3', 'rel.d3'),
    ('offshore-wind-cable.html', 'rel.i4', 'rel.d4'),
    ('ai-campus-power.html', 'rel.i5', 'rel.d5'),
    ('ai-computing.html', 'rel.i6', 'rel.d6'),
]

REL = {
'en': {
 'rel.title': 'Related Product Pages',
 'rel.p': 'Compare the cable construction for your application — each page covers the standards, ratings and procurement checks that matter at the quotation stage.',
 'rel.i1': 'Wind Power Cables', 'rel.d1': 'Tower torsion-flexible, 26/35 kV collector, −40 °C, 25-year design life',
 'rel.i2': 'Solar PV Cables', 'rel.d2': 'H1Z2Z2-K / PV1-F, XLPO insulation, 1500 V DC, EN 50618',
 'rel.i3': 'Data Center Power', 'rel.d3': '35 kV incoming feeder, A/B dual path, LSZH, IEC 60331',
 'rel.i4': 'Offshore Wind Cables', 'rel.d4': 'Water-blocked, corrugated sheath, steel wire armour',
 'rel.i5': 'AI Compute Campus Power', 'rel.d5': 'Campus 35 kV infeed down to 130 kW+ GPU rack feeders',
 'rel.i6': 'AI Computing Cable Overview', 'rel.d6': '35 kV cables for AI computing and high-density halls',
},
'zh': {
 'rel.title': '相关产品页',
 'rel.p': '按应用场景对比电缆结构——每页都列出报价阶段真正要核验的标准、规格与采购要点。',
 'rel.i1': '风电电缆', 'rel.d1': '塔筒耐扭、26/35kV 集电、-40℃、25 年设计寿命',
 'rel.i2': '光伏电缆', 'rel.d2': 'H1Z2Z2-K / PV1-F、XLPO 绝缘、1500V 直流、EN 50618',
 'rel.i3': '数据中心供电电缆', 'rel.d3': '35kV 进线、A/B 双路、LSZH、IEC 60331',
 'rel.i4': '海上风电电缆', 'rel.d4': '纵向阻水、皱纹护套、镀锌钢丝铠装',
 'rel.i5': 'AI 算力园区供电', 'rel.d5': '园区 35kV 进线直至 130kW+ GPU 机柜馈线',
 'rel.i6': '算力电缆总览', 'rel.d6': 'AI 算力与高密度机房用 35kV 电缆',
},
'ru': {
 'rel.title': 'Смежные страницы продукции',
 'rel.p': 'Сравните конструкцию кабеля по применению — на каждой странице нормы, параметры и проверки, важные на этапе котировки.',
 'rel.i1': 'Кабели для ветроэнергетики', 'rel.d1': 'Стойкость к кручению в башне, сбор 26/35 кВ, −40 °C, срок 25 лет',
 'rel.i2': 'Солнечные кабели', 'rel.d2': 'H1Z2Z2-K / PV1-F, изоляция XLPO, 1500 В DC, EN 50618',
 'rel.i3': 'Питание ЦОД', 'rel.d3': 'Ввод 35 кВ, пути A/B, LSZH, IEC 60331',
 'rel.i4': 'Кабели для морского ветра', 'rel.d4': 'Водоблокировка, гофрированная оболочка, стальная броня',
 'rel.i5': 'Питание ИИ-кампуса', 'rel.d5': 'Ввод 35 кВ кампуса до фидеров стоек 130 кВт+',
 'rel.i6': 'Обзор кабелей для ИИ', 'rel.d6': 'Кабели 35 кВ для ИИ и плотных залов',
},
'es': {
 'rel.title': 'Páginas de producto relacionadas',
 'rel.p': 'Compare la construcción del cable según la aplicación — cada página incluye normas, prestaciones y controles de compra relevantes al cotizar.',
 'rel.i1': 'Cables para eólica', 'rel.d1': 'Torsión en torre, colector 26/35 kV, −40 °C, vida útil 25 años',
 'rel.i2': 'Cables fotovoltaicos', 'rel.d2': 'H1Z2Z2-K / PV1-F, aislamiento XLPO, 1500 V DC, EN 50618',
 'rel.i3': 'Potencia para data center', 'rel.d3': 'Acometida 35 kV, rutas A/B, LSZH, IEC 60331',
 'rel.i4': 'Cables para eólica marina', 'rel.d4': 'Bloqueo de agua, cubierta corrugada, armadura de acero',
 'rel.i5': 'Potencia de campus de IA', 'rel.d5': 'Acometida 35 kV del campus a racks GPU de 130 kW+',
 'rel.i6': 'Panorama de cables para IA', 'rel.d6': 'Cables 35 kV para IA y salas de alta densidad',
},
'ar': {
 'rel.title': 'صفحات منتجات ذات صلة',
 'rel.p': 'قارن بنية الكابل حسب التطبيق — كل صفحة تشمل المعايير والتصنيفات ونقاط التحقق المهمة عند التسعير.',
 'rel.i1': 'كابلات طاقة الرياح', 'rel.d1': 'تحمل الالتواء في البرج، مجمع 26/35 ك.ف، −40 °م، عمر 25 عاماً',
 'rel.i2': 'كابلات الطاقة الشمسية', 'rel.d2': 'H1Z2Z2-K / PV1-F، عزل XLPO، 1500 فولت DC، EN 50618',
 'rel.i3': 'طاقة مراكز البيانات', 'rel.d3': 'دخول 35 ك.ف، مساران A/B، LSZH، IEC 60331',
 'rel.i4': 'كابلات الرياح البحرية', 'rel.d4': 'حجب الماء، غلاف مموج، تسليح فولاذي',
 'rel.i5': 'طاقة مجمع الذكاء الاصطناعي', 'rel.d5': 'دخول 35 ك.ف للمجمع حتى مغذيات رفوف 130 ك.و+',
 'rel.i6': 'نظرة عامة على كابلات الذكاء الاصطناعي', 'rel.d6': 'كابلات 35 ك.ف للذكاء الاصطناعي والقاعات عالية الكثافة',
},
'fr': {
 'rel.title': 'Pages produits associées',
 'rel.p': 'Comparez la construction du câble selon l\u2019application — chaque page donne les normes, caractéristiques et points de contrôle utiles au devis.',
 'rel.i1': 'Câbles éoliens', 'rel.d1': 'Torsion en tour, collecteur 26/35 kV, −40 °C, durée de vie 25 ans',
 'rel.i2': 'Câbles photovoltaïques', 'rel.d2': 'H1Z2Z2-K / PV1-F, isolation XLPO, 1500 V DC, EN 50618',
 'rel.i3': 'Alimentation data center', 'rel.d3': 'Arrivée 35 kV, chemins A/B, LSZH, IEC 60331',
 'rel.i4': 'Câbles éoliens en mer', 'rel.d4': 'Étanchéité à l\u2019eau, gaine ondulée, armure acier',
 'rel.i5': 'Alimentation campus IA', 'rel.d5': 'Arrivée 35 kV du campus aux feeders racks 130 kW+',
 'rel.i6': 'Panorama câbles IA', 'rel.d6': 'Câbles 35 kV pour IA et salles haute densité',
},
'de': {
 'rel.title': 'Verwandte Produktseiten',
 'rel.p': 'Vergleichen Sie den Kabelaufbau nach Anwendung — jede Seite nennt Normen, Werte und Prüfpunkte, die beim Angebot zählen.',
 'rel.i1': 'Windkraftkabel', 'rel.d1': 'Turm-Torsionsfestigkeit, 26/35-kV-Sammler, −40 °C, 25 Jahre',
 'rel.i2': 'Solarkabel', 'rel.d2': 'H1Z2Z2-K / PV1-F, XLPO-Isolierung, 1500 V DC, EN 50618',
 'rel.i3': 'Rechenzentrumsstrom', 'rel.d3': '35-kV-Einspeisung, A/B-Pfade, LSZH, IEC 60331',
 'rel.i4': 'Offshore-Windkabel', 'rel.d4': 'Wasserblockierung, Wellmantel, Stahldrahtbewehrung',
 'rel.i5': 'KI-Campus-Stromversorgung', 'rel.d5': '35-kV-Campus-Einspeisung bis 130-kW+-Rackfeeder',
 'rel.i6': 'KI-Kabel im Überblick', 'rel.d6': '35-kV-Kabel für KI und Hochdichtesäle',
},
'uk': {
 'rel.title': 'Суміжні сторінки продукції',
 'rel.p': 'Порівняйте конструкцію кабелю за застосуванням — на кожній сторінці норми, параметри й перевірки, важливі під час котирування.',
 'rel.i1': 'Кабелі для вітроенергетики', 'rel.d1': 'Стійкість до кручення в башті, збір 26/35 кВ, −40 °C, 25 років',
 'rel.i2': 'Сонячні кабелі', 'rel.d2': 'H1Z2Z2-K / PV1-F, ізоляція XLPO, 1500 В DC, EN 50618',
 'rel.i3': 'Живлення ЦОД', 'rel.d3': 'Ввід 35 кВ, шляхи A/B, LSZH, IEC 60331',
 'rel.i4': 'Кабелі для морського вітру', 'rel.d4': 'Водоблок, гофрована оболонка, сталева броня',
 'rel.i5': 'Живлення ШІ-кампусу', 'rel.d5': 'Ввід 35 кВ кампусу до фідерів стійок 130 кВт+',
 'rel.i6': 'Огляд кабелів для ШІ', 'rel.d6': 'Кабелі 35 кВ для ШІ та щільних залів',
},
'tr': {
 'rel.title': 'İlgili Ürün Sayfaları',
 'rel.p': 'Uygulamaya göre kablo yapısını karşılaştırın — her sayfa teklif aşamasında önemli standartları, değerleri ve kontrolleri verir.',
 'rel.i1': 'Rüzgâr Kabloları', 'rel.d1': 'Kule burulma dayanımı, 26/35 kV toplayıcı, −40 °C, 25 yıl ömür',
 'rel.i2': 'Güneş Kabloları', 'rel.d2': 'H1Z2Z2-K / PV1-F, XLPO yalıtım, 1500 V DC, EN 50618',
 'rel.i3': 'Veri Merkezi Gücü', 'rel.d3': '35 kV giriş, A/B yollar, LSZH, IEC 60331',
 'rel.i4': 'Denizüstü Rüzgâr Kabloları', 'rel.d4': 'Su blokajı, oluklu kılıf, çelik tel zırh',
 'rel.i5': 'AI Kampüs Gücü', 'rel.d5': 'Kampüs 35 kV girişinden 130 kW+ GPU raf beslemesine',
 'rel.i6': 'AI Kablo Genel Bakış', 'rel.d6': 'AI ve yüksek yoğunluklu salonlar için 35 kV kablolar',
},
'pt': {
 'rel.title': 'Páginas de produto relacionadas',
 'rel.p': 'Compare a construção do cabo por aplicação — cada página traz normas, valores e verificações relevantes na cotação.',
 'rel.i1': 'Cabos para eólica', 'rel.d1': 'Torção na torre, coletor 26/35 kV, −40 °C, vida de 25 anos',
 'rel.i2': 'Cabos fotovoltaicos', 'rel.d2': 'H1Z2Z2-K / PV1-F, isolação XLPO, 1500 V DC, EN 50618',
 'rel.i3': 'Energia para data center', 'rel.d3': 'Entrada 35 kV, caminhos A/B, LSZH, IEC 60331',
 'rel.i4': 'Cabos para eólica offshore', 'rel.d4': 'Bloqueio de água, cobertura corrugada, armadura de aço',
 'rel.i5': 'Energia de campus de IA', 'rel.d5': 'Entrada 35 kV do campus aos alimentadores de rack 130 kW+',
 'rel.i6': 'Visão geral de cabos para IA', 'rel.d6': 'Cabos 35 kV para IA e salas de alta densidade',
},
'mn': {
 'rel.title': 'Холбоотой бүтээгдэхүүний хуудас',
 'rel.p': 'Хэрэглээгээр кабелийн бүтцийг харьцуулна — хуудас бүрт үнийн саналд чухал стандарт, үзүүлэлт, шалгалтыг жагсаав.',
 'rel.i1': 'Салхины эрчим хүчний кабель', 'rel.d1': 'Цамхагийн эргэлтийг тэсвэрлэх, 26/35 кВ хураагуур, −40 °C, 25 жил',
 'rel.i2': 'Нарны кабель', 'rel.d2': 'H1Z2Z2-K / PV1-F, XLPO тусгаарлагч, 1500 В DC, EN 50618',
 'rel.i3': 'Өгөгдлийн төвийн цахилгаан', 'rel.d3': '35 кВ оролт, A/B зам, LSZH, IEC 60331',
 'rel.i4': 'Далайн салхины кабель', 'rel.d4': 'Усны блок, долгионт бүрхүүл, ган утас хуяг',
 'rel.i5': 'AI кампусын цахилгаан', 'rel.d5': 'Кампусын 35 кВ оролтоос 130 кВт+ GPU тавиурын тэжээл',
 'rel.i6': 'AI кабелийн тойм', 'rel.d6': 'AI ба өндөр нягтралтай залд зориулсан 35 кВ кабель',
},
'it': {
 'rel.title': 'Pagine prodotto correlate',
 'rel.p': 'Confronta la costruzione del cavo per applicazione — ogni pagina elenca norme, prestazioni e verifiche utili in fase di offerta.',
 'rel.i1': 'Cavi per eolico', 'rel.d1': 'Torsione in torre, collettore 26/35 kV, −40 °C, vita 25 anni',
 'rel.i2': 'Cavi fotovoltaici', 'rel.d2': 'H1Z2Z2-K / PV1-F, isolamento XLPO, 1500 V DC, EN 50618',
 'rel.i3': 'Alimentazione data center', 'rel.d3': 'Ingresso 35 kV, percorsi A/B, LSZH, IEC 60331',
 'rel.i4': 'Cavi eolico offshore', 'rel.d4': 'Barriera all’acqua, guaina corrugata, armatura in acciaio',
 'rel.i5': 'Alimentazione campus IA', 'rel.d5': 'Ingresso 35 kV del campus fino ai feeder rack 130 kW+',
 'rel.i6': 'Panoramica cavi IA', 'rel.d6': 'Cavi 35 kV per IA e sale ad alta densità',
},
'nl': {
 'rel.title': 'Gerelateerde productpagina’s',
 'rel.p': 'Vergelijk de kabelconstructie per toepassing — elke pagina noemt normen, waarden en controles die bij de offerte tellen.',
 'rel.i1': 'Windkabels', 'rel.d1': 'Torsie in de toren, 26/35 kV collector, −40 °C, 25 jaar levensduur',
 'rel.i2': 'Zonnepaneelkabels', 'rel.d2': 'H1Z2Z2-K / PV1-F, XLPO-isolatie, 1500 V DC, EN 50618',
 'rel.i3': 'Datacenter-voeding', 'rel.d3': '35 kV invoer, A/B-paden, LSZH, IEC 60331',
 'rel.i4': 'Offshore-windkabels', 'rel.d4': 'Waterdicht, golvende mantel, staaldraadwapening',
 'rel.i5': 'AI-campusvoeding', 'rel.d5': '35 kV campusinvoer tot 130 kW+ GPU-rackfeeder',
 'rel.i6': 'Overzicht AI-kabels', 'rel.d6': '35 kV-kabels voor AI en hoogdichte zalen',
},
'pl': {
 'rel.title': 'Powiązane strony produktowe',
 'rel.p': 'Porównaj budowę kabla według zastosowania — każda strona podaje normy, parametry i kontrole ważne przy wycenie.',
 'rel.i1': 'Kable do energetyki wiatrowej', 'rel.d1': 'Odporność na skręcanie w wieży, 26/35 kV, −40 °C, 25 lat',
 'rel.i2': 'Kable fotowoltaiczne', 'rel.d2': 'H1Z2Z2-K / PV1-F, izolacja XLPO, 1500 V DC, EN 50618',
 'rel.i3': 'Zasilanie centrów danych', 'rel.d3': 'Wejście 35 kV, tory A/B, LSZH, IEC 60331',
 'rel.i4': 'Kable morskie wiatrowe', 'rel.d4': 'Blokada wody, powłoka karbowana, pancerz stalowy',
 'rel.i5': 'Zasilanie kampusu AI', 'rel.d5': 'Wejście 35 kV kampusu do zasilania racków 130 kW+',
 'rel.i6': 'Przegląd kabli AI', 'rel.d6': 'Kable 35 kV dla AI i sal o wysokiej gęstości',
},
}

def build_related(cfg):
    d = REL['en']
    out = ['<section class="section">',
           '  <div class="container">',
           f'    <h2 data-i18n="rel.title">{d["rel.title"]}</h2>',
           f'    <p data-i18n="rel.p">{d["rel.p"]}</p>',
           '    <div class="grid">']
    items = list(REL_ITEMS) + [(r['href'], r['key'], None) for r in cfg.get('related', [])]
    en = cfg.get('_en', {})
    for href, kt, kd in items:
        if href == cfg['file']:
            continue
        t_val = d.get(kt) or en.get(kt, '')
        d_val = (d.get(kd) or en.get(kd, '')) if kd else ''
        out.append(f'''      <a class="card" href="https://ouzcable.com/{href}" style="text-decoration:none;display:block;color:inherit">
        <div class="t" data-i18n="{kt}">{t_val}</div>''' + (f'''
        <div class="d" data-i18n="{kd}">{d_val}</div>''' if kd else '') + '''
        <div style="margin-top:12px;color:var(--copper);font-size:13px;letter-spacing:.08em">→</div>
      </a>''')
    out.append('    </div>\n  </div>\n</section>')
    return '\n'.join(out)


def build(cfg, data_module):
    style, topbar, contact, footer, applyjs = load_src()
    common = extract_common_i18n(open(SRC, encoding='utf-8').read())
    langs = cfg.get('langs') or LANGS
    cfg['_en'] = data_module.I18N.get('en', {})

    # merge per-page i18n with common
    merged = {}
    for lang in langs:
        d = dict(data_module.I18N.get(lang, {}))
        d.update(common[lang])
        d.update(REL[lang])
        merged[lang] = d

    # head
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="https://ouzcable.com/{cfg["file"]}?lang={l}">\n' for l in langs)
    head = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{cfg['title']}</title>
<meta name="description" content="{cfg['desc']}">
<meta name="keywords" content="{cfg['keywords']}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="OUZHI Cable">
<link rel="canonical" href="https://ouzcable.com/{cfg['file']}">
{alt}<link rel="alternate" hreflang="x-default" href="https://ouzcable.com/{cfg['file']}">
<link rel="icon" type="image/png" href="favicon.png">
'''
    head += style
    head += '</head>\n<body>\n'

    body = build_body(cfg, data_module.I18N['en'])

    # I18N JS
    i18n_parts = []
    for lang in langs:
        pairs = [f'"{k}":{jsval(v)}' for k, v in merged[lang].items()]
        i18n_parts.append(f'{lang}:{{\n' + ',\n'.join(pairs) + '\n}')
    i18n_js = 'var I18N={\n' + ',\n'.join(i18n_parts) + '\n};\n'
    new_script = '<script>\n' + i18n_js + applyjs[applyjs.find('function setLang'):]

    ld = f'''<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Article","headline":"{cfg['ld_headline']}","url":"https://ouzcable.com/{cfg['file']}","author":{{"@type":"Organization","name":"OUZHI Cable","alternateName":"欧智电缆"}},"publisher":{{"@type":"Organization","name":"OUZHI Cable","logo":"https://ouzcable.com/logo-en.png"}},"description":"{cfg['ld_desc']}","mainEntity":{{"@type":"Organization","name":"OUZHI Cable","email":"info@ouzcable.com","telephone":"+998998516999"}}}}
</script>'''

    topbar = rebuild_topbar(topbar, langs)
    page = head + topbar + '\n' + body + build_related(cfg) + '\n' + contact + '\n' + footer + '\n' + new_script + '\n' + ld + '\n</body>\n</html>\n'
    out = cfg['file']
    open(out, 'w', encoding='utf-8').write(page)
    print('written', out, len(page), 'bytes')

if __name__ == '__main__':
    mod = sys.argv[1].replace('.py', '')
    import importlib.util
    spec = importlib.util.spec_from_file_location(mod, sys.argv[1])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    build(m.CFG, m)
