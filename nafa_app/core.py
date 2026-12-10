"""Services and decision rules. No persistent storage of business searches."""
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import json
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor
import requests

DATA = Path(__file__).parent / 'data'
CMA = 'https://apiopendata.artisanat.fr'
SEARCH = 'https://recherche-entreprises.api.gouv.fr/search'
DGE = 'https://www.entreprises.gouv.fr/secteurs-dactivite/les-secteurs-du-commerce-de-lartisanat-et-de-la-restauration-en-france/activites'
INSEE = 'https://www.insee.fr/fr/information/6790269?question=comment-modifier-le-code-ape-d-une-entreprise'
INPI = 'https://www.inpi.fr/realiser-demarches/formalites-dentreprises/mettre-jour-registre-national-entreprises-rne'
SIMULATOR = 'https://data.artisanat.fr/simulateur/'


def now():
    return datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y à %H:%M')


def clean_siret(value):
    value = re.sub(r'[\s.\-]', '', value)
    if not re.fullmatch(r'[0-9]{14}', value):
        raise ValueError('Saisissez un SIRET de 14 chiffres (les espaces sont acceptés).')
    digits = [int(c) for c in value]
    total = sum((d * 2 // 10 + d * 2 % 10) if i % 2 == 0 else d for i, d in enumerate(digits))
    # La Poste uses an exception to the standard SIRET check.
    valid = total % 10 == 0 or (value.startswith('356000000') and sum(digits) % 5 == 0)
    if not valid or value == '0' * 14:
        raise ValueError('La clé de contrôle de ce SIRET est incorrecte. Vérifiez les chiffres.')
    return value


def norm(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value.lower()) if not unicodedata.combining(c))


def fmt(value):
    value = re.sub(r'[.\-\s]', '', str(value or ''))
    if len(value) == 6:
        return value[:4] + value[4] + '-' + value[5]
    return value or 'Non disponible'


def get_json(url, params=None):
    try:
        r = requests.get(url, params=params, timeout=(5, 15), headers={'User-Agent': 'NAFA-Repere-Prototype/0.1'})
        if r.status_code == 204:
            return {'status': 'empty', 'data': None, 'message': 'Aucune donnée renvoyée par ce service.'}
        if r.status_code == 429:
            return {'status': 'error', 'data': None, 'message': 'Service très sollicité. Réessayez dans quelques instants.'}
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, dict):
            raise ValueError('Unexpected schema')
        return {'status': 'ok', 'data': data, 'message': ''}
    except (requests.RequestException, ValueError):
        return {'status': 'error', 'data': None, 'message': 'Service indisponible ou réponse inexploitable. La recherche manuelle reste disponible.'}


def exact_establishment(data, siret):
    """Never substitute the head office for a requested branch."""
    for company in data.get('results', []):
        for est in company.get('matching_etablissements') or []:
            if est.get('siret') == siret:
                return {'nom': company.get('nom_complet') or company.get('nom_raison_sociale') or 'Établissement', **est}
        est = company.get('siege') or {}
        if est.get('siret') == siret:
            return {'nom': company.get('nom_complet') or 'Établissement', **est}
    return None


def lookup(value):
    siret = clean_siret(value)
    with ThreadPoolExecutor(max_workers=2) as pool:
        e = pool.submit(get_json, SEARCH, {'q': siret, 'per_page': 5})
        c = pool.submit(get_json, f'{CMA}/nafa/bascule/etablissement/{siret}')
        enterprise, artisan = e.result(), c.result()
    est = exact_establishment(enterprise['data'], siret) if enterprise['status'] == 'ok' else None
    if artisan['status'] == 'ok':
        if artisan['data'].get('siret') != siret or not isinstance(artisan['data'].get('activites'), list):
            artisan = {'status': 'error', 'data': None, 'message': 'La réponse CMA ne correspond pas au SIRET ou au format attendu.'}
    return {'siret': siret, 'date': now(), 'enterprise': enterprise, 'artisan': artisan, 'est': est}


