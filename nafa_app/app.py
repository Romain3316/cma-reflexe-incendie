import json
from datetime import date
import streamlit as st
from core import DATA, CMA, DGE, INSEE, SIMULATOR, ROUTES, fmt, norm, now, lookup, local_codes, manual_lookup, question
from pdf_export import make_pdf

st.set_page_config(page_title='NAFA Repère • Réforme 2027', page_icon='🧭', layout='wide')
st.markdown('''<style>
.block-container{max-width:1180px;padding-top:2rem;padding-bottom:3rem}
.hero{background:#163d67;color:#fff;padding:30px 34px;border-radius:20px;margin-bottom:24px}
.hero h1{color:#fff;font-size:2.5rem;margin:5px 0 10px}.hero p{color:#e0eaf6;margin:0;font-size:1.04rem}
.eyebrow{letter-spacing:.13em;font-size:.78rem;color:#f5cf7a;font-weight:700}
[data-testid="stMetric"]{border:1px solid #dfe6ee;border-radius:14px;padding:15px}
[data-testid="stSidebar"]{border-right:1px solid #dfe6ee}
</style>''', unsafe_allow_html=True)

with st.sidebar:
    st.markdown('### 🧭 NAFA Repère')
    st.caption('PREMIÈRE VERSION • 0.1')
    mode = st.radio('Votre espace', ['Artisan', 'Collaborateur CMA'])
    page = st.radio('Navigation', ['Vérifier un établissement', 'Rechercher un métier / code', 'Comprendre les démarches', 'Sources et méthode'])
    st.divider()
    st.markdown('**Besoin d’un accompagnement ?**')
    st.markdown('### 3006')
    st.caption('Contact CMA • service et appel gratuits')
    st.link_button('Simulateur national', SIMULATOR)
    if st.button('Effacer la session', use_container_width=True):
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()
    st.caption('Les recherches sont conservées dans la session uniquement. Les SIRET saisis sont transmis aux services publics interrogés. Aucun dossier n’est envoyé à la CMA par cette application.')

st.markdown('''<div class="hero"><div class="eyebrow">ARTISANAT · NOUVELLE NOMENCLATURE</div><h1>Vos codes changent.<br>Gardez vos repères.</h1><p>Retrouvez votre établissement, comprenez la correspondance et identifiez la bonne démarche.</p></div>''', unsafe_allow_html=True)
st.caption('NAFA 2025 • entrée en vigueur le 1er janvier 2027 • Prototype d’aide à la vérification, sans valeur de décision administrative.')


def show_candidates(candidates):
    if not candidates:
        st.info('Aucune alternative fournie. Un conseiller peut examiner le libellé et l’activité réelle.')
        return
    st.dataframe([{'Code NAFA 2025': fmt(c.get('code')), 'Activité': c.get('libelle', '')} for c in candidates], hide_index=True, use_container_width=True)


