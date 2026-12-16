import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
import core
APP=Path(__file__).resolve().parents[1]/'app.py'

def test_offline_ui_and_exports():
    at=AppTest.from_file(str(APP)).run(timeout=20)
    assert not at.exception
    at.sidebar.radio[1].set_value('Rechercher un métier / code').run()
    at.text_input[0].set_value('boulangerie').run()
    at.checkbox[0].set_value(False).run()
    next(b for b in at.button if b.label=='Voir la correspondance').click().run(timeout=20)
    assert not at.exception
    assert len(at.get('download_button'))==1
    at.sidebar.radio[0].set_value('Collaborateur CMA').run()
    assert len(at.get('download_button'))==2
    next(r for r in at.radio if r.label=="Parcours").set_value("Orientation rapide").run()
    next(s for s in at.selectbox if s.label.startswith('Quelle situation')).set_value('Le RNE ne reprend pas correctement ce qui a déjà été déclaré').run()
    assert not at.exception
    assert any('gratuite' in m.value for m in at.markdown)
    for page in ['Comprendre les démarches','Sources et méthode']:
        at.sidebar.radio[1].set_value(page).run()
        assert not at.exception


def test_siret_ui_and_stale_result_clear(monkeypatch):
    def fake(url,params=None):
        if url==core.SEARCH:
            data={'results':[{'nom_complet':'Entreprise de test','siege':{'siret':'13002526500013','adresse':'Adresse de test','activite_principale':'10.71C'},'matching_etablissements':[]}]}
        else:
            data={'siret':'13002526500013','regles_version':'TEST','activites':[{'code_aprm':'1071CA','nafa2025':'1071HA','origine_regle':'DEFAUT','candidats':[{'code':'1071HA','libelle':'Magasin'},{'code':'1071HB','libelle':'Marchés'}]}]}
        return {'status':'ok','data':data,'message':''}
    monkeypatch.setattr(core,'get_json',fake)
    at=AppTest.from_file(str(APP)).run()
    at.text_input[0].set_value('13002526500013')
    next(b for b in at.button if b.label=='Rechercher mon établissement').click().run(timeout=20)
    assert not at.exception
    assert any('par défaut' in w.value for w in at.warning)
    assert len(at.get('download_button'))==1
    at.text_input[0].set_value('123')
    next(b for b in at.button if b.label=='Rechercher mon établissement').click().run()
    assert len(at.error)==1
    assert len(at.get('download_button'))==0


def test_empty_siret_response(monkeypatch):
    monkeypatch.setattr(core,'get_json',lambda *a,**kw: {'status':'empty','data':None,'message':''})
    at=AppTest.from_file(str(APP)).run()
    at.text_input[0].set_value('13002526500013')
    next(b for b in at.button if b.label=='Rechercher mon établissement').click().run(timeout=20)
    assert not at.exception
    assert any('Aucun NAFA' in w.value for w in at.warning)


def test_private_guide_and_changeover():
    import json
    from datetime import date
    from diagnostic import CASES
    rows = {k: [k+' Exemple', 'Contrôle interne', 'Avant ou\nAprès', 'A', 'B', 'C', 'D'] for k in CASES}
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.sidebar.radio[0].set_value('Collaborateur CMA').run()
    at.get('file_uploader')[0].upload('test.json', json.dumps(rows).encode(), 'application/json').run()
    at.checkbox[0].check().run()
    at.selectbox[0].select_index(1).run()
    at.selectbox[1].select_index(4).run()
    at.selectbox[2].select_index(1).run()
    at.date_input[0].set_value(date(2026,12,31)).run()
    assert any('Avant' in i.value for i in at.info)
    at.date_input[0].set_value(date(2027,1,1)).run()
    assert any('Après' in i.value for i in at.info)
    at.sidebar.radio[0].set_value('Artisan').run()
    assert not at.exception and not at.get('file_uploader')
    assert not any('Contrôle interne' in i.value for i in at.text)
