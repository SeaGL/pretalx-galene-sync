#!/usr/bin/env python3

import requests
from datetime import timedelta, date
import logging
import sqlite3

logger = logging.getLogger(__name__)
con = sqlite3.connect('galene_mapping.sqlite3')
cur = con.cursor()

def run_sqlite_migrations():
    cur.execute('CREATE TABLE IF NOT EXISTS remote_talk_rooms(talk_id, galene_url)')

def get_future_event_slugs():
    # XXX handle Pretalx pagination
    events = requests.get('https://pretalx.seagl.org/api/events/')
    cutoff = date.today() + timedelta(days=1) # XXX, I don't feel like dealing with timezones lol
    future_event_slugs = [e['slug'] for e in events.json() if date.fromisoformat(e['date_to']) > cutoff]
    # TODO remove this, it's just for testing
    future_event_slugs = ['2024']

    return future_event_slugs

def create_galene_room():
    logger.info('Creating Galene room.')
    # TODO
    return 'a url'

def reconcile_talk(talk_code, talk_title):
    logger.info('Reconciling talk %s ("%s")', talk_code, talk_title)

    if cur.execute('SELECT 1 FROM remote_talk_rooms WHERE talk_id = ?', (talk_code,)).fetchone() is None:
        # Room has not been created at all
        logger.debug('Room for %s has not ever been processed, creating.', talk_code)
        room_url = create_galene_room()
        cur.execute('INSERT INTO remote_talk_rooms VALUES (?, ?)', (talk_code, room_url))
    else:
        # Room has been created already - verify its time is accurate
        logger.debug('Room for %s is in database, verifying configuration.', talk_code)
        # TODO
        pass
    con.commit()
    logger.info('Successfully reconciled talk %s.', talk_code)

def main():
    logging.basicConfig(level=logging.DEBUG)
    run_sqlite_migrations()

    future_event_slugs = get_future_event_slugs()
    for slug in future_event_slugs:
        logger.info('Processing event: %s', slug)
        # XXX paginate this call
        talks = requests.get(f'https://pretalx.seagl.org/api/events/{slug}/submissions/').json()['results']
        for talk in talks:
            # TODO replace with the actual mechanism
            if 'remote' in talk['tags'] or True:
                reconcile_talk(talk['code'], talk['title'])

if __name__ == '__main__':
    main()
