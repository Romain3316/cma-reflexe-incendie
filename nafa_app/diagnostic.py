"""Guided assessment. Private reference material is supplied per session."""
import json
import streamlit as st
from core import ROUTES, SIMULATOR

CASES = {f'{group}.{item}' for group, count in enumerate([4, 5, 9, 4], 1)
         for item in range(1, count + 1)} - {'3.5'}


def read_cases(raw):
    if len(raw) > 250000:
        raise ValueError
    rows = json.loads(raw)
    if not isinstance(rows, dict) or set(rows) != CASES:
        raise ValueError
    for key, row in rows.items():
        if not isinstance(row, list) or len(row) != 7 or not all(isinstance(s, str) for s in row):
            raise ValueError
        if not row[0].startswith(key + ' '):
            raise ValueError
    return rows


def reference():
    file = st.file_uploader('Référentiel conseiller · session uniquement', type='json',
                            key='guide_'+str(st.session_state.get('guide_epoch', 0)))
    if file is None:
        st.caption('Chargez les 21 fiches CMA pour consulter les procédures et tarifs internes.')
        return {}
    try:
        rows = read_cases(file.getvalue())
    except (ValueError, RecursionError):
        st.error('Fichier non reconnu. Utilisez le référentiel CMA au format JSON.')
        return {}
    st.success('21 fiches disponibles dans cette session')
    return rows


def show_case(rows, key, day):
    row = rows[key]
    st.markdown('#### Fiche conseiller · '+key)
    st.text(row[0])
    st.text(row[1])
    if key == '4.1':
        st.info(('Jusqu’au 31 décembre 2026' if day.year < 2027 else 'À partir de janvier 2027')
                + ' · ' + row[2].split('ou\n')[int(day.year >= 2027)].strip()
                if 'ou\n' in row[2] else row[2])
    else:
        st.text(row[2])
    for label, i in [('Pièces à réunir', 6), ('Intervention gratuite', 3),
                     ('Accompagnement facultatif', 4), ('Tarifs indicatifs', 5)]:
        with st.expander(label, expanded=i == 6):
            st.text(row[i])
    st.caption('Support de travail du 7 décembre 2026. Vérifier le mandat, les éventuelles redevances et le tarif avant devis. Une anomalie complexe nécessite un arbitrage.')


def diagnose(ask):
    change = ask('Évolution de l’activité', 'Activité inchangée|Changement non déclaré|Déclaration non transmise à la CMA|Inversion souhaitée des activités')
    kind = ask('Quel code faut-il vérifier ?', 'APE 2008|APE 2025|NAFA absent sur l’extrait RNE|NAFA 2025 proposé|NAFA 2008 erroné|Recherche sans résultat, RNE non vérifié|Codes cohérents')
    if not change or not kind:
        return ''
    if change == 2:
        return {1:'2.1', 2:'2.1', 4:'4.2'}.get(kind, '3.8' if kind in (3,5) else 'change')
    if change == 3:
        return {3:'3.7', 4:'4.4', 5:'3.7'}.get(kind, '')
    if change == 4:
        return {1:'1.2', 3:'3.9', 4:'4.3', 5:'3.9'}.get(kind, '')
    if kind == 7:
        return 'ok'
    if kind == 6:
        return 'empty'
    if kind == 5:
        return '3.1'
    if kind == 4:
        return '4.1' if ask('Plusieurs correspondances possibles et code proposé inadapté ?', 'Oui|Non') == 1 else 'review'
    if kind <= 2:
        reason = ask('Motif de la demande', ('Code actuel incohérent' if kind == 1 else 'Ancien code correct, nouveau code incohérent')
                     + '|Plusieurs activités|Appel d’offres' + ('|Ancien code déjà erroné' if kind == 2 else ''))
        return (['','1.1','1.3','1.4'] if kind == 1 else ['','2.2','2.4','2.5','2.3'])[reason]
    form = ask('Forme d’exercice inscrite au RNE', 'Artisanale|Commerciale|Libérale')
    if not form:
        return ''
    wording = ask('Le libellé déclaré est-il conforme ?', 'Oui|Non')
    if form == 1:
        return '3.2' if wording == 1 and ask('Ancien extrait D1 disponible ?', 'Oui|Non') == 1 else 'review'
    regulated = ask('Activité réglementée ?', 'Oui|Non')
    if regulated == 1:
        ask('La qualification a-t-elle été contrôlée ?', 'Oui|Non')
    return '3.6' if form == 3 else {1:'3.4', 2:'3.3'}.get(regulated, 'review')


def orientation(key):
    routes = list(ROUTES.values())
    if key in ('1.4','2.5','1.3','2.4'):
        return ('Faire examiner les activités', 'Préparez la répartition du chiffre d’affaires par activité et les éléments décrivant votre métier. Faites vérifier l’activité principale avec la CMA.', SIMULATOR)
    if key in ('1.1','2.2','2.3'):
        return routes[2]
    if key in ('2.1','3.8','4.2','change'):
        return routes[3]
    if key in ('3.3','3.4','3.6'):
        return ('Contrôler la catégorie au RNE', 'Préparez votre extrait RNE, votre déclaration d’origine et, si nécessaire, vos justificatifs de qualification. Faites examiner la catégorie et le libellé par la CMA avant de choisir une formalité.', SIMULATOR)
    if key in ('1.2','3.9','4.3','3.7','4.4'):
        return ('Faire examiner la déclaration', 'Préparez la liste des activités et la synthèse de votre dernière formalité. Vérifiez avec la CMA la suite à donner au Guichet unique.', SIMULATOR)
    return routes[{'3.1':1,'4.1':1,'3.2':5,'empty':5,'ok':6}.get(key,0)]


def guided(uid, rows, day, agent):
    answers = {}
    def ask(label, choices):
        options = ['Je ne sais pas encore'] + choices.split('|')
        value = st.selectbox(label, options, key=uid+label+str(list(answers.values())))
        answers[label] = value
        return options.index(value)
    with st.container(border=True):
        key = diagnose(ask)
    if agent and key in rows:
        show_case(rows, key, day)
    if key in ('3.3','3.4','3.6'):
        st.warning('Contrôler le libellé, la qualification éventuelle et la situation au registre du commerce avant toute décision.')
    if key == 'empty':
        st.info('Vérifiez le SIRET et l’extrait RNE. Une recherche infructueuse ne démontre pas une absence de code.')
    return '\n'.join(f'{k} : {v}' for k,v in answers.items()), orientation(key), key


def followup(context, heading, text, uid, key, rows):
    pending = []
    with st.expander('Contrôles du conseiller', expanded=True):
        for label in ['Activité réelle et déclaration comparées', 'Origine de l’écart vérifiée',
                      'Qualification vérifiée si nécessaire', 'Pièces et prise en charge confirmées']:
            if not st.checkbox(label, key=uid+key+label):
                pending.append(label)
    with st.expander('Courriel à copier'):
        st.code('Bonjour,\n\n'+text+'\n\nPour toute question, contactez votre CMA au 3006.\n\nCMA Nouvelle-Aquitaine', language=None)
    with st.expander('Synthèse à copier dans Salesforce'):
        lines = [f'{k} : {v}' for k,v in context if k not in ('Source','Portée du document','Orientation')]
        if key in rows:
            lines += [rows[key][0], 'Pièces à vérifier : '+rows[key][6]]
        lines += [heading, text, 'Contrôles en attente : '+(', '.join(pending) or 'aucun signalé')]
        st.code('\n'.join(lines), language=None)