def guidance(context, code, candidates, uid):
    st.subheader('3. Vérifier la situation et préparer la suite')
    st.info(question(code))
    notes = st.text_area('Précisions sur l’activité réelle (facultatif)', key=f'notes_{uid}', max_chars=5000, placeholder='Prestations, produits, vente en magasin ou sur les marchés, activités secondaires…')
    proposed = st.selectbox('Un autre libellé semble-t-il plus adapté ?', ['À déterminer'] + [fmt(c['code'])+' — '+c.get('libelle','') for c in candidates], key=f'proposed_{uid}') if len(candidates) > 1 else 'À déterminer'
    situation = st.selectbox('Quelle situation décrit le mieux votre besoin ?', list(ROUTES), key=f'situation_{uid}')
    heading, text, url = ROUTES[situation]
    with st.container(border=True):
        st.markdown('#### '+heading)
        st.write(text)
        st.link_button('Ouvrir le service / les instructions', url)
    if proposed != 'À déterminer':
        st.caption('Le libellé sélectionné est une préférence à examiner, pas une correction enregistrée.')
    if mode == 'Collaborateur CMA':
        with st.expander('Points à contrôler avec l’entreprise'):
            st.write('• SIRET exact et établissement actif\n• Activités déjà déclarées et éventuelle évolution réelle\n• Distinction APE / NAFA et activités secondaires\n• Justificatifs de la déclaration initiale\n• Répartition des activités si nécessaire, sans appliquer un critère unique à tous les métiers\n• Qualification et conditions d’exercice selon les actes réellement réalisés')
    sections = context + [('Déclaration de l’utilisateur', situation), ('Précisions de l’utilisateur', notes or 'Non renseignées'), ('Autre libellé envisagé — à vérifier', proposed), ('Orientation', heading+'\n'+text+'\n'+url), ('Portée du document', 'Résultat informatif, non validé par la CMA. Aucune demande de correction n’a été transmise. Les codes ne suffisent pas à déterminer les qualifications et obligations professionnelles. Contact CMA : 3006.')]
    pdf = make_pdf('NAFA Repère — Fiche de vérification', sections)
    st.download_button('Télécharger ma fiche PDF', pdf, file_name='Verification_NAFA.pdf', mime='application/pdf', key=f'pdf_{uid}')
    if mode == 'Collaborateur CMA':
        st.download_button('Exporter la synthèse JSON', json.dumps(dict(sections), ensure_ascii=False, indent=2), file_name='Verification_NAFA.json', mime='application/json', key=f'json_{uid}')


