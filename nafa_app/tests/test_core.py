import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pytest
import requests
import core
from pdf_export import make_pdf


def test_siret():
    assert core.clean_siret('130 025 265 00013') == '13002526500013'
    for value in ['13002526500014','00000000000000','abc13002526500013','130025265']:
        with pytest.raises(ValueError): core.clean_siret(value)


def test_exact_branch_never_head_office():
    company={'nom_complet':'Test','siege':{'siret':'111','adresse':'Siège'},'matching_etablissements':[{'siret':'222','adresse':'Agence'}]}
    assert core.exact_establishment({'results':[company]},'222')['adresse']=='Agence'
    assert core.exact_establishment({'results':[company]},'333') is None


def test_manual_offline_preserves_ambiguity():
    j=core.manual_lookup('8121ZZ',False)
    assert len(j['candidats']) == 3
    assert j['defaut'] is None
    assert j['local'] is True


def test_timeout_is_not_absence(monkeypatch):
    def fail(*a,**kw): raise requests.Timeout()
    monkeypatch.setattr(core.requests,'get',fail)
    assert core.get_json(core.SEARCH)['status']=='error'


def test_no_content(monkeypatch):
    class Response: status_code=204
    monkeypatch.setattr(core.requests,'get',lambda *a,**kw: Response())
    assert core.get_json(core.CMA)['status']=='empty'


def test_rate_limit(monkeypatch):
    class Response: status_code=429
    monkeypatch.setattr(core.requests,'get',lambda *a,**kw: Response())
    assert 'sollicité' in core.get_json(core.CMA)['message']


def test_wrong_siret_cma_rejected(monkeypatch):
    def fake(url,params=None):
        data={'results':[]} if url==core.SEARCH else {'siret':'99999999999999','activites':[]}
        return {'status':'ok','data':data,'message':''}
    monkeypatch.setattr(core,'get_json',fake)
    result=core.lookup('13002526500013')
    assert result['artisan']['status']=='error'


def test_pdf_untrusted_text_and_long_notes():
    b=make_pdf('Vérification', [('Notes','<script>test & café</script>\n'+'Établissement '*1200)])
    assert b.startswith(b'%PDF') and len(b)>1000


def test_all_codes_have_offline_candidates():
    for row in core.local_codes()['codes']:
        assert core.manual_lookup(row['code_aprm'],False)['candidats']
