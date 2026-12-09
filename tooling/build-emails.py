#!/usr/bin/env python3
"""Генератор писем Ticket to Show на DS R14.

Запуск из корня репозитория: npm run build:emails  (или python3 tooling/build-emails.py)
Результат — самодостаточные HTML:
  emails/mailings/  — рассылки, светлая тема (MAILINGS_THEME): after-show, reschedule, reminder, promo, personal;
  emails/           — транзакционные, светлая тема: email-1-payment-confirmation, email-2-reminder
                      и витрина emails-all (оба письма + письмо после события).
Готовые HTML руками не править: меняешь шапку, футер, кнопку или текст здесь и пересобираешь.

Разметка — как у писем до редизайна: таблицы, цвета зафиксированы градиентом (тёмный режим
почтовиков их не перекрашивает), картинки с tickettoshow.ru. Цвета — hex из tokens.json:
почтовики не понимают var(--…), поэтому токены обеих тем продублированы ниже (THEMES).
"""
import os
import re

EMAILS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'emails')
OUT = os.path.join(EMAILS, 'mailings')
MAILINGS_THEME = 'light'   # тема рассылок; 'dark' — прежняя тёмная версия (14.9.0)
IMG = 'https://tickettoshow.ru'

# ── Токены R14 (tokens.json). Тема включается use_theme() перед сборкой письма ──
ACC = '#0047FF'
WHITE = '#FFFFFF'
THEMES = {
    'dark': dict(
        THEME='dark', INK='#0D0D0D',
        FOOT='#080808', FOOT_BTN='#111318', FOOT_LINE='#1F222A',   # футер темнее страницы (решение 20)
        N950='#111318', N900='#191C22', N850='#1F222A', N800='#262930', N700='#4A4A48', N600='#626260',
        N500='#7A7A78', N400='#8A8A88', N300='#A6A6A2', N200='#C0C0BC', N100='#D6D6D2',
        ACC_GHOST='#0B142A', DANGER_BG='#2D1010', DANGER_BD='#7A2020', FAINT='#08133D',
        TAGS={
            'red': ('#220A0A', '#F87171', '#441414'),
            'green': ('#0A2210', '#4ADE80', '#1A4428'),
            'orange': ('#221408', '#FB923C', '#442810'),
            'default': ('#191C22', '#A6A6A2', '#262930'),
        },
        BLOB={  # blob = жанр
            'cool': ('#06277F', '#15092A'),
            'warm': ('#4A1F00', '#2A1200'),
            'green': ('#0A2A0A', '#051205'),
            'purple': ('#200840', '#15092A'),
        },
    ),
    'light': dict(
        THEME='light', INK='#FFFFFF',
        FOOT='#F2F1EB', FOOT_BTN='#FAFAF7', FOOT_LINE='#E2E1DA',   # футер светлой темы — --n900
        N950='#FAFAF7', N900='#F2F1EB', N850='#EAE9E2', N800='#E2E1DA', N700='#B5B5B0', N600='#A8A8A5',
        N500='#888886', N400='#6A6A68', N300='#4A4A48', N200='#2D2D2B', N100='#0D0D0D',
        ACC_GHOST='#EAF0FF', DANGER_BG='#FEE2E2', DANGER_BD='#FCA5A5', FAINT=None,
        TAGS={
            'red': ('#FEE2E2', '#DC2626', '#FCA5A5'),
            'green': ('#DCFCE7', '#16A34A', '#86EFAC'),
            'orange': ('#FFEDD5', '#C2410C', '#FED7AA'),
            'default': ('#F2F1EB', '#4A4A48', '#E2E1DA'),
        },
        BLOB={
            'cool': ('#BFD0EE', '#E5DAEF'),
            'warm': ('#F2D5B0', '#F2DCC0'),
            'green': ('#C7E8C8', '#E5DAEF'),
            'purple': ('#DBC4F0', '#E5DAEF'),
        },
    ),
}


def use_theme(name):
    globals().update(THEMES[name])


use_theme('dark')

SANS = "'Manrope',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif"
DISP = "'Cormorant Garamond',Georgia,'Times New Roman',serif"   # только от 22px
HEAD = "'Forum',Georgia,'Times New Roman',serif"                # названия мельче 22px
NUM = "'Oranienbaum',Georgia,'Times New Roman',serif"           # числа: даты, цены

FONTS = ('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500'
         '&family=Forum&family=Oranienbaum&family=Manrope:wght@400;500;600;700;800&display=swap')


# ── Примитивы ──
def tc(c):
    """Цвет текста, который не перекрашивает тёмный режим почтовика."""
    return f'background-image:linear-gradient({c},{c});-webkit-background-clip:text;background-clip:text;color:transparent;'


def bg(c):
    return f'background-color:{c};background-image:linear-gradient({c},{c});'


def card(b, bd):
    """Фон + рамка, зафиксированные градиентами; радиус системы 2px."""
    return (f'border:1px solid transparent;border-radius:2px;background-color:{b};'
            f'background-image:linear-gradient({b},{b}),linear-gradient({bd},{bd});'
            f'background-origin:border-box;background-clip:padding-box,border-box;')


def clear(h):
    """Тот же цвет с нулевой прозрачностью — край радиального градиента."""
    return f'rgba({int(h[1:3], 16)},{int(h[3:5], 16)},{int(h[5:7], 16)},0)'


def blob(kind):
    core, mid = BLOB[kind]
    faint = f'radial-gradient(circle at 6% 0%,{FAINT} 0%,{clear(N900)} 48%),' if FAINT else ''
    return (f'background-color:{N900};'
            f'background-image:radial-gradient(circle at 82% 92%,{core} 0%,{mid} 38%,{clear(N900)} 72%),'
            f'{faint}linear-gradient({N900},{N900});')


def ty(s):
    """Неразрывные пробелы: перед тире, после предлогов, между числом и словом."""
    s = s.replace(' — ', '&nbsp;— ')
    s = re.sub(r'(?<![А-Яа-яЁёA-Za-z0-9&;])([А-Яа-яЁёA-Za-z]{1,2}) ', r'\1&nbsp;', s)
    s = re.sub(r'(\d) (?=[А-Яа-яЁё₽%])', r'\1&nbsp;', s)
    return s


def cl(c):
    return f' class="{c}"' if c else ''


def tbl(inner, width='100%', style='', cls=None, align=None, bgc=None):
    w = f'width:{width}px;' if width not in ('100%', 'auto') else ''
    wa = f' width="{width}"' if width != 'auto' else ''
    a = f' align="{align}"' if align else ''
    b = f' bgcolor="{bgc}"' if bgc else ''
    return (f'<table{cl(cls)} role="presentation"{wa} cellpadding="0" cellspacing="0" border="0"{a}{b}'
            f' style="{w}{style}">{inner}</table>')


def T(text, size, lh, color, weight=400, font=SANS, ls=None, upper=False, mb=0, align=None,
      cls=None, tag='p', extra=''):
    st = f'margin:0 0 {mb}px 0;font-family:{font};font-size:{size}px;font-weight:{weight};line-height:{lh}px;'
    if ls:
        st += f'letter-spacing:{ls};'
    if upper:
        st += 'text-transform:uppercase;'
    if align:
        st += f'text-align:{align};'
    st += extra + tc(color)
    return f'<{tag}{cl(cls)} style="{st}">{text}</{tag}>'


def S(text, color, extra=''):
    return f'<span style="{extra}{tc(color)}">{text}</span>'


def caption(text, mb=12, color=None, align=None):
    """Серая подпись капсом — один стиль (решение 5): 10px / 500 / .14em."""
    return T(text, 10, 14, color or N500, 500, ls='.14em', upper=True, mb=mb, align=align)


def eyebrow(text, mb=0, tag='p'):
    """Надзаголовок строкой (решение 4): 10px / 600 / .22em / n300."""
    return T(text, 10, 14, N300, 600, ls='.22em', upper=True, mb=mb, tag=tag)


def link(text, href='#', color=None, line=None):
    return (f'<a href="{href}" target="_blank" style="text-decoration:none;border-bottom:1px solid {line or ACC};'
            f'{tc(color or N100)}">{text}</a>')


def tag(text, kind, align=None):
    b, f, bd = TAGS[kind]
    inner = T(text, 10, 14, f, 600, ls='.16em', upper=True, tag='span', extra='display:block;white-space:nowrap;')
    return tbl(f'<tr><td style="padding:4px 10px;{card(b, bd)}">{inner}</td></tr>', width='auto', align=align)