if page == 'Vérifier un établissement':
    st.subheader('1. Retrouver votre établissement')
    st.write('Saisissez le SIRET figurant sur votre extrait d’immatriculation. Les codes APE et NAFA seront recherchés séparément.')
    with st.form('siret_form'):
        entered = st.text_input('Numéro SIRET', placeholder='14 chiffres', max_chars=24)
        submitted = st.form_submit_button('Rechercher mon établissement', type='primary')
    if submitted:
        st.session_state.pop('result', None)
        try:
            with st.spinner('Consultation des services publics…'):
                st.session_state['result'] = lookup(entered)
            st.session_state['revision'] = st.session_state.get('revision', 0) + 1
        except ValueError as exc:
            st.error(str(exc))
    result = st.session_state.get('result')
    if not result:
        a,b,c = st.columns(3)
        a.markdown('**01 · Identifier**\n\nRetrouver le bon établissement.')
        b.markdown('**02 · Comprendre**\n\nComparer les codes et les libellés.')
        c.markdown('**03 · Agir**\n\nChoisir la démarche adaptée.')
        st.info('Sans SIRET ou pour explorer un métier, utilisez « Rechercher un métier / code » dans le menu.')
    else:
        uid = 'siret_'+str(st.session_state.get('revision', 0))
        est = result['est'] or {}
        art = result['artisan']['data'] or {}
        name = est.get('nom') or art.get('denomination') or 'Établissement recherché'
        st.markdown('#### Établissement retrouvé' if est or art else '#### Résultat de la recherche')
        st.text(name)
        st.text('SIRET : '+result['siret'])
        if est.get('adresse'): st.text(est['adresse'])
        if est.get('etat_administratif') == 'F': st.warning('Cet établissement est indiqué comme fermé. Vérifiez le SIRET utilisé.')
        st.caption('Consulté le '+result['date']+' • Les données disponibles peuvent être décalées entre services.')
        if not est:
            st.warning('Aucun établissement exact affichable dans Recherche d’entreprises. Cela peut venir d’une restriction de diffusion, d’une absence de résultat ou d’une indisponibilité.')
        for label, key in [('Recherche d’entreprises', 'enterprise'), ('CMA France', 'artisan')]:
            if result[key]['status'] == 'error': st.warning(label+' : '+result[key]['message'])
        st.subheader('2. Comprendre les codes')
        a,b = st.columns(2)
        a.metric('APE — champ principal de la source', est.get('activite_principale') or 'Non disponible')
        b.metric('APE — NAF 2025', est.get('activite_principale_naf25') or art.get('naf2025_etablissement') or 'Non disponible')
        st.caption('Le champ APE principal évolue avec la bascule Sirene : il ne doit pas être interprété comme un ancien code après janvier 2027. Source : Recherche d’entreprises ; à défaut, le champ NAF 2025 fourni par CMA France.')
        activities = art.get('activites') or []
        context = [('Consultation', result['date']), ('Établissement', name+'\nSIRET : '+result['siret']+'\n'+str(est.get('adresse') or '')), ('APE — champ principal', str(est.get('activite_principale') or 'Non disponible')), ('APE NAF 2025', str(est.get('activite_principale_naf25') or art.get('naf2025_etablissement') or 'Non disponible'))]
        if activities:
            index = st.selectbox('Activité retournée par la CMA', list(range(len(activities))), format_func=lambda i: activities[i].get('libelle_aprm') or activities[i].get('code_aprm','')) if len(activities)>1 else 0
            activity = activities[index]
            uid += '_'+str(index)
            a,b = st.columns(2)
            with a:
                st.markdown('**NAFA / APRM de départ**')
                st.markdown('### '+fmt(activity.get('code_aprm')))
                st.write(activity.get('libelle_aprm') or 'Libellé non disponible')
            with b:
                st.markdown('**NAFA 2025 renvoyé par la CMA**')
                st.markdown('### '+fmt(activity.get('nafa2025')))
                st.write(activity.get('libelle_nafa2025') or 'Libellé non disponible')
            if activity.get('origine_regle') == 'DEFAUT':
                st.warning('Choix effectué par défaut : vérifiez particulièrement le libellé avec votre activité réelle.')
            elif len(activity.get('candidats') or []) > 1:
                st.warning('Plusieurs correspondances existent. Le code retourné doit être confronté à votre activité.')
            else:
                st.info('Une correspondance est renvoyée. Elle ne confirme pas à elle seule l’exactitude de votre déclaration initiale.')
            if activity.get('description_detaillee'):
                st.markdown('**Description d’activité enregistrée**')
                st.text(activity['description_detaillee'])
            with st.expander('Pourquoi ce code ? Autres correspondances possibles', expanded=len(activity.get('candidats') or [])>1):
                st.write(activity.get('regle_appliquee') or 'Règle non précisée par la source.')
                show_candidates(activity.get('candidats') or [])
                st.caption('Version des règles : '+str(art.get('regles_version') or 'Non renseignée'))
                if mode == 'Collaborateur CMA':
                    st.write('Origine : '+str(activity.get('origine_regle') or 'Non renseignée'))
                    st.write('Contrôle NAF fourni : '+str(activity.get('controle_naf2025') or 'Non renseigné'))
            context += [('NAFA de départ', fmt(activity.get('code_aprm'))+' — '+str(activity.get('libelle_aprm') or '')), ('NAFA 2025 retourné par CMA France', fmt(activity.get('nafa2025'))+' — '+str(activity.get('libelle_nafa2025') or '')), ('Règle de conversion', str(activity.get('regle_appliquee') or 'Non renseignée')), ('Version', str(art.get('regles_version') or 'Non renseignée')), ('Source', CMA+'/nafa/bascule/etablissement/'+result['siret'])]
            guidance(context, activity.get('code_aprm',''), activity.get('candidats') or [], uid)
        else:
            st.warning('Aucun NAFA exploitable n’a été retrouvé. Cela ne permet pas de conclure que l’activité est non artisanale. Utilisez la recherche manuelle ou contactez la CMA.')
            guidance(context+[('NAFA', 'Non disponible — aucune attribution déduite')], '', [], uid)

