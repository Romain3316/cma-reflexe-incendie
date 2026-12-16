import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
import core
APP=Path(__file__).resolve().parents[1]/'app.py'

def test_siret_ui_and_stale_result_clear(monkeypatch):
    def fake(url,params=None):
        if url==core.SEARCH:
            data={'results':[{'nom_complet':'Entreprise de test','siege':{'siret':'13002526500013','adresse':'Adresse de test','activite_principale':'10.71C'},'matching_etablissements':[]}]}
        else:
            data={'siret':'13002526500013','regles_version':'TEST','activites':[{'code_aprm':'1071CA','libelle_aprm':'Boulangerie','nafa2025':'1071HA','libelle_nafa2025':'Vente en magasin','origine_regle':'DEFAUT','candidats':[{'code':'1071HA','libelle':'Magasin'},{'code':'1071HB','libelle':'Marchés'}]}]}
        return {'status':'ok','data':data,'message':''}
    monkeypatch.setattr(core,'get_json',fake)
    at=AppTest.from_file(str(APP)).run()
    at.text_input[0].set_value('13002526500013')
    next(b for b in at.button if b.label=='Rechercher mon établissement').click().run(timeout=20)
    assert not at.exception
    assert any('par défaut' in w.value for w in at.warning)
    assert len(at.get('download_button'))==1
    at.selectbox[0].select_index(1).run(timeout=20)
    first = next(r for r in at.radio if r.label.startswith('Avant 2027'))
    assert first.value is None
    first.set_value('Oui').run(timeout=20)
    next(r for r in at.radio if r.label.startswith('Pour 2027')).set_value('Non').run(timeout=20)
    assert any('Faire vérifier le code NAFA' in m.value for m in at.markdown)
    at.text_input[0].set_value('123')
    next(b for b in at.button if b.label=='Rechercher mon établissement').click().run()
    assert len(at.error)==1
    assert len(at.get('download_button'))==0


def test_comparison_outcomes():
    from comparison import compare
    assert compare('Oui','Oui',True) == 'ok'
    assert compare('Oui','Non',True) == '4.1'
    assert compare('Oui','Non',False) == 'mismatch'
    assert compare('Non','Oui',False) == '3.1'
    assert compare('Je ne sais pas','Oui',True) == 'review'
    assert compare('Oui',None,False) == 'review'
