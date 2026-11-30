"""Lead management screen. All mutations happen only after explicit submit."""
import sqlite3
import streamlit as st
import pandas as pd
from core.lead_capture import FIELDS, parse_csv, import_leads, edit_lead, filter_leads
from database.db import list_leads, delete_lead


def lead_form(key, existing=None):
    existing = existing or {}
    with st.form(key):
        st.caption('Organization, city and product interest are required. Fictional data only.')
        values = {}
        for field in FIELDS:
            label = field.replace('_',' ').title()
            default = existing.get(field) or ''
            if field == 'consent_status':
                options = ['unknown','verified','denied']
                values[field] = st.selectbox('Simulated contact permission (changes via Compliance Center)', options, index=options.index(default or 'unknown'), disabled=bool(existing))
            elif field == 'inquiry_text':
                values[field] = st.text_area(label, value=default, max_chars=5000)
            else:
                values[field] = st.text_input(label, value=default, max_chars=250)
        submitted = st.form_submit_button('Save lead')
    return submitted, values


def refresh(message):
    st.session_state['lead_message'] = message
    st.rerun()


def render():
    if 'lead_message' in st.session_state:
        st.success(st.session_state.pop('lead_message'))
    records = list_leads()
    tab1, tab2, tab3, tab4 = st.tabs(['Browse','Register lead','Import CSV','Edit / delete'])
    with tab1:
        query = st.text_input('Search organization, contact, email, city or product')
        a,b,c,d = st.columns(4)
        def choices(field):
            return [''] + sorted({r[field] for r in records if r.get(field)})
        city = a.selectbox('City', choices('city'))
        product = b.selectbox('Product', choices('product_interest'))
        priority = c.selectbox('Priority', ['', 'High','Medium','Low','Unscored'])
        consent = d.selectbox('Permission', ['', 'unknown','verified','denied'])
        filtered = filter_leads(records, query, city, product, priority, consent)
        st.caption(f'{len(filtered)} of {len(records)} leads · blank filter means all')
        st.caption('Select a column header to sort. Use Edit / delete to modify a record.')
        if filtered:
            st.dataframe(pd.DataFrame(filtered), hide_index=True)
        else:
            st.info('No matching leads.')
    with tab2:
        submitted, values = lead_form('register')
        if submitted:
            try:
                result = import_leads([values])
                if result['inserted']:
                    refresh('Lead registered. Awaiting qualification.')
                else:
                    st.warning('An identical lead already exists.')
            except (ValueError, sqlite3.Error) as exc:
                st.error(str(exc))
    with tab3:
        st.download_button('Download CSV template', 'organization,city,product_interest,consent_status\nExample Demo Hospital,Mysuru,Diagnostics,unknown\n', file_name='lead_template.csv', mime='text/csv')
        st.caption('UTF-8 CSV, up to 2 MB / 1000 records. Imported score and priority columns are ignored; exact duplicates skipped.')
        uploaded = st.file_uploader('Upload lead CSV', type=['csv'])
        if uploaded is not None:
            rows, errors = parse_csv(uploaded.getvalue())
            st.write(f'{len(rows)} valid records; {len(errors)} errors')
            if rows:
                st.dataframe(pd.DataFrame(rows[:50]), hide_index=True)
            if errors:
                st.error('\n'.join(errors[:20]))
            if st.button('Confirm import', disabled=bool(errors) or not rows):
                try:
                    result = import_leads(rows)
                    refresh(f"Imported {result['inserted']} leads; skipped {result['skipped']} exact duplicates.")
                except (ValueError, sqlite3.Error) as exc:
                    st.error(str(exc))
    with tab4:
        if not records:
            st.info('No leads to edit.')
        else:
            by_id = {r['id']: r for r in records}
            selected = st.selectbox('Select lead', list(by_id), format_func=lambda i: f"{i} · {by_id[i]['organization']}")
            submitted, values = lead_form(f'edit_{selected}', by_id[selected])
            if submitted:
                try:
                    edit_lead(selected, values)
                    refresh('Lead updated.')
                except (ValueError, sqlite3.Error) as exc:
                    st.error(str(exc))
            confirm = st.checkbox('I confirm deletion of this fictional lead', key=f'delete_{selected}')
            if st.button('Delete lead', disabled=not confirm):
                try:
                    if delete_lead(selected):
                        refresh('Lead deleted.')
                    else:
                        st.warning('Lead already removed.')
                except sqlite3.IntegrityError:
                    st.error('Cannot delete: linked business history must be preserved.')
                except sqlite3.Error as exc:
                    st.error(str(exc))