def button(text, href='#', kind='primary', size='lg'):
    """Кнопки R14: капс, .16em; заливная 700 (всегда кобальт), контурные 600 со светлым текстом."""
    fs, lh = (12, 14) if size == 'lg' else (11, 14)
    if kind in ('primary', 'invert'):
        # invert — тёмная заливка: кнопка Apple Wallet в паре с контурной Google Wallet
        fill, color = (ACC, WHITE) if kind == 'primary' else (N100, INK)
        cell = f' bgcolor="{fill}" style="border-radius:2px;{bg(fill)}"'
        weight, pad = 700, ('17px 24px' if size == 'lg' else '13px 20px')
    else:
        border = ACC if kind == 'ghost-accent' else N700
        cell = f' bgcolor="{INK}" style="{card(INK, border)}"'
        color, weight, pad = N100, 600, ('16px 24px' if size == 'lg' else '12px 20px')
    a = (f'<a href="{href}" target="_blank" style="display:block;padding:{pad};font-family:{SANS};font-size:{fs}px;'
         f'font-weight:{weight};line-height:{lh}px;letter-spacing:.16em;text-transform:uppercase;text-align:center;'
         f'text-decoration:none;white-space:nowrap;">{S(text, color)}</a>')
    return tbl(f'<tr><td align="center"{cell}>{a}</td></tr>')


def line(color=None):
    return f'<div style="height:1px;line-height:1px;font-size:0;{bg(color or N850)}">&nbsp;</div>'


def row(inner, pad='0 32px', cls='pad', tr=''):
    return f'\n  <tr{tr}>\n    <td{cl(cls)} style="padding:{pad};">\n{inner}\n    </td>\n  </tr>'


def comment(text):
    return f'\n\n  <!-- ═══ {text} ═══ -->'


# ── Общие блоки ──
def header(label, tagline=None):
    """tagline — строка под логотипом или пара (логотип, подпись) в готовой вёрстке."""
    if isinstance(tagline, tuple):
        logo = ''.join(tagline)
        tagline = None
    else:
        logo = (f'<img class="logo" src="{IMG}/logo-post.png" alt="Ticket to Show" width="128" height="32"'
                f' style="display:block;width:128px;height:32px;border:0;">')
    if tagline:
        logo += T(tagline, 10, 14, N500, 500, ls='.14em', upper=True, extra='margin-top:12px;')
    inner = tbl(f'<tr><td valign="middle" style="vertical-align:middle;">{logo}</td>'
                f'<td align="right" valign="middle" style="vertical-align:middle;">{label}</td></tr>')
    return (comment('ШАПКА') + row(inner, '28px 32px 24px', 'pad hdr')
            + row(line(), '0 32px'))


def hero(title, lead=None, over=None, pre='', post=''):
    parts = [pre]
    if over:
        parts.append(eyebrow(over, mb=16))
    parts.append(T(title, 40, 44, N100, 500, font=DISP, tag='h1', cls='h1'))
    if lead:
        parts.append(T(lead, 15, 26, N300, mb=0, cls='lead', extra='margin-top:16px;'))
    parts.append(post)
    return comment('ЗАГОЛОВОК') + row(''.join(parts), '48px 32px 0', 'pad hero')


def event_h(title, meta, kind, size=56, cls_thumb=''):
    thumb = tbl(f'<tr><td class="{cls_thumb}" width="{size}" height="{size}" style="width:{size}px;height:{size}px;'
                f'font-size:0;line-height:0;border-radius:2px;{blob(kind)}">&nbsp;</td></tr>', width=str(size))
    return tbl(
        f'<tr>'
        f'<td width="{size}" valign="middle" style="width:{size}px;padding:16px;vertical-align:middle;">'
        f'<!-- обложка события: в проде <img> {size}×{size} -->{thumb}</td>'
        f'<td valign="middle" style="vertical-align:middle;padding:16px 20px 16px 0;">'
        f'{T(ty(title), 19, 24, N100, font=HEAD, mb=4, cls="ev-title")}'
        f'{T(meta, 12, 18, N500)}</td></tr>',
        style=card(N950, N800), bgc=N950)


SOCIALS = [('tg-post.png', 'Telegram', 18, 13), ('tt-post.png', 'TikTok', 18, 18), ('yt-post.png', 'YouTube', 18, 18)]


def rampa():
    """Разделитель «Рампа» над футером (как .footer-top-line ядра): линия — кобальт и фиолетовый к краям,
    приглушённая сердцевина по центру; свечение только вверх. Почтовикам без градиентов остаются
    фон страницы и ровная линия --foot-line."""
    core = '39,97,247' if THEME == 'dark' else '2,60,211'   # 18 % --n100 в кобальт
    glow = (f'radial-gradient(30% 90% at 43% 100%,rgba(0,71,255,.11) 0%,rgba(0,71,255,0) 70%),'
            f'radial-gradient(24% 75% at 60% 100%,rgba(139,92,246,.11) 0%,rgba(139,92,246,0) 70%),'
            f'radial-gradient(44% 60% at 52% 100%,rgba(0,71,255,.07) 0%,rgba(0,71,255,0) 75%)')
    line_g = (f'linear-gradient(90deg,rgba(0,71,255,0) 0%,rgba(0,71,255,.18) 20%,rgba(139,92,246,.36) 37%,'
              f'rgba({core},.8) 50%,rgba(139,92,246,.32) 64%,rgba(0,71,255,.14) 82%,rgba(0,71,255,0) 100%)')
    return (f'\n      <!-- «Рампа»: свечение вверх и линия -->'
            f'\n      <div style="height:40px;line-height:40px;font-size:0;background-color:{INK};'
            f'background-image:{glow};">&nbsp;</div>'
            f'\n      <div style="height:1px;line-height:1px;font-size:0;background-color:{FOOT_LINE};'
            f'background-image:{line_g};">&nbsp;</div>')


def footer(extra_link=None, unsub='Отписаться'):
    """Футер R14: темнее страницы, сверху разделитель «Рампа»."""
    icons = ''.join(
        f'<td style="padding-right:8px;"><a href="#" target="_blank" style="display:block;text-decoration:none;">'
        + tbl(f'<tr><td width="36" height="36" align="center" valign="middle" style="width:36px;height:36px;'
              f'text-align:center;vertical-align:middle;{card(FOOT_BTN, FOOT_LINE)}">'
              f'<img src="{IMG}/{f}" alt="{alt}" width="{w}" height="{h}" style="display:inline-block;'
              f'vertical-align:middle;width:{w}px;height:{h}px;border:0;"></td></tr>', width='36')
        + '</a></td>'
        for f, alt, w, h in SOCIALS)
    team = T('С&nbsp;уважением, команда ' + S('Ticket&nbsp;to&nbsp;Show', N100), 13, 20, N400,
             mb=(10 if extra_link else 0))
    ref = T(link(extra_link, color=N300, line=N700), 13, 20, N300) if extra_link else ''
    copy = T('©&nbsp;2026 Ticket To&nbsp;Show&nbsp;&nbsp;·&nbsp;&nbsp;' + link(unsub, color=N500, line=N700),
             11, 16, N600)
    inner = (
        rampa()
        + '\n      ' + tbl(
            row(team + ref, '32px 32px 0', 'pad foot')
            + row(tbl(f'<tr>{icons}</tr>', width='auto'), '20px 32px 24px')
            + row(line(FOOT_LINE), '0 32px')
            + row(copy, '18px 32px 32px'),
            style='width:100%;max-width:600px;', cls='ew', align='center'))
    return (comment('ФУТЕР (на всю ширину, темнее страницы)')
            + f'\n<tr>\n  <td bgcolor="{FOOT}" style="{bg(FOOT)}">{inner}\n  </td>\n</tr>')


BASE_CSS = """
    body, table, td, a { -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%; }
    table, td { mso-table-lspace: 0pt; mso-table-rspace: 0pt; border-collapse: collapse; }
    img { -ms-interpolation-mode: bicubic; border: 0; outline: none; text-decoration: none; display: block; }
    a { text-decoration: none; }
    body { margin: 0; padding: 0; width: 100% !important; background-color: %INK%;
           -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
    @media only screen and (max-width: 600px) {
      .ew { width: 100% !important; max-width: 100% !important; }
      .pad { padding-left: 20px !important; padding-right: 20px !important; }
      .hdr { padding-top: 20px !important; padding-bottom: 18px !important; }
      .logo { width: 112px !important; height: 28px !important; }
      .hero { padding-top: 36px !important; }
      .h1 { font-size: 30px !important; line-height: 34px !important; }
      .lead { font-size: 14px !important; line-height: 22px !important; }
      .sec { padding-top: 28px !important; }
      .end { padding-bottom: 40px !important; }
      .foot { padding-top: 28px !important; }
      .card-pad { padding: 20px !important; }
      .ev-title { font-size: 17px !important; line-height: 22px !important; }
      .hide-mob { display: none !important; }
      .show-mob { display: table-row !important; }
      .col { display: block !important; width: 100% !important; box-sizing: border-box !important; }
      .col-l { padding: 0 0 12px 0 !important; }
      .col-r { padding: 0 0 12px 0 !important; }%EXTRA%
    }
"""


def head(title, extra_css=''):
    css = BASE_CSS.replace('%EXTRA%', extra_css).replace('%INK%', INK)
    scheme = 'dark' if THEME == 'dark' else 'light only'
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="x-apple-disable-message-reformatting">
  <meta name="color-scheme" content="{scheme}">
  <meta name="supported-color-schemes" content="{scheme}">
  <title>{title}</title>
  <link href="{FONTS}" rel="stylesheet">
  <style>{css}  </style>
