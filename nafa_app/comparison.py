import streamlit as st
from core import ROUTES, SIMULATOR
from diagnostic import diagnose, orientation, show_case

def compare(first, second, multiple):
    if first == 'Non':
        return '3.1'
    if first != 'Oui' or second not in ('Oui', 'Non'):
        return 'review'
    if second == 'Oui':
        return 'ok'
    return '4.1' if multiple else 'mismatch'


def guided(uid, rows, day, agent, pair=None, multiple=False):
    answers = {}
    def ask(label, choices):
        if label == 'Quel code faut-il vérifier ?':
            label = 'Quelle difficulté rencontrez-vous ?'
            choices = ('Mon activité principale est mal décrite avant 2027 (APE)|'
               'Mon activité principale est mal décrite pour 2027 (APE)|'
               'Mon code artisanal manque sur mon extrait du registre national des entreprises|'
               'Le code artisanal proposé pour 2027 ne correspond pas à mon activité|'
               'Mon ancien code artisanal est déjà incorrect|'
               'La recherche ne donne rien et je n’ai pas vérifié mon extrait|'
               'Tout correspond à mon activité')

        options = ['Je ne sais pas encore'] + choices.split('|')
        value = st.selectbox(label, options, key=uid+label+str(list(answers.values())))
        answers[label] = value
        return options.index(value)
    def comparison():
        if st.checkbox('Ma demande concerne mon activité principale (APE) ou un code absent', key='other_'+uid):
            return None
        values = []
        for i, label in enumerate(('Avant 2027, cette description correspond-elle à votre activité artisanale ?',
                                   'Pour 2027, cette description correspond-elle à votre activité artisanale ?')):
            st.text(pair[i])
            value = st.radio(label, ['Oui', 'Non', 'Je ne sais pas'], index=None,
                             horizontal=True, key=f'compare_{uid}_{i}_{values}')
            answers[label] = value or 'À préciser'
            values.append(value)
            if value is None:
                return None, None
        return values

    with st.container(border=True):
        if not pair:
            st.caption('Sans deux libellés rattachés à un établissement, indiquez directement votre difficulté.')
        if pair:
            change_label = 'Évolution de l’activité'
            change = ask(change_label, 'Activité inchangée|Changement non déclaré|Déclaration non transmise à la CMA|Inversion souhaitée des activités')
            values = comparison() if change == 1 else None
            if not change:
                key = ''
            elif values is not None:
                key = compare(*values, multiple)
            else:
                key = diagnose(lambda label, choices: change if label == change_label else ask(label, choices))
        else:
            key = diagnose(ask)
    if agent and key in rows:
        show_case(rows, key, day)
    if key in ('3.3','3.4','3.6'):
        st.warning('Contrôler le libellé, la qualification éventuelle et la situation au registre du commerce avant toute décision.')
    if key == 'empty':
        st.info('Vérifiez le SIRET et l’extrait RNE. Une recherche infructueuse ne démontre pas une absence de code.')
    route = orientation(key)
    if key == 'mismatch':
        route = list(ROUTES.values())[1]
    if key == 'ok':
        route = ('Les deux descriptions vous conviennent',
                 'Conservez cette comparaison. Vérifiez séparément votre activité principale et vos autres activités éventuelles.', SIMULATOR)
    return '\n'.join(f'{k} : {v}' for k,v in answers.items()), route, key