elif page == 'Rechercher un métier / code':
    st.subheader('Explorer les correspondances')
    st.write('Recherche dans les anciens codes NAFA et leurs destinations. Ce parcours n’identifie aucune entreprise.')
    q = st.text_input('Métier ou code', placeholder='Ex. nettoyage, boulangerie, 1071C-A')
    data = local_codes()
    all_codes = data['codes']
    local = json.loads((DATA/'correspondances.json').read_text())
    query = norm(q).replace('-','').replace('.','')
    options = [x for x in all_codes if not query or query in norm(x['libelle_aprm']+' '+x['code_aprm']) or any(query in norm(c['libelle']+' '+c['code']) for c in local.get(x['code_aprm'],{}).get('candidats',[]))]
    st.caption(f'{len(options)} ancien(s) code(s) trouvé(s) • Référentiel embarqué du 10/12/2026')
    if options:
        selected = st.selectbox('Choisir l’activité de départ', [x['code_aprm'] for x in options], format_func=lambda code: fmt(code)+' — '+next(x['libelle_aprm'] for x in options if x['code_aprm']==code))
        online = st.checkbox('Actualiser la correspondance auprès de CMA France', value=True)
        if st.button('Voir la correspondance', type='primary'):
            with st.spinner('Lecture des correspondances…'):
                st.session_state['manual'] = manual_lookup(selected, online)
                st.session_state['manual_date'] = now()
                st.session_state['manual_revision'] = st.session_state.get('manual_revision',0)+1
    result = st.session_state.get('manual')
    if result and options and result['code_aprm'] == selected:
        st.divider()
        st.markdown('#### '+fmt(result['code_aprm'])+' · '+result.get('libelle_aprm',''))
        if result.get('local'):
            st.warning('Correspondances issues de la copie DGE de novembre 2026. Aucune règle d’attribution par SIRET n’a été appliquée.')
        else:
            st.info('Recherche par code uniquement : le choix par défaut ci-dessous n’est pas un code attribué à votre entreprise.')
        show_candidates(result.get('candidats') or [])
        default = result.get('defaut') or {}
        if default: st.caption('Choix par défaut sans SIRET : '+fmt(default.get('code'))+' — '+default.get('libelle',''))
        st.caption('Version : '+str(result.get('regles_version')))
        context = [('Mode', 'Recherche par code — aucun établissement identifié'), ('Consultation', st.session_state['manual_date']), ('Code de départ', fmt(result['code_aprm'])+' — '+result.get('libelle_aprm','')), ('Correspondances possibles', '\n'.join(fmt(c['code'])+' — '+c.get('libelle','') for c in result.get('candidats',[]))), ('Version', str(result.get('regles_version'))), ('Source', 'Table DGE embarquée' if result.get('local') else CMA+'/nafa/bascule/code/'+result['code_aprm'])]
        guidance(context, result['code_aprm'], result.get('candidats',[]), 'manual_'+str(st.session_state['manual_revision']))

elif page == 'Comprendre les démarches':
    st.subheader('La bonne démarche dépend de l’origine de l’écart')
    st.write('Distinguez une erreur de classement, une activité réellement modifiée et une divergence dans les données enregistrées.')
    for situation, (heading, text, url) in list(ROUTES.items())[1:]:
        with st.expander(situation):
            st.markdown('**'+heading+'**')
            st.write(text)
            st.link_button('Consulter la procédure', url)
    st.warning('Un nouveau code ne vaut pas autorisation d’exercer un métier réglementé. Les qualifications et obligations dépendent des actes réalisés.')
    st.caption('Procédures vérifiées au 10/12/2026 ; réexaminer les téléservices après la bascule de janvier 2027.')

else:
    st.subheader('Des sources identifiées, un résultat explicable')
    st.write('Cette version utilise les API de Recherche d’entreprises et de CMA France. La table DGE embarquée permet la consultation manuelle même lorsque les services sont indisponibles.')
    sources = json.loads((DATA/'sources.json').read_text())
    for s in sources['sources']:
        st.markdown(f"- [{s['titre']}]({s['url']}) — {s['nature']}")
    st.download_button('Télécharger la table officielle DGE', (DATA/'Table_passage_NAFA_DGE.xlsx').read_bytes(), 'Table_passage_NAFA_DGE.xlsx')
    st.download_button('Télécharger le dossier de référence', (DATA/'Dossier_NAFA_2027.html').read_bytes(), 'Dossier_NAFA_2027.html', mime='text/html')
    st.info('Limites de la première version : pas de dépôt de formalité, pas de validation réglementaire automatique par métier, pas de traitement de fichiers en masse. Les conditions de réutilisation et de disponibilité des API devront être validées avant diffusion à grande échelle.')
    st.caption('Les données d’établissement ne sont pas enregistrées sur disque par l’application. Les exports sont produits à la demande dans votre session. Les prestataires API et l’hébergeur peuvent disposer de leurs propres journaux techniques.')