</head>"""


def email(label, body, foot, tagline=None):
    """Письмо целиком: таблица на всю ширину — шапка, тело, футер."""
    theme = 'тёмная' if THEME == 'dark' else 'светлая'
    return f"""<!-- Ticket to Show · письмо на DS R14 ({theme} тема) -->
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{INK}" style="{bg(INK)}">
<tr>
  <td align="center" bgcolor="{INK}" style="{bg(INK)}">

<!-- ══════════════ WRAPPER 600px ══════════════ -->
<table class="ew" role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{INK}"
       style="width:100%;max-width:600px;{bg(INK)}">
{header(label, tagline)}{body}

</table>
<!-- ══════════════ /WRAPPER ══════════════ -->

  </td>
</tr>{foot}
</table>"""


def page(title, label, body, foot, extra_css='', preheader=None, tagline=None):
    pre = (f'<div style="display:none;max-height:0;overflow:hidden;opacity:0;mso-hide:all;">{preheader}</div>\n\n'
           if preheader else '')
    return f"""{head(title, extra_css)}
<body bgcolor="{INK}" style="margin:0;padding:0;{bg(INK)}">

{pre}{email(label, body, foot, tagline)}

</body>
</html>
"""


# ════════════════════════════════════════════════════════════════════
# 1. ПИСЬМО ПОСЛЕ СПЕКТАКЛЯ (новое, строго по ТЗ)
# ════════════════════════════════════════════════════════════════════
def after_show():
    review = (T(ty('Если будет желание — можно поделиться впечатлением на Яндексе, нам это важно.'),
                15, 26, N300, cls='lead', mb=28, extra='margin-top:16px;')
              + '\n      <!-- ссылка на отзыв в Яндексе -->\n      ' + button('Поделиться впечатлением'))
    body = hero('Надеемся, вам понравилось мероприятие', post=review)

    body += comment('ЕЩЁ СОБЫТИЯ')
    body += row(line(), '40px 32px 0', 'pad sec')
    body += row(T(ty('Если захотите продолжить — можем порекомендовать ещё несколько событий в похожем формате.'),
                  15, 26, N300, cls='lead'), '32px 32px 0', 'pad sec')

    items = ['публикуем только лучшие события Москвы',
             'даём ранний доступ к покупке билетов',
             'иногда делаем персональные условия и пригласительные']
    lst = tbl(''.join(
        f'<tr><td width="22" valign="top" style="width:22px;padding:5px 0;vertical-align:top;">'
        f'{T("—", 14, 22, N600)}</td>'
        f'<td valign="top" style="padding:5px 0;vertical-align:top;">{T(ty(t), 14, 22, N200)}</td></tr>'
        for t in items))
    icon = tbl(f'<tr><td width="40" height="40" align="center" valign="middle" style="width:40px;height:40px;'
               f'text-align:center;vertical-align:middle;{card(N900, N850)}">'
               f'<img src="{IMG}/tg-post.png" alt="" width="18" height="13" style="display:inline-block;'
               f'vertical-align:middle;width:18px;height:13px;border:0;"></td></tr>', width='40')
    tg = tbl(
        f'<tr><td class="card-pad" style="padding:28px;">'
        + tbl(f'<tr><td width="40" valign="middle" style="width:40px;vertical-align:middle;">{icon}</td>'
              f'<td valign="middle" style="vertical-align:middle;padding-left:16px;">'
              f'{T(ty("Также для клиентов у нас есть ") + S("Telegram-канал,", N100, "white-space:nowrap;") + " где&nbsp;мы:", 15, 22, N100, 500)}</td></tr>')
        + f'<div style="height:14px;line-height:14px;font-size:0;">&nbsp;</div>{lst}'
        + '<div style="height:24px;line-height:24px;font-size:0;">&nbsp;</div>'
        + '<!-- ссылка на Telegram-канал -->' + button('Присоединиться', kind='ghost-accent')
        + '</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('TELEGRAM-КАНАЛ') + row(tg, '24px 32px 0')

    body += comment('ПОДБОР ПО ВКУСУ')
    body += row(T(ty('Если хотите, можем подобрать мероприятия под ваш вкус — ') + S('просто напишите.', N100),
                  15, 26, N300, cls='lead'), '32px 32px 56px', 'pad sec end')
    return page('Надеемся, вам понравилось мероприятие — Ticket to Show', eyebrow('Спасибо', tag='span'),
                body, footer())


# ════════════════════════════════════════════════════════════════════
# 2. ПЕРЕНОС ДАТЫ
# ════════════════════════════════════════════════════════════════════
def reschedule():
    warn = tbl(f'<tr><td width="44" height="44" align="center" valign="middle" style="width:44px;height:44px;'
               f'text-align:center;vertical-align:middle;{card(DANGER_BG, DANGER_BD)}">'
               f'{T("!", 22, 24, TAGS["red"][1], 700, align="center")}</td></tr>', width='44')
    body = hero('Дата мероприятия изменилась',
                ty('Организаторы перенесли событие. Ваши билеты действительны. Если новая дата не подходит — оформите возврат.'),
                pre=warn + '<div style="height:20px;line-height:20px;font-size:0;">&nbsp;</div>')

    body += comment('СОБЫТИЕ') + row(
        event_h('Спиваков и Герзмава', 'Дом музыки&nbsp;&nbsp;·&nbsp;&nbsp;Партер, ряд&nbsp;6, места&nbsp;<span style="white-space:nowrap;">11–12</span>', 'cool'),
        '32px 32px 0', 'pad sec')

    def date_card(label, date, sub, active):
        b, bd = (ACC_GHOST, ACC) if active else (N950, N800)
        num, subc, lab = (N100, N300, N300) if active else (N500, N500, N500)
        return tbl(f'<tr><td class="date-pad" style="padding:18px 20px;">'
                   f'{caption(label, mb=8, color=lab)}'
                   f'{T(date, 28, 32, num, font=NUM, cls="num-lg", mb=4)}'
                   f'{T(sub, 12, 18, subc, cls="date-sub")}</td></tr>',
                   style=card(b, bd), bgc=b)
    dates = tbl(
        '<tr>'
        f'<td width="47%" valign="top" style="width:47%;vertical-align:top;">'
        f'{date_card("Было", "18&nbsp;мая", "19:00&nbsp;·&nbsp;отменено", False)}</td>'
        f'<td class="arrow" width="6%" align="center" valign="middle" style="width:6%;text-align:center;vertical-align:middle;">'
        f'{T("→", 16, 20, N600, align="center")}</td>'
        f'<td width="47%" valign="top" style="width:47%;vertical-align:top;">'
        f'{date_card("Стало", "15&nbsp;июня", "19:00&nbsp;·&nbsp;те&nbsp;же места", True)}</td>'
        '</tr>')
    body += comment('БЫЛО → СТАЛО') + row(dates, '12px 32px 0')

    def action(sym, kind, title, desc):
        b, f, bd = TAGS[kind]
        ic = tbl(f'<tr><td width="32" height="32" align="center" valign="middle" style="width:32px;height:32px;'
                 f'text-align:center;vertical-align:middle;{card(b, bd)}">'
                 f'{T(sym, 15, 18, f, 700, align="center")}</td></tr>', width='32')
        return (f'<tr><td width="32" valign="middle" style="width:32px;padding:16px 0 16px 20px;vertical-align:middle;">{ic}</td>'
                f'<td valign="middle" style="vertical-align:middle;padding:16px 20px 16px 16px;">'
                f'{T(title, 14, 20, N100, 600, mb=2)}{T(desc, 12, 18, N500)}</td></tr>')
    acts = tbl(
        action('&#10003;&#65038;', 'green', 'Пойти на новую дату', 'Подтвердить, билеты действительны')
        + f'<tr><td colspan="2" style="padding:0 20px;">{line()}</td></tr>'
        + action('&#8592;', 'orange', 'Вернуть деньги', ty('Полный возврат на карту в течение 5 дней')),
        style=card(N950, N800), bgc=N950)
    body += comment('ВЫБОР ДЕЙСТВИЯ') + row(caption('Выберите действие') + acts, '32px 32px 0', 'pad sec')

    body += comment('КНОПКИ') + row(
        button('Подтвердить новую дату')
        + '<div style="height:8px;line-height:8px;font-size:0;">&nbsp;</div>'
        + button('Оформить возврат', kind='ghost'),
        '32px 32px 56px', 'pad sec end')

    css = """
      .date-pad { padding: 14px !important; }
      .num-lg { font-size: 22px !important; line-height: 26px !important; }
      .date-sub { font-size: 11px !important; line-height: 16px !important; }"""
    return page('Дата мероприятия изменилась — Ticket to Show', tag('Важное', 'red', align='right'),
                body, footer('Правила возврата'), css)


# ════════════════════════════════════════════════════════════════════
# 3. НАПОМИНАНИЕ В ДЕНЬ СОБЫТИЯ
# ════════════════════════════════════════════════════════════════════
def reminder():
    body = hero(ty('Напоминаем — сегодня в ') + S('19:00', ACC) + ty(' у вас мероприятие!'))

    body += comment('СОБЫТИЕ') + row(
        event_h('Аида Гарифуллина и Пётр Дранга', 'Московская консерватория', 'purple'), '32px 32px 0', 'pad sec')

    def cell(label, value):
        return (f'<td width="50%" valign="top" class="time-pad" style="width:50%;padding:18px 20px;vertical-align:top;">'
                f'{caption(label, mb=6)}{T(value, 30, 34, N100, font=NUM, cls="num-lg")}</td>')
    when = tbl('<tr>' + cell('Время', '19:00')
               + f'<td width="1" style="width:1px;font-size:0;line-height:0;{bg(N800)}">&nbsp;</td>'
               + cell('Дата', '22&nbsp;апреля') + '</tr>',
               style=card(N950, N800), bgc=N950)
    body += comment('ВРЕМЯ И ДАТА') + row(when, '12px 32px 0')

    seats = ['Партер, ряд&nbsp;4, место 15', 'Партер, ряд&nbsp;4, место 16']
    rows_ = line() + ''.join(
        tbl(f'<tr><td valign="middle" style="padding:13px 0;vertical-align:middle;">{T(s, 14, 20, N200)}</td>'
            f'<td align="right" valign="middle" style="padding:13px 0;vertical-align:middle;">'
            f'{T("×1", 13, 20, N500, align="right")}</td></tr>') + line()
        for s in seats)
    body += comment('МЕСТА') + row(caption('Места', mb=10) + rows_, '32px 32px 0', 'pad sec')

    body += comment('СКАЧАТЬ БИЛЕТЫ') + row(button('Скачать билет/ы&nbsp;(PDF)'), '28px 32px 0', 'pad sec')

    qr = tbl(f'<tr><td width="104" height="104" align="center" valign="middle" style="width:104px;height:104px;'
             f'text-align:center;vertical-align:middle;{card(N900, N800)}">'
             f'<!-- QR-код менеджера: в проде <img> 104×104 -->{caption("QR", mb=0, align="center")}</td></tr>',
             width='104')
    qr_card = tbl(
        f'<tr><td width="104" valign="middle" style="width:104px;padding:16px;vertical-align:middle;">{qr}</td>'
        f'<td valign="middle" style="vertical-align:middle;padding:16px 24px 16px 4px;">'
        + T(ty('Сканируйте QR для связи с менеджером или ') + link('перейдите по ссылке') + '.', 13, 21, N300)
        + '</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('QR МЕНЕДЖЕРА (десктоп)') + row(qr_card, '12px 32px 56px', 'pad', tr=' class="hide-mob"')
    body += (comment('СВЯЗАТЬСЯ С МЕНЕДЖЕРОМ (мобильный)')
             + row(button('Связаться с менеджером', kind='ghost'), '8px 20px 40px', 'pad',
                   tr=' class="show-mob" style="display:none;"'))

    css = """
      .time-pad { padding: 16px !important; }
      .num-lg { font-size: 24px !important; line-height: 28px !important; }"""
    return page('Напоминаем: сегодня мероприятие — Ticket to Show', eyebrow('Напоминание', tag='span'),
                body, footer('Возврат билетов'), css)


# ════════════════════════════════════════════════════════════════════
# 4. ПРОМОКОД
# ════════════════════════════════════════════════════════════════════
def promo():
    body = hero(ty('Скидка ') + S('15%', ACC) + ty(' на лучшие события'),
                ty('Специально для вас — персональный промокод со скидкой 15% на любое событие.'),
                over='Эксклюзивное предложение')

    code = tbl(f'<tr><td class="code-pad" style="padding:14px 22px 14px 29px;border:1px dashed {N700};border-radius:2px;{bg(N900)}">'
               f'{T("BACK15", 30, 36, N100, 700, ls=".24em", align="center", cls="promo-code")}</td></tr>',
               width='auto', align='center', bgc=N900)
    pc = tbl(
        f'<tr><td class="card-pad" align="center" style="padding:28px 24px;text-align:center;">'
        f'{caption("Ваш промокод", mb=14, align="center")}{code}'
        f'<div style="height:14px;line-height:14px;font-size:0;">&nbsp;</div>'
        f'{T(ty("Скидка 15% на любое событие"), 13, 20, N300, align="center", mb=12)}'
        f'{tag("до 31 марта 2026", "orange", align="center")}</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('ПРОМОКОД') + row(pc, '32px 32px 0', 'pad sec')

    events = [
        ('Светлана Сурганова и оркестр', 'Кремлёвский дворец', '14&nbsp;апр&nbsp;·&nbsp;19:30', '2&nbsp;940&nbsp;₽', '2&nbsp;500&nbsp;₽', 'warm'),
        ('Аида Гарифуллина и Пётр Дранга', 'Московская консерватория', '31&nbsp;мая&nbsp;·&nbsp;19:00', '8&nbsp;235&nbsp;₽', '7&nbsp;000&nbsp;₽', 'purple'),
        ('Ричард Клайдерман', 'Дом музыки', '18&nbsp;июн&nbsp;·&nbsp;19:00', '4&nbsp;115&nbsp;₽', '3&nbsp;500&nbsp;₽', 'cool'),
    ]
    cards = []
    for name, venue, when, old, new, kind in events:
        chip = tbl(f'<tr><td style="padding:5px 9px;{card(N950, N800)}">'
                   f'{T(when, 10, 14, N200, 600, ls=".14em", upper=True, tag="span", extra="display:block;white-space:nowrap;")}'
                   f'</td></tr>', width='auto')
        price = tbl(
            f'<tr><td valign="middle" style="padding-right:10px;vertical-align:middle;">'
            # зачёркивание рисуется цветом текста — здесь цвет обычный, не градиентом
            f'<span style="font-family:{NUM};font-size:16px;line-height:20px;color:{N500};text-decoration:line-through;">{old}</span></td>'
            f'<td valign="middle" style="padding-right:12px;vertical-align:middle;">{T(new, 22, 26, N100, font=NUM)}</td>'
            f'<td valign="middle" style="vertical-align:middle;">{tag("&minus;15%", "green")}</td></tr>',
            width='auto')
        cards.append(tbl(
            f'<tr><td class="cover" height="180" valign="bottom" style="height:180px;padding:14px;vertical-align:bottom;'
            f'{blob(kind)}"><!-- обложка события: в проде фон-картинка 536×180 -->{chip}</td></tr>'
            f'<tr><td class="card-pad" style="padding:18px 20px 20px;">'
            f'{T(ty(name), 20, 26, N100, font=HEAD, mb=4, cls="ev-title")}{T(venue, 12, 18, N500, mb=14)}'
            f'{line(N800)}<div style="height:14px;line-height:14px;font-size:0;">&nbsp;</div>{price}</td></tr>',
            style=card(N950, N800), bgc=N950))
    gap = '<div style="height:12px;line-height:12px;font-size:0;">&nbsp;</div>'
    body += comment('СОБЫТИЯ СО СКИДКОЙ') + row(caption('События со скидкой') + gap.join(cards), '32px 32px 0', 'pad sec')

    body += comment('КНОПКА') + row(button('Воспользоваться скидкой'), '32px 32px 56px', 'pad sec end')
    css = """
      .cover { height: 150px !important; }
      .promo-code { font-size: 24px !important; line-height: 30px !important; }"""
    return page('Скидка 15% на лучшие события — Ticket to Show', eyebrow('Только для вас', tag='span'),
                body, footer(), css)


# ════════════════════════════════════════════════════════════════════
# 5. ПЕРСОНАЛЬНАЯ ПОДБОРКА
# ════════════════════════════════════════════════════════════════════
def personal():
    body = hero('События, которые вам&nbsp;понравятся',
                ty('На основе ваших прошлых покупок. Бронируйте, пока есть места.'),
                over='Персональная подборка&nbsp;&nbsp;·&nbsp;&nbsp;Март 2026')

    thumb = tbl(f'<tr><td class="thumb-lg" width="88" height="88" style="width:88px;height:88px;font-size:0;line-height:0;'
                f'border-radius:2px;{blob("cool")}">&nbsp;</td></tr>', width='88')
    date_chip = tbl(f'<tr><td style="padding:5px 10px;{card(N900, N800)}">'
                    f'{T("ср,&nbsp;22&nbsp;апр,&nbsp;19:00", 12, 16, N200, 500, tag="span", extra="display:block;white-space:nowrap;")}'
                    f'</td></tr>', width='auto')
    meta_row = tbl(
        f'<tr><td class="col meta-chip" valign="middle" style="padding-right:14px;vertical-align:middle;">{date_chip}</td>'
        f'<td class="col" valign="middle" style="vertical-align:middle;white-space:nowrap;">'
        f'{S("от&nbsp;", N500, f"font-family:{SANS};font-size:12px;line-height:24px;")}'
        f'{S("7&nbsp;000&nbsp;₽", N100, f"font-family:{NUM};font-size:22px;line-height:24px;")}</td></tr>',
        width='auto')
    featured = tbl(
        f'<tr><td class="thumb-lg-cell" width="88" valign="top" style="width:88px;padding:16px;vertical-align:top;">'
        f'<!-- обложка события: в проде <img> 88×88 -->{thumb}</td>'
        f'<td valign="top" style="vertical-align:top;padding:16px 20px 16px 0;">'
        f'{caption("Классика&nbsp;·&nbsp;6+", mb=6)}'
        f'{T("Аида Гарифуллина и&nbsp;Пётр Дранга", 20, 26, N100, font=HEAD, mb=4, cls="ev-title")}'
        f'{T("Московская консерватория", 12, 18, N500, mb=12)}{meta_row}</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('ХИТ ПРОДАЖ') + row(caption('&#9733;&nbsp;Хит продаж') + featured, '36px 32px 0', 'pad sec')

    recs = [
        ('Спектакль&nbsp;·&nbsp;16+', 'Два поэта. Две эпохи', 'Дом музыки', 'пн,&nbsp;30&nbsp;мар,&nbsp;19:00', '5&nbsp;000&nbsp;₽', 'warm'),
        ('Классика&nbsp;·&nbsp;6+', 'Paolo Baccianella', 'Дом музыки', 'ср,&nbsp;22&nbsp;апр,&nbsp;19:00', '2&nbsp;000&nbsp;₽', 'cool'),
        ('Классика&nbsp;·&nbsp;12+', 'Спиваков и&nbsp;Герзмава', 'Дом музыки', 'пн,&nbsp;18&nbsp;мая,&nbsp;19:00', '5&nbsp;000&nbsp;₽', 'purple'),
        ('Классика&nbsp;·&nbsp;12+', 'Ван Гог. Письма к&nbsp;брату', 'Дом музыки', 'сб,&nbsp;23&nbsp;мая,&nbsp;19:00', '2&nbsp;500&nbsp;₽', 'green'),
    ]

    def rec_card(cat, name, venue, when, price, kind):
        chip = tbl(f'<tr><td style="padding:4px 10px;{card(N950, N800)}">'
                   f'{S("от&nbsp;", N500, f"font-family:{SANS};font-size:11px;line-height:20px;")}'
                   f'{S(price, N100, f"font-family:{NUM};font-size:16px;line-height:20px;")}</td></tr>', width='auto')
        buy = tbl(f'<tr><td bgcolor="{ACC}" style="border-radius:2px;{bg(ACC)}">'
                  f'<a href="#" target="_blank" style="display:block;padding:10px 14px;font-family:{SANS};font-size:11px;'
                  f'font-weight:700;line-height:14px;letter-spacing:.16em;text-transform:uppercase;text-decoration:none;'
                  f'white-space:nowrap;">{S("Купить", WHITE)}</a></td></tr>', width='auto', align='right')
        foot_ = tbl(f'<tr><td valign="middle" style="vertical-align:middle;">'
                    f'{T(when, 12, 16, N300, extra="white-space:nowrap;")}</td>'
                    f'<td align="right" valign="middle" style="vertical-align:middle;">{buy}</td></tr>')
        return tbl(
            f'<tr><td class="cover-sm" height="120" valign="bottom" style="height:120px;padding:12px;vertical-align:bottom;'
            f'{blob(kind)}"><!-- обложка события: в проде фон-картинка -->{chip}</td></tr>'
            f'<tr><td style="padding:14px 16px 16px;">{caption(cat, mb=6)}'
            f'{T(name, 17, 22, N100, font=HEAD, mb=4)}{T(venue, 12, 18, N500, mb=14)}{foot_}</td></tr>',
            style=card(N950, N800), bgc=N950)

    grid = ''
    for i in range(0, len(recs), 2):
        l_, r_ = recs[i], recs[i + 1]
        grid += tbl(
            f'<tr><td class="col col-l" width="50%" valign="top" style="width:50%;padding:0 6px 12px 0;vertical-align:top;">'
            f'{rec_card(*l_)}</td>'
            f'<td class="col col-r" width="50%" valign="top" style="width:50%;padding:0 0 12px 6px;vertical-align:top;">'
            f'{rec_card(*r_)}</td></tr>')
    body += comment('ТАКЖЕ РЕКОМЕНДУЕМ') + row(caption('Также рекомендуем') + grid, '32px 32px 0', 'pad sec')

    banner = tbl(
        f'<tr><td class="col banner-txt" valign="middle" style="padding:22px 24px;vertical-align:middle;">'
        f'{T(ty("Ещё больше событий в Москве"), 20, 26, N100, font=HEAD, mb=4)}'
        f'{T("Обновляется каждый день", 12, 18, N500)}</td>'
        f'<td class="col banner-btn" width="150" valign="middle" style="width:150px;padding:22px 24px 22px 0;vertical-align:middle;">'
        f'{button("Открыть&nbsp;&rarr;", size="md")}</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('ВСЕ СОБЫТИЯ') + row(banner, '0 32px 56px', 'pad end')

    css = """
      .thumb-lg-cell { width: 64px !important; padding: 14px !important; }
      .meta-chip { padding: 0 0 8px 0 !important; }
      .thumb-lg { width: 64px !important; height: 64px !important; }
      .cover-sm { height: 140px !important; }
      .banner-txt { padding: 20px 20px 16px !important; }
      .banner-btn { padding: 0 20px 20px !important; }"""
    label = (f'<a href="#" target="_blank" style="font-family:{SANS};font-size:10px;font-weight:600;line-height:14px;'
             f'letter-spacing:.22em;text-transform:uppercase;text-decoration:none;{tc(N300)}">Для вас</a>')
    return page('События, которые вам понравятся — Ticket to Show', label, body,
                footer(unsub='Отписаться от&nbsp;рекомендаций'), css)


# ════════════════════════════════════════════════════════════════════
# ТРАНЗАКЦИОННЫЕ ПИСЬМА — светлая тема (use_theme('light') перед сборкой)
# ════════════════════════════════════════════════════════════════════
TAGLINE = 'Билеты на&nbsp;лучшие шоу&nbsp;— без&nbsp;наценки'

TX_CSS = """
      .poster-cell { width: 96px !important; padding: 14px !important; }
      .poster { width: 96px !important; height: 96px !important; }
      .ev-disp { font-size: 22px !important; line-height: 26px !important; }
      .disp-sm { font-size: 22px !important; line-height: 26px !important; }
      .num-lg { font-size: 22px !important; line-height: 26px !important; }
      .num-xl { font-size: 28px !important; line-height: 32px !important; }
      .wallet { display: block !important; width: 100% !important; padding: 0 0 10px 0 !important; }
      .meta-cell { display: block !important; width: 100% !important; box-sizing: border-box !important;
                   padding: 16px 20px !important; border-left: 0 !important; border-top: 1px solid #E2E1DA !important; }
      .meta-first { border-top: 0 !important; }
      .venue-col { display: block !important; width: 100% !important; box-sizing: border-box !important;
                   padding: 18px 20px 0 !important; }
      .venue-last { padding: 16px 20px 20px !important; }
      .frame { width: 100% !important; }"""

TG_ITEMS = ['отобранные события без лишней афиши',
            'ранний доступ к лучшим местам',
            'приглашения и редкие форматы',
            'персональные условия на часть мероприятий в течение месяца']


def spacer(h):
    return f'<div style="height:{h}px;line-height:{h}px;font-size:0;">&nbsp;</div>'


def para(text, mb=0):
    return T(ty(text), 15, 26, N300, mb=mb, cls='lead')


def dashes(items):
    return tbl(''.join(
        f'<tr><td width="22" valign="top" style="width:22px;padding:5px 0;vertical-align:top;">'
        f'{T("—", 14, 22, N600)}</td>'
        f'<td valign="top" style="padding:5px 0;vertical-align:top;">{T(ty(t), 14, 22, N200)}</td></tr>'
        for t in items))


def event_poster(genre, venue, title, when, kind='cool'):
    """Карточка события с квадратной афишей; жанр — плашкой на афише."""
    chip = tbl(f'<tr><td style="padding:4px 9px;{card(N950, N800)}">'
               f'{T(genre, 10, 14, N300, 600, ls=".14em", upper=True, tag="span", extra="display:block;white-space:nowrap;")}'
               f'</td></tr>', width='auto')
    poster = tbl(f'<tr><td class="poster" width="144" height="144" valign="bottom" style="width:144px;height:144px;'
                 f'vertical-align:bottom;border-radius:2px;{blob(kind)}">'
                 + tbl(f'<tr><td style="padding:10px;">{chip}</td></tr>', width='auto') + '</td></tr>', width='144', cls='poster')
    return tbl(
        f'<tr><td class="poster-cell" width="144" valign="middle" style="width:144px;padding:16px;vertical-align:middle;">'
        f'<!-- афиша события: в проде <img> 144×144 -->{poster}</td>'
        f'<td valign="middle" style="vertical-align:middle;padding:16px 20px 16px 4px;">'
        f'{caption(venue, mb=8)}{T(title, 26, 30, N100, 500, font=DISP, cls="ev-disp", mb=10)}'
        f'{T(when, 13, 20, N300)}</td></tr>',
        style=card(N950, N800), bgc=N950)


def stat_card(cells, size=26, cls='num-lg'):
    """Цифры в ряд: подпись, число Oranienbaum, подпись под числом. На мобильном — столбиком."""
    w = 100 // len(cells)
    tds = ''
    for i, (label, value, sub) in enumerate(cells):
        border = '' if i == 0 else f'border-left:1px solid {N800};'
        c = 'meta-cell meta-first' if i == 0 else 'meta-cell'
        tds += (f'<td class="{c}" width="{w}%" valign="top" style="width:{w}%;padding:18px 16px 18px 20px;'
                f'vertical-align:top;{border}">{caption(label, mb=8)}'
                f'{T(value, size, size + 4, N100, font=NUM, cls=cls, mb=(6 if sub else 0), extra="white-space:nowrap;")}'
                f'{caption(sub, mb=0) if sub else ""}</td>')
    return tbl(f'<tr>{tds}</tr>', style=card(N950, N800), bgc=N950)


def price_card(promo, full, discount, total):
    def r(label, right):
        return (f'<tr><td valign="middle" style="padding:14px 0;vertical-align:middle;">{label}</td>'
                f'<td align="right" valign="middle" style="padding:14px 0;vertical-align:middle;text-align:right;">'
                f'{right}</td></tr>')
    sep = f'<tr><td colspan="2">{line(N800)}</td></tr>'
    rows = (r(T('Промокод', 13, 20, N300), T(promo, 12, 20, N100, 600, ls='.14em', align='right')) + sep
            # зачёркивание рисуется цветом текста — здесь цвет обычный, не градиентом
            + r(T('Стоимость', 13, 20, N300),
                f'<span style="font-family:{NUM};font-size:17px;line-height:20px;color:{N500};'
                f'text-decoration:line-through;">{full}</span>') + sep
            + r(T('Скидка по&nbsp;промокоду', 13, 20, N300), T(discount, 17, 20, N300, font=NUM, align='right'))
            + sep
            + r(caption('Итого к&nbsp;оплате', mb=0),
                T(total, 32, 36, N100, font=NUM, cls='num-xl', align='right')))
    return tbl(f'<tr><td style="padding:4px 20px;">{tbl(rows)}</td></tr>', style=card(N950, N800), bgc=N950)


def wallet(label):
    return caption(label) + tbl(
        f'<tr><td class="wallet" width="50%" valign="top" style="width:50%;padding-right:6px;vertical-align:top;">'
        f'<!-- билет в Apple Wallet -->{button("Apple Wallet", kind="invert")}</td>'
        f'<td class="wallet" width="50%" valign="top" style="width:50%;padding-left:6px;vertical-align:top;">'
        f'<!-- билет в Google Wallet -->{button("Google Wallet", kind="ghost")}</td></tr>') + (
        # тем же видом, что «Открыть на карте»: текст --n100, подчёркивание кобальтом
        f'{spacer(16)}<!-- ссылка на PDF с билетами -->'
        f'{T(link("Скачать билет/ы&nbsp;(PDF)&nbsp;↓"), 13, 20, N100, 500)}')


def refund_card():
    """Возврат: карточка как у Telegram, но тише — контурная кнопка с кобальтовой рамкой,
    чтобы не спорить с кнопками Wallet и заливной «Присоединиться»."""
    text = (T('Планы изменились?', 20, 26, N100, font=HEAD, mb=6)
            + T(ty('Билет можно вернуть в&nbsp;личном кабинете, в&nbsp;разделе «Мои возвраты».'), 13, 20, N400))
    btn = '<!-- ссылка на «Мои возвраты» в профиле -->' + button('Вернуть билет', kind='ghost-accent', size='md')
    return tbl(f'<tr><td class="card-pad" style="padding:24px 28px;">' + tbl(
        f'<tr><td class="wallet" valign="middle" style="vertical-align:middle;">{text}</td>'
        f'<td class="wallet" width="196" valign="middle" style="width:196px;vertical-align:middle;padding-left:20px;">'
        f'{btn}</td></tr>') + '</td></tr>', style=card(N950, N800), bgc=N950)


def tg_card():
    icon = tbl(f'<tr><td width="40" height="40" align="center" valign="middle" style="width:40px;height:40px;'
               f'text-align:center;vertical-align:middle;{card(N900, N800)}">'
               f'<img src="{IMG}/tg-post.png" alt="" width="18" height="13" style="display:inline-block;'
               f'vertical-align:middle;width:18px;height:13px;border:0;"></td></tr>', width='40')
    top = tbl(f'<tr><td width="40" valign="middle" style="width:40px;vertical-align:middle;">{icon}</td>'
              f'<td valign="middle" style="vertical-align:middle;padding-left:16px;">'
              f'{eyebrow("Закрытый канал", mb=6)}'
              f'{T("Telegram для гостей TTS", 26, 30, N100, 500, font=DISP, cls="disp-sm")}</td></tr>')
    return tbl(f'<tr><td class="card-pad" style="padding:28px;">{top}{spacer(16)}{dashes(TG_ITEMS)}{spacer(24)}'
               f'<!-- ссылка на Telegram-канал -->{button("Присоединиться")}</td></tr>',
               style=card(N950, N800), bgc=N950)


def footer_tx(reason=True):
    """Футер светлой темы: фон --n900, сверху разделитель «Рампа»; соцсети ссылками, дисклеймер Instagram."""
    logo = (f'<img src="{IMG}/logo-post.png" alt="Ticket to Show" width="96" height="24"'
            f' style="display:block;width:96px;height:24px;border:0;">')
    socials = '&nbsp;&nbsp;·&nbsp;&nbsp;'.join(link(n, color=N300, line=N700) for n in ('Telegram', 'Instagram', 'VK'))
    top = tbl(f'<tr><td valign="middle" style="vertical-align:middle;">{logo}</td>'
              f'<td align="right" valign="middle" style="vertical-align:middle;text-align:right;">'
              f'{T(socials, 12, 18, N300)}</td></tr>')
    about = 'Ticket to&nbsp;Show&nbsp;·&nbsp;билеты без&nbsp;наценки'
    if reason:
        about += '<br>Вы получили это письмо, потому что оформили заказ на&nbsp;tickettoshow.ru'
    legal = (link('Отписаться', color=N500, line=N700) + '&nbsp;&nbsp;·&nbsp;&nbsp;'
             + link('Условия', color=N500, line=N700))
    disclaimer = ('Instagram&nbsp;— продукт компании Meta, признанной экстремистской организацией '
                  'и&nbsp;запрещённой в&nbsp;России.')
    inner = (
        rampa()
        + '\n      ' + tbl(
            row(top, '32px 32px 0', 'pad foot')
            + row(T(about, 12, 18, N500), '16px 32px 0')
            + row(line(FOOT_LINE), '20px 32px 0')
            + row(T(legal, 11, 16, N500, mb=8) + T(disclaimer, 11, 16, N500), '18px 32px 32px'),
            style='width:100%;max-width:600px;', cls='ew', align='center'))
    return (comment('ФУТЕР (на всю ширину, фон --n900)')
            + f'\n<tr>\n  <td bgcolor="{FOOT}" style="{bg(FOOT)}">{inner}\n  </td>\n</tr>')


def payment():
    body = hero('Ваши билеты<br>и&nbsp;информация по&nbsp;мероприятию',
                ty('Билеты во вложении к письму, а также доступны в Apple и Google Wallet — ниже.'),
                pre=tag('Оплата прошла', 'green') + spacer(16))
    body += comment('СОБЫТИЕ') + row(event_poster(
        'Театр', 'Театр эстрады', 'Мастер и&nbsp;Маргарита',
        '14&nbsp;июня&nbsp;2026&nbsp;&nbsp;· 19:00&nbsp;&nbsp;· Суббота'), '32px 32px 0', 'pad sec')
    body += comment('МЕСТА') + row(stat_card([('Ряд / места', 'Ряд&nbsp;7&nbsp;·&nbsp;12,&nbsp;13', None),
                                              ('Билетов', '2&nbsp;шт.', None)]), '12px 32px 0')
    body += comment('ПРОМОКОД И ОПЛАТА') + row(
        price_card('TTS&nbsp;·&nbsp;FRIEND10', '7&nbsp;000&nbsp;₽', '&minus;700&nbsp;₽', '6&nbsp;300&nbsp;₽'),
        '12px 32px 0')
    body += comment('WALLET') + row(wallet('Добавить билет'), '32px 32px 0', 'pad sec')
    body += comment('ВОЗВРАТ') + row(refund_card(), '24px 32px 0', 'pad sec')
    body += comment('ПЕРЕД СПЕКТАКЛЕМ') + row(
        line(N800) + spacer(32) + T('Перед спектаклем', 20, 26, N100, font=HEAD, mb=12)
        + para('Рекомендуем прийти за 30–60 минут до начала — чтобы насладиться буфетом, спокойно пройти в зал и занять места.', mb=14)
        + para('Мы работаем напрямую с организаторами — поэтому билеты идут без наценок, а часть мероприятий появляется у нас раньше, чем на других площадках.'),
        '30px 32px 0', 'pad sec')
    body += comment('TELEGRAM') + row(tg_card(), '32px 32px 0', 'pad sec')
    body += comment('ПОМОЩЬ') + row(T(ty('Если понадобится помощь — просто ответьте на это письмо.'), 14, 22, N400),
                                    '28px 32px 48px', 'pad sec end')
    return dict(title='Ваши билеты — Ticket to Show', label=eyebrow('Заказ&nbsp;№&nbsp;248&nbsp;591', tag='span'),
                body=body, foot=footer_tx(),
                pre='Ваши билеты на мероприятие — добавьте в Wallet и приходите за 30–60 минут до начала.')


def reminder_tx():
    body = hero('Мастер<br>и&nbsp;Маргарита', 'Театр эстрады&nbsp;&nbsp;·&nbsp;&nbsp;Большой зал', over='Уже завтра')
    body += comment('ДАТА, НАЧАЛО, МЕСТА') + row(stat_card([
        ('Дата', '14', 'Июня&nbsp;·&nbsp;Сб'),
        ('Начало', '19:00', 'Двери&nbsp;·&nbsp;18:00'),
        ('Места', '7&nbsp;·&nbsp;12,&nbsp;13', 'Ряд&nbsp;·&nbsp;2&nbsp;билета')], size=30, cls='num-xl'),
        '32px 32px 0', 'pad sec')
    body += comment('WALLET') + row(wallet('Билет под рукой'), '32px 32px 0', 'pad sec')
    body += comment('ПЕРЕД СПЕКТАКЛЕМ') + row(
        T('Перед спектаклем', 20, 26, N100, font=HEAD, mb=12)
        + para('Рекомендуем прийти за 30–60 минут до начала — чтобы насладиться буфетом, спокойно пройти в зал и занять места.'),
        '40px 32px 0', 'pad sec')
    venue = tbl(
        f'<tr><td class="venue-col" width="40%" valign="top" style="width:40%;padding:20px 12px 20px 20px;vertical-align:top;">'
        f'{caption("Площадка", mb=8)}{T("Театр эстрады", 20, 26, N100, font=HEAD, mb=6)}'
        f'{T("Берсеневская наб.,&nbsp;20/9", 13, 20, N300)}</td>'
        f'<td class="venue-col venue-last" valign="top" style="padding:20px 20px 20px 12px;vertical-align:top;">'
        f'{caption("Как добраться", mb=8)}'
        f'{T("м.&nbsp;Кропоткинская&nbsp;— 7&nbsp;мин пешком<br>м.&nbsp;Полянка&nbsp;— 10&nbsp;мин пешком", 13, 21, N200, mb=14)}'
        f'<!-- ссылка на карту -->{T(link("Открыть на&nbsp;карте&nbsp;›"), 13, 20, N100, 500)}</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('ПЛОЩАДКА') + row(venue, '20px 32px 0')
    body += comment('ПОЧЕМУ TTS') + row(
        para('Мы работаем напрямую с организаторами — поэтому билеты идут без наценок, а часть мероприятий появляется у нас раньше, чем на других площадках.'),
        '32px 32px 0', 'pad sec')
    body += comment('TELEGRAM') + row(tg_card(), '32px 32px 0', 'pad sec')
    body += comment('ПОМОЩЬ') + row(T(ty('Если понадобится помощь — просто ответьте на это письмо.'), 14, 22, N400),
                                    '28px 32px 48px', 'pad sec end')
    return dict(title='Завтра спектакль — Ticket to Show', label=eyebrow('Напоминание', tag='span'),
                body=body, foot=footer_tx(),
                pre='Напоминание: завтра ваш спектакль. Билет в Wallet и пара слов о площадке.')


def after_event():
    body = hero('Как прошёл вечер?',
                ty('Надеемся, постановка всё ещё не отпускает. Спасибо, что были с нами — и выбрали TTS, '
                   'чтобы попасть на «Мастера и Маргариту» в Театре эстрады.'),
                over='После спектакля')
    handles = [('Instagram', '@tickettoshow'), ('Telegram', '@tickettoshow'), ('VK', 'vk.com/tickettoshow')]
    rows = line(N800) + ''.join(
        tbl(f'<tr><td valign="middle" style="padding:14px 0;vertical-align:middle;">{caption(n, mb=0)}</td>'
            f'<td align="right" valign="middle" style="padding:14px 0;vertical-align:middle;text-align:right;">'
            f'<a href="#" target="_blank" style="font-family:{SANS};font-size:14px;font-weight:600;line-height:20px;'
            f'text-decoration:none;{tc(N100)}">{h}</a></td></tr>') + line(N800)
        for n, h in handles)
    story = tbl(
        f'<tr><td class="card-pad" style="padding:28px;">'
        f'{eyebrow("Если снимали&nbsp;— отметьте нас", mb=12)}'
        f'{T("Покажите ваш вечер<br>в&nbsp;сториз", 26, 30, N100, 500, font=DISP, cls="disp-sm", mb=12)}'
        f'{T(ty("Поставьте отметку — репостнем лучшие моменты у себя и поделимся подборкой постановки в канале."), 14, 22, N300, mb=22)}'
        f'{rows}{spacer(24)}<!-- ссылка на Instagram -->{button("Открыть Instagram")}</td></tr>',
        style=card(N950, N800), bgc=N950)
    body += comment('СТОРИЗ') + row(story, '32px 32px 0', 'pad sec')
    body += comment('ОБРАТНАЯ СВЯЗЬ') + row(
        para('Если что-то понравилось особенно — или, наоборот, не понравилось, ответьте на это письмо. '
             'Мы читаем сами и передаём организаторам.'), '36px 32px 0', 'pad sec')
    body += comment('TELEGRAM') + row(tg_card(), '32px 32px 48px', 'pad sec end')
    return dict(title='Как прошёл вечер? — Ticket to Show', label='', body=body, foot=footer_tx(reason=False),
                pre=None)


def tx_page(e):
    return page(e['title'], e['label'], e['body'], e['foot'], TX_CSS, e['pre'], TAGLINE)


def showcase(items, tagline=TAGLINE, title='TTS — Email templates'):
    """Витрина: все транзакционные письма на одной странице, каждое в рамке 600px."""
    parts = ''
    for num, label, e in items:
        parts += f"""

<!-- ═══════════════ {num} · {label} ═══════════════ -->
<tr>
  <td align="center" style="padding:56px 12px 20px;">
    {T(num, 28, 32, N100, font=NUM, align='center', mb=6)}
    {caption(label, mb=0, align='center')}
  </td>
</tr>
<tr>
  <td align="center" style="padding:0 12px;">
<table class="frame" role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"
       style="width:600px;max-width:600px;border:1px solid {N800};">
<tr><td>
{email(e['label'], e['body'], e['foot'], tagline)}
</td></tr>
</table>
  </td>
</tr>"""
    return f"""{head(title, TX_CSS)}
<body bgcolor="{N900}" style="margin:0;padding:0;{bg(N900)}">

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{N900}" style="{bg(N900)}">{parts}
<tr><td style="height:80px;line-height:80px;font-size:0;">&nbsp;</td></tr>
</table>

</body>
</html>
"""


# ════════════════════════════════════════════════════════════════════
# ЗАЯВКА ПЕРСОНАЛЬНОМУ АССИСТЕНТУ — письмо Валерии, светлая тема
# Приходит из виджета «Персональный ассистент». Внутреннее письмо: без отписки и соцсетей.
# ════════════════════════════════════════════════════════════════════
# Иконки и аватар лежат в репозитории (GitHub Pages); в проде — на tickettoshow.ru/assets
ASSETS = 'https://hitch-npc.github.io/tts-design-system/emails/img/assistant'
# Плашка «От кого»: --accent-ghost со свечением в цветах блоба (--blob-core справа сверху, --blob-mid слева снизу),
# рамка серая --n800. Рамка, как в card(), нарисована фоном: последний слой — цвет рамки на border-box.
PANEL = ('border:1px solid transparent;border-radius:2px;background-color:#EAF0FF;'
         'background-image:radial-gradient(120% 160% at 100% 0%,rgba(191,208,238,.8) 0%,rgba(234,240,255,0) 55%),'
         'radial-gradient(90% 130% at 0% 100%,rgba(229,218,239,.85) 0%,rgba(234,240,255,0) 60%),'
         'linear-gradient(#EAF0FF,#EAF0FF),linear-gradient(#E2E1DA,#E2E1DA);'
         'background-origin:border-box;background-clip:padding-box,padding-box,padding-box,border-box;')


def sales_header():
    """Логотип приглушён (--n300, отрисован из tts-logo.svg) и бейдж отдела SALES: заливка --n100,
    текст цветом фона письма — буквы как вырез. Та же форма, что у чипа «От кого»."""
    logo = (f'<img class="logo" src="{ASSETS}/logo-ink.png" alt="Ticket to Show" width="128" height="37"'
            f' style="display:block;width:128px;height:37px;border:0;">')
    inner = T('Sales', 11, 14, INK, 800, ls='.32em', upper=True, tag='span', extra='display:block;white-space:nowrap;')
    badge = tbl(f'<tr><td bgcolor="{N100}" style="padding:6px 8px 6px 12px;border-radius:2px;{bg(N100)}">{inner}</td></tr>',
                width='auto')
    return (tbl(f'<tr><td valign="middle" style="vertical-align:middle;">{logo}</td>'
                f'<td valign="middle" style="padding-left:20px;vertical-align:middle;">{badge}</td></tr>', width='auto'), '')

VIA_MAIL = {   # способ связи: иконка, подпись, кнопка, ссылка
    'phone': ('phone', 'Звонок', 'Позвонить', lambda c: 'tel:+' + re.sub(r'\D', '', c)),
    'tg': ('telegram', 'Telegram', 'Написать в&nbsp;Telegram', lambda c: 'https://t.me/' + c.lstrip('@')),
    'mail': ('mail', 'Почта', 'Ответить на&nbsp;почту', lambda c: 'mailto:' + c),
    'other': ('chat', 'Другой способ', None, None),
}


def icon(name, size=20):
    return (f'<img src="{ASSETS}/{name}.png" alt="" width="{size}" height="{size}"'
            f' style="display:block;width:{size}px;height:{size}px;border:0;">')


def icon_tile(name):
    """Иконка на белой плашке 44×44 с рамкой --accent-border."""
    return tbl(f'<tr><td width="44" height="44" align="center" valign="middle" style="width:44px;height:44px;'
               f'vertical-align:middle;{card(WHITE, N800)}">{icon(name)}</td></tr>', width='44')


def chip_from(text):
    """Чип «От кого»: заливка кобальтом, белый текст капсом."""
    inner = T(text, 10, 14, WHITE, 700, ls='.16em', upper=True, tag='span', extra='display:block;white-space:nowrap;')
    return tbl(f'<tr><td bgcolor="{ACC}" style="padding:5px 10px;border-radius:2px;{bg(ACC)}">{inner}</td></tr>', width='auto')


def contact_line(ic, label, value, big=False):
    val = (T(value, 26, 30, N100, font=NUM, cls='num-lg') if big
           else T(value, 18, 24, N100, 600, extra='word-break:break-word;'))
    return tbl(f'<tr><td width="44" valign="middle" style="width:44px;vertical-align:middle;">{icon_tile(ic)}</td>'
               f'<td valign="middle" style="padding-left:16px;vertical-align:middle;">{caption(label, mb=4)}{val}</td></tr>')


def from_panel(v):
    ic, label, btn, href = VIA_MAIL[v['via']]
    parts = [chip_from('От кого'), spacer(20),
             contact_line(ic, label, v['contact'], big=v['via'] == 'phone')]
    if v.get('when'):
        parts += [spacer(14), contact_line('clock', 'Когда удобно', v['when'])]
    if btn:
        parts += [spacer(24), f'<!-- ссылка: {href(v["contact"])} -->', button(btn, href(v['contact']))]
    return tbl(f'<tr><td class="card-pad" style="padding:24px;">{"".join(parts)}</td></tr>',
               style=PANEL, bgc=ACC_GHOST)


def event_mini(e):
    """Мини-карточка мероприятия: аватар события, жанр, название, дата и площадка, места, кнопка на страницу."""
    avatar = (f'<!-- аватар события: обложка из афиши, 72×72 -->'
              f'<img src="{ASSETS}/{e["poster"]}" alt="" width="72" height="72"'
              f' style="display:block;width:72px;height:72px;border:0;border-radius:2px;">')
    seats = T(ty(e['seats']), 13, 20, N300, extra='margin-top:6px;') if e.get('seats') else ''
    top = tbl(f'<tr><td width="72" valign="top" style="width:72px;vertical-align:top;">{avatar}</td>'
              f'<td valign="top" style="padding-left:16px;vertical-align:top;">'
              f'{caption(e["genre"], mb=6)}{T(ty(e["title"]), 19, 24, N100, font=HEAD, mb=4, cls="ev-title")}'
              f'{T(e["when"], 13, 20, N400)}{seats}</td></tr>')
    return tbl(f'<tr><td class="card-pad" style="padding:20px;">{top}{spacer(20)}'
               f'<!-- ссылка на страницу события -->{button("Перейти на&nbsp;страницу события", e["url"], "ghost", "md")}</td></tr>',
               style=card(N950, N800), bgc=N950)


def assistant_request(v):
    ic, label, btn, href = VIA_MAIL[v['via']]
    over = (f'<span style="color:{TAGS["green"][1]};">Новая заявка</span>'   # зелёным текстом, без плашки
            f'<span style="color:{N500};">&nbsp;&nbsp;·&nbsp;&nbsp;{v["sent"]}</span>')
    pre = tag('Вне рабочих часов', 'orange') + spacer(16) if v.get('off') else ''
    body = hero(v['action'], None, over=over, pre=pre)
    body += comment('ОТ КОГО') + row(from_panel(v), '32px 32px 0', 'pad sec')
    body += comment('ВОПРОС') + row(caption('Вопрос', mb=8) + T(ty(v['topic']), 20, 26, N100, font=HEAD),
                                    '32px 32px 0', 'pad sec')
    if v.get('event'):
        body += comment('МЕРОПРИЯТИЕ') + row(caption('Откуда пришла заявка', mb=12) + event_mini(v['event']),
                                             '32px 32px 0', 'pad sec')
    else:
        body += comment('СТРАНИЦА') + row(caption('Откуда пришла заявка', mb=8)
                                          + T(link(v['page'], v.get('url', '#')), 15, 22, N100),
                                          '32px 32px 0', 'pad sec')
    body += comment('ПОДСКАЗКА') + row(
        line(N800) + spacer(24)
        + T(ty('Отвечать на это письмо не нужно — свяжитесь с гостем выбранным способом.'), 14, 22, N400),
        '32px 32px 48px', 'pad sec end')
    foot = (comment('ФУТЕР (внутреннее письмо)')
            + f'\n<tr>\n  <td bgcolor="{FOOT}" style="{bg(FOOT)}">'
            + tbl(row(T(ty('Заявка из виджета «Персональный ассистент» на tickettoshow.ru. '
                           'Письмо отправлено автоматически.'), 12, 18, N500), '24px 32px'),
                  style='width:100%;max-width:600px;', cls='ew', align='center')
            + '\n  </td>\n</tr>')
    return dict(title=f'{v["action"]} · {v["topic"]} — заявка ассистенту', label=T(f'Заявка&nbsp;№&nbsp;{v["num"]}', 10, 14, N500, 600, ls='.22em', upper=True, tag='span'),
                body=body, foot=foot, pre=f'{v["topic"]}: {label.lower()}, {v["contact"]}' + (f', {v["when"].lower()}' if v.get('when') else ''))


CHERRY = dict(poster='poster-cherry-orchard.png', genre='Театр&nbsp;·&nbsp;12+', title='Вишнёвый сад',
              when='14&nbsp;мая, 19:00&nbsp;&nbsp;·&nbsp;&nbsp;Театр эстрады',
              url='https://tickettoshow.ru/', seats='Выбрано на&nbsp;схеме: партер, ряд&nbsp;3, место&nbsp;10')
ASSISTANT_REQUESTS = [
    ('01', 'Звонок со&nbsp;схемы зала', dict(num='1042', via='phone', contact='+7 (999) 000-00-00', when='Сегодня после полудня',
                                             topic='Места для компании', action='Позвонить сегодня после полудня',
                                             sent='2&nbsp;декабря, 14:08', event=CHERRY)),
    ('02', 'Telegram с&nbsp;афиши', dict(num='1043', via='tg', contact='@ivan_ivanov', topic='Подобрать спектакль',
                                         action='Написать в&nbsp;Telegram', sent='2&nbsp;декабря, 16:31',
                                         page='Афиша', url='https://tickettoshow.ru/')),
    ('03', 'Почта в&nbsp;антракте', dict(num='1044', via='mail', contact='ivan@example.com', topic='Возврат или обмен',
                                         action='Ответить на&nbsp;почту утром', sent='2&nbsp;декабря, 23:47', off=True,
                                         event=dict(CHERRY, seats=None))),
]


if __name__ == '__main__':
    def save(path, html):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f'{os.path.relpath(path, os.path.join(EMAILS, ".."))}  {os.path.getsize(path)} B')

    use_theme(MAILINGS_THEME)
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [('after-show', after_show), ('reschedule', reschedule), ('reminder', reminder),
                     ('promo', promo), ('personal', personal)]:
        save(os.path.join(OUT, f'{name}.html'), fn())

    use_theme('light')
    save(os.path.join(EMAILS, 'email-1-payment-confirmation.html'), tx_page(payment()))
    save(os.path.join(EMAILS, 'email-2-reminder.html'), tx_page(reminder_tx()))
    save(os.path.join(EMAILS, 'emails-all.html'), showcase([
        ('01', 'Сразу после оплаты', payment()),
        ('02', 'За&nbsp;день до&nbsp;события', reminder_tx()),
        ('03', 'На&nbsp;следующее утро после события', after_event()),
    ]))
    save(os.path.join(EMAILS, 'email-assistant-request.html'),
         page(*(lambda e: (e['title'], e['label'], e['body'], e['foot'], TX_CSS, e['pre'], sales_header()))(
             assistant_request(ASSISTANT_REQUESTS[0][2]))))
    save(os.path.join(EMAILS, 'assistant-requests.html'), showcase(
        [(n, l, assistant_request(v)) for n, l, v in ASSISTANT_REQUESTS],
        tagline=sales_header(), title='TTS — заявки персональному ассистенту'))