def local_codes():
    return json.loads((DATA / 'codes.json').read_text())


def manual_lookup(code, online=True):
    if not re.fullmatch(r'[0-9]{4}[A-Z]{2}', code):
        raise ValueError('Code NAFA invalide.')
    response = get_json(f'{CMA}/nafa/bascule/code/{code}') if online else {'status': 'offline'}
    if response['status'] == 'ok' and response['data'].get('code_aprm') == code:
        response['data']['local'] = False
        return response['data']
    result = json.loads((DATA / 'correspondances.json').read_text()).get(code)
    if not result:
        raise ValueError('Ce code n’existe pas dans le référentiel embarqué.')
    item = next((x for x in local_codes()['codes'] if x['code_aprm'] == code), {})
    return {**result, 'type': item.get('type', 'INCONNU'), 'defaut': None, 'local': True,
            'regles_version': 'Table DGE — novembre 2026 corrigé (copie du 10/12/2026)'}


ROUTES = {
    'Je ne sais pas encore': ('Diagnostic à compléter', 'Comparez les libellés, vos activités réellement exercées et la déclaration enregistrée. En cas de doute, faites vérifier la situation par la CMA au 3006.', SIMULATOR),
    'Le code NAFA ne correspond pas à mon activité déclarée': ('Faire vérifier le code NAFA par la CMA', 'Préparez le SIRET, le résultat de simulation et une description précise de votre activité. Utilisez le contact du simulateur CMA ou appelez le 3006. Une erreur de classement ne justifie pas automatiquement une formalité modificative payante.', SIMULATOR),
    'Le code APE ne correspond pas à mon activité déclarée': ('Demander une vérification à l’Insee', 'Vérifiez d’abord que toutes les activités sont correctement déclarées. Pour le futur APE en 2026, utilisez sirene.gouv.fr ; pour une révision du code actuel, suivez le formulaire Insee et joignez le tableau d’activité adapté. En cas de discordance artisanale, sollicitez également la CMA.', INSEE),
    'Mon activité a réellement changé ou une activité n’a pas été déclarée': ('Déclarer la réalité de l’activité au Guichet unique', 'Une modification ou un ajout d’activité peut être nécessaire sur le Guichet unique. Faites préciser les frais applicables à votre situation ; distinguez le coût de la formalité et celui de l’accompagnement.', 'https://procedures.inpi.fr/'),
    'Le RNE ne reprend pas correctement ce qui a déjà été déclaré': ('Examiner une correction des données du RNE', 'Rassemblez les justificatifs de la déclaration initiale et de la divergence constatée. La formalité de correction décrite par l’INPI est gratuite ; elle ne remplace pas une déclaration de nouvelle activité.', INPI),
    'Aucun code NAFA n’est retrouvé': ('Faire examiner l’absence de code par la CMA', 'L’absence de résultat API ne prouve pas l’absence d’activité artisanale. Une erreur de reprise des données de 2023 peut relever d’une inscription d’office gratuite par la CMA ; un oubli de déclaration relève d’un autre parcours.', DGE),
    'Les libellés semblent correspondre à mon activité': ('Conserver le résultat de votre vérification', 'La bascule de nomenclature est automatique. Votre appréciation ne vaut pas validation administrative ; vérifiez aussi les activités secondaires et vos conditions d’exercice si nécessaire.', DGE),
}


def question(code):
    if code.startswith(('1071C', '1071D', '1013B')):
        return 'Votre activité s’exerce-t-elle principalement avec vente en magasin, sur éventaires et marchés, ou selon les deux modalités ?'
    if code == '4722ZB':
        return 'Quelle place occupent la préparation / fabrication de produits et leur revente ? Décrivez précisément les opérations réalisées.'
    if code == '8121ZZ':
        return 'Vos prestations portent-elles sur le nettoyage de bâtiments, des services domestiques combinés, ou du petit bricolage ?'
    return 'Quels produits ou prestations réalisez-vous, pour quels clients et dans quelles conditions ?'
