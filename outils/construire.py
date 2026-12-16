"""Transforme les textes Markdown en pages HTML (sous-ensemble simple : titres, listes, tableaux, gras, italique, liens)."""
import html, os, re, sys

SOURCE, SORTIE = sys.argv[1], sys.argv[2]
PAGES = [('mentions-legales', 'Mentions légales'), ('conditions', "Conditions d'utilisation"), ('confidentialite', 'Politique de confidentialité'), ('supprimer-compte', 'Supprimer ton compte')]

def en_ligne(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    t = re.sub(r'\[À COMPLÉTER\]', '<mark>[À COMPLÉTER]</mark>', t)
    return t

def convertir(md):
    sortie, para, liste, tableau, numeros = [], [], [], [], []
    def vider_numeros():
        if numeros: sortie.append('<ol>' + ''.join(f'<li>{en_ligne(l)}</li>' for l in numeros) + '</ol>'); numeros.clear()
    def vider():
        if para: sortie.append('<p>' + ' '.join(en_ligne(l) for l in para) + '</p>'); para.clear()
        if liste: sortie.append('<ul>' + ''.join(f'<li>{en_ligne(l)}</li>' for l in liste) + '</ul>'); liste.clear()
        if tableau:
            cel = lambda l: [c.strip() for c in l.strip().strip('|').split('|')]
            tete, corps = cel(tableau[0]), [cel(l) for l in tableau[2:]]
            sortie.append('<div class="tableau"><table><thead><tr>' + ''.join(f'<th>{en_ligne(c)}</th>' for c in tete) + '</tr></thead><tbody>'
                          + ''.join('<tr>' + ''.join(f'<td>{en_ligne(c)}</td>' for c in r) + '</tr>' for r in corps) + '</tbody></table></div>')
            tableau.clear()
    for ligne in md.splitlines():
        if not ligne.strip(): vider(); vider_numeros(); continue
        m = re.match(r'^(#{1,3}) (.*)', ligne)
        if m: vider(); n = len(m.group(1)); sortie.append(f'<h{n}>{en_ligne(m.group(2))}</h{n}>'); continue
        if ligne.startswith('|'):
            if para or liste: vider()
            tableau.append(ligne); continue
        m = re.match(r'^\d+\. (.*)', ligne)
        if m:
            if para or liste or tableau: vider()
            numeros.append(m.group(1)); continue
        if numeros: vider_numeros()
        if ligne.startswith('- '):
            if para or tableau: vider()
            liste.append(ligne[2:]); continue
        if liste: vider()
        para.append(ligne.strip())
    vider(); vider_numeros()
    return '\n'.join(sortie)

MODELE = open(os.path.join(os.path.dirname(__file__), 'modele.html'), encoding='utf-8').read()
for nom, titre in PAGES:
    corps = convertir(open(os.path.join(SOURCE, nom + '.md'), encoding='utf-8').read())
    os.makedirs(os.path.join(SORTIE, nom), exist_ok=True)
    page = MODELE.replace('{{TITRE}}', titre).replace('{{CORPS}}', corps)
    open(os.path.join(SORTIE, nom, 'index.html'), 'w', encoding='utf-8').write(page)
print('ok')
