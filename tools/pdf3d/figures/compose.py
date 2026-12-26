"""Remplace dans le poly les figures scannées par les figures vectorielles (avant l'ajout des annotations 3D)."""
import sys, pymupdf as fitz
from scene import figure_page
from liste import dessins
H = 540
src = sys.argv[1]; dst = sys.argv[2]
doc = fitz.open(src)
images = sorted({rep[1] for *_, rep in dessins() if rep[0] == 'image'})
images += [69, 71, 158, 186]
images += [30, 59, 61, 63, 131, 133, 26]   # 59, 61, 63 : morceaux d'image sous la figure des couches de la page 2 (la figure elle-même est déjà vectorielle)
#   # 26 : symboles 3D de la page 4, reposés hors des cadres 3D par build_all.py   # flèche de la page 1, morceaux de la figure des couches (page 2), ombres des étiquettes de la page 4   # anciens scans cachés sous les figures 3D des pages 5 et 7, qui réapparaîtraient sous l'apparence transparente
for xref in images:                        # l'image scannée disparaît de toutes les pages où elle était posée
    for pg in doc:
        if any(i[0] == xref for i in pg.get_images()): pg.delete_image(xref); break
# page 4 : le cadre noir des anciens symboles 3D (tracé vectoriel) est masqué ; les symboles sont reposés hors des cadres 3D
for r in [(194, 490, 220, 517), (599, 496, 625, 523)]:
    doc[3].draw_rect(fitz.Rect(*r), color=(1, 1, 1), fill=(1, 1, 1), width=0)
# page 3 : les flèches vers « 1ère couche A » et « 2ème couche B » sont masquées par la figure 3D une fois activée ;
# on les enlève et on précise le trait de chaque couche (demande d'Olivier)
p3 = doc[2]
for r in [(419, 47, 451, 74), (389, 108, 458, 119)]:
    p3.add_redact_annot(fitz.Rect(*r))
p3.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_NONE)
p3.insert_text((520.0, 46.8), '(trait fin)', fontname='helv', fontsize=10)
p3.insert_text((529.0, 115.44), '(trait gras)', fontname='helv', fontsize=10)
for nom, pg, b, f, rep in dessins():
    fichier = f'vec/{nom}.pdf'; figure_page(b, f, fichier)
    fig = fitz.open(fichier)
    doc[pg - 1].show_pdf_page(fitz.Rect(b[0], H - b[3], b[2], H - b[1]), fig, 0, keep_proportion=False)
    print('figure', pg, nom)
doc.save(dst, garbage=3, deflate=True)
