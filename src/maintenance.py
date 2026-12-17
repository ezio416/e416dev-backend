import csv

from nadeo_api import auth, config, core, live

import api
from constants import *
import files
import github
import schedules
import utils
import webhooks


def add_missing_totds_260616() -> None:
    missing = (
        ('ipfvBRubBLg5N4u73m9BsD487a9', 49305),  # 2025-10-18
        ('ncP9iLxN3Y7YEzViuw4v8PBDYb6', 42285),  # 2026-04-23
        ('1YQHtLysiPnl050KtUd04S7INH9', 39745),  # 2026-04-24
        ('tuDrRObN1uMDzoVrtyYFdPesCL5', 39108),  # 2026-04-25
        ('sE1FxuJDr3UkvWVatChXjEyu1Uk', 49898),  # 2026-06-10
        ('T2eYQTqzN0Yx595NKhGAePwNPl2', 45571)   # 2026-06-11
    )

    with files.Cursor(FILE_DB) as db:
        for uid, wr in missing:
            map = dict(db.execute(f'SELECT * FROM Totd WHERE "mapUid" = "{uid}";').fetchone())
            map['worldRecord'] = wr
            map['warriorTime'] = utils.calc_warrior_time(map['authorTime'], wr, 0.125)

            db.execute(f'''
                INSERT INTO WarriorTotd (
                    authorTime,
                    date,
                    mapUid,
                    name,
                    reason,
                    warriorTime,
                    worldRecord,
                    mapId,
                    goldTime
                ) VALUES (
                    "{map['authorTime']}",
                    "{map['year']}-{str(map['month']).zfill(2)}-{str(map['monthDay']).zfill(2)}",
                    "{map['mapUid']}",
                    "{map['name']}",
                    {f'"{map['reason']}"' if 'reason' in map and map['reason'] else 'NULL'},
                    "{map['warriorTime']}",
                    "{map['worldRecord']}",
                    "{map['mapId']}",
                    "{map['goldTime']}"
                );
            ''')


def add_missing_totds_260925() -> None:
    missing = (
        ('Bu0ESmMUJFUrWluSJWpa5S3wgXm', 38105),  # 2026-09-24
        ('J4ZRZOEFXhPaKzE2o_K9gClZIy8', 45971)   # 2026-09-25
    )

    with files.Cursor(FILE_DB) as db:
        for uid, wr in missing:
            map = dict(db.execute(f'SELECT * FROM Totd WHERE "mapUid" = "{uid}";').fetchone())
            map['worldRecord'] = wr
            map['warriorTime'] = utils.calc_warrior_time(map['authorTime'], wr, 0.125)

            db.execute(f'''
                INSERT INTO WarriorTotd (
                    authorTime,
                    date,
                    mapUid,
                    name,
                    reason,
                    warriorTime,
                    worldRecord,
                    mapId,
                    goldTime
                ) VALUES (
                    "{map['authorTime']}",
                    "{map['year']}-{str(map['month']).zfill(2)}-{str(map['monthDay']).zfill(2)}",
                    "{map['mapUid']}",
                    "{map['name']}",
                    {f'"{map['reason']}"' if 'reason' in map and map['reason'] else 'NULL'},
                    "{map['warriorTime']}",
                    "{map['worldRecord']}",
                    "{map['mapId']}",
                    "{map['goldTime']}"
                );
            ''')


def learn_campaign(tokens) -> None:
    UIDS = (
        'lbSrQkBuCdvIg5jzkzRacE79Aci',
        'ei0C_a2Pt5b4YNzx874FvekmbZk',
        'iwNVoeefkZR1GDkfekEfFTN1eKf',
        'vCnQoiin4KlVZsP74eMj50UWUL5',
        'klpkYAbZA_qIt5OoS_e2YsxLvQl',
        'wTs56k5rfQGzDLv6h3Gssw_M4bg',
        'I9A43IFd0Ab5ni0J6bZMRVvDLV6',
        'MBGel1TgQ6uav5Q8hwWNoGp0nkc',
        'UCeg3xHME3YD2k2FJzQRBo3bh2c',
        'mzOuq51ilTsR0hispk6wzswLty2',
        'iNOLfK349tTLFu5P_8rpfQ275ob',
        'wzsFrN4Dc_O54ALbVvs2jGK5Wlf',
        'YyStT5CUV1A7WaI3xY3f6LMcz_m',
        'g9VIBeKxwJ8m2o4nT9duQfM1lHb',
        'w09q6cl7db2o_2tVD1WLyeCa8O1',
        'eONFQTItKRDjyDheuCsQL_cc2lm',
        'DmOlEpCLtwPN_z946tHtljqaYq0',
        'bqEVkSh8oJxOGo70_BKJsMLl0Q2',
        'mpx2WC1kbauMYhm8Ijhw_cRpzwj',
        'FyI8UJWNeKFW3YLKcFPB8EJ5UGh',
        '6QNLdD2D8MjXtvLZdTqovku5JE6',
        'BfOt8uVWY6K4p_fJ8t77H1yjUdk',
        'lCsCE45PvN2JdY8CXKJXO5_fNo',
        'M2_vZIqf4lqblJcxxX_Gr5aDnol',
        'B45e664ZFDWfS6BkHoIwSODGt_g',
    )

    info = core.get_map_info(tokens['core'], UIDS)

    for map in info:
        map['wr'] = live.get_map_leaderboard(tokens['live'], map['mapUid'], length=1)['tops'][0]['top'][0]['score']
        map['wm'] = utils.calc_warrior_time(map['authorScore'], map['wr'])

    info = sorted(info, key=lambda x:x['name'])

    with files.Cursor(FILE_DB) as db:
        for i, map in enumerate(info):
            db.execute(f'''
                INSERT INTO WarriorOther (
                    authorTime,
                    campaignId,
                    campaignName,
                    clubId,
                    clubName,
                    mapIndex,
                    mapUid,
                    name,
                    reason,
                    warriorTime,
                    worldRecord,
                    mapId,
                    goldTime
                ) VALUES (
                    {int(map['authorScore'])},
                    1,
                    "Learn",
                    0,
                    "",
                    {i},
                    "{map['mapUid']}",
                    "{map['name']}",
                    NULL,
                    {int(map['wm'])},
                    {int(map['wr'])},
                    "{map['mapId']}",
                    {int(map['goldScore'])}
                )
            ''')

    warriors_to_github()


def process_icy_f25() -> None:
    def load_csv() -> list:
        data: list = []

        with open('data/icy_f25.csv') as f:
            for i, line in enumerate(csv.reader(f)):
                if not i:
                    continue

                data.append(line)

        return data

    maps: dict = {}

    for map in load_csv():
        uid: str = map[0]
        maps[uid] = {}
        maps[uid]['wt'] = int(map[1])

    uids: list[str] = list(maps)

    import nadeo_api
    nadeo_api.config.debug_logging = True

    token: auth.Token = api.get_token_core()
    info: list[dict] = core.get_map_info(token, uids)

    for map in info:
        uid: str = map['mapUid']
        maps[uid]['at']   = map['authorScore']
        maps[uid]['gt']   = map['goldScore']
        maps[uid]['id']   = map['mapId']
        maps[uid]['name'] = map['name']

    club_id:       int = 84969
    club_name:     str = 'Icy Campaign'
    campaign_id:   int =  112251
    campaign_name: str = 'Icy Fall 2025'

    print('writing db')

    with files.Cursor(FILE_DB) as db:
        for uid, map in maps.items():
            db.execute(f'''
                INSERT INTO WarriorOther (
                    authorTime,
                    goldTime,
                    mapId,
                    mapUid,
                    campaignId,
                    campaignName,
                    clubId,
                    clubName,
                    name,
                    warriorTime
                ) VALUES (
                    {map['at']},
                    {map['gt']},
                    "{map['id']}",
                    "{uid}",
                    {campaign_id},
                    "{campaign_name}",
                    {club_id},
                    "{club_name}",
                    "{map['name']}",
                    {map['wt']}
                )
            ''')

    ...


def process_u10s() -> None:
    def load_csv() -> dict:
        data: list = []

        with open('data/u10s_3.csv') as f:
            for i, line in enumerate(csv.reader(f)):
                if not i:
                    continue

                data.append(line)

        return data

    club_id = 18974
    club_name = 'Everios96'

    maps: dict = load_csv()

    with files.Cursor(FILE_DB) as db:
        for map in maps:
            db.execute(f'''
                INSERT INTO WarriorOther (
                    name,
                    mapUid,
                    mapId,
                    campaignName,
                    campaignId,
                    authorTime,
                    warriorTime,
                    worldRecord,
                    clubId,
                    clubName,
                    goldTime
                ) VALUES (
                    "{map[0]}",
                    "{map[1]}",
                    "{map[7]}",
                    "{map[2]}",
                    {int(map[3])},
                    {int(map[4])},
                    {int(map[5])},
                    {int(map[6])},
                    {club_id},
                    "{club_name}",
                    0
                )
            ''')

    pass


def rewrite_timestamps() -> None:
    for ts in files.read_table('Timestamps'):
        files.write_timestamp(ts['key'], ts['ts'])


def rhino() -> None:
    tokens = {
        'core': api.get_token_core(),
        'live': api.get_token_live(),
    }

    api.add_warriors_club_campaign(tokens, 114118, 156208)
    files.warriors_to_json()
    github.send_warrior()


def warriors_to_github() -> None:
    files.warriors_to_json()
    github.send_warrior()


def webhooks_missing_totds_260616() -> None:
    missing = (
        'ipfvBRubBLg5N4u73m9BsD487a9',  # 2025-10-18
        'ncP9iLxN3Y7YEzViuw4v8PBDYb6',  # 2026-04-23
        '1YQHtLysiPnl050KtUd04S7INH9',  # 2026-04-24
        'tuDrRObN1uMDzoVrtyYFdPesCL5',  # 2026-04-25
        'sE1FxuJDr3UkvWVatChXjEyu1Uk',  # 2026-06-10
        'T2eYQTqzN0Yx595NKhGAePwNPl2'   # 2026-06-11
    )

    token = api.get_token_live()

    with files.Cursor(FILE_DB) as db:
        for uid in missing:
            map = dict(db.execute(f'SELECT * FROM WarriorTotd WHERE "mapUid" = "{uid}";').fetchone())

            webhooks.execute_warrior(
                os.environ['DCWH_TM_WARRIOR_UPDATES'],
                webhooks.dc.DiscordEmbed(
                    f'Track of the Day {map['date']}',
                    f'[{utils.strip_format_codes(map['name'])}](https://trackmania.io/#/leaderboard/{map['mapUid']})',
                    color=COLOR_WARRIOR
                ),
                map,
                token
            )


def webhooks_missing_totds_260925() -> None:
    missing = (
        'Bu0ESmMUJFUrWluSJWpa5S3wgXm',  # 2026-09-24
        'J4ZRZOEFXhPaKzE2o_K9gClZIy8'   # 2026-09-25
    )

    token = api.get_token_live()

    with files.Cursor(FILE_DB) as db:
        for uid in missing:
            a = db.execute(f'SELECT * FROM WarriorTotd WHERE "mapUid" = "{uid}";')
            b = a.fetchone()
            map = dict(b)

            webhooks.execute_warrior(
                os.environ['DCWH_TM_WARRIOR_UPDATES'],
                webhooks.dc.DiscordEmbed(
                    f'Track of the Day {map['date']}',
                    f'[{utils.strip_format_codes(map['name'])}](https://trackmania.io/#/leaderboard/{map['mapUid']})',
                    color=COLOR_WARRIOR
                ),
                map,
                token
            )


def main() -> None:
    config.debug_logging = True
    config.wait_between_requests_ms = 500

    tokens = api.get_tokens()

    # webhooks.totd(tokens)

    # print(utils.calc_warrior_time(38118, 11644, 0.125))
    # process_u10s()
    # add_club_campaign_warriors(9, 35357)  # openplanet school
    # warriors_to_github()
    # for campaign_id in [77195, 78234, 84886, 91855, 97842]:
    #     add_club_campaign_warriors(65094, campaign_id)

    # token = api.get_token_core()
    # req = core.get_zones(token)
    # req = core.get_zones(token)
    # req = core.get_zones(token)

    # github.send_regular()
    # github.send_warrior()

    # rewrite_timestamps()

    # req = live.get_map_leaderboard(api.get_token_live(), 'F6B8jSu7umawah4kA5fssf8ro7d', length=20)  # please cheat this map

    # api.add_warriors_club_campaign(api.get_tokens(), 65094, 104293)  # microk 6
    # warriors_to_github()

    # grand = schedules.weekly_grands(tokens)
    # weekly = schedules.weekly_shorts(tokens)
    # webhooks.weekly_shorts(tokens)
    # webhooks.weekly_grand(tokens)
    # files.tables_to_json()
    # files.warriors_to_json()
    # schedules.weekly_grand_warrior(tokens)
    # webhooks.weekly_grand(tokens)
    # print(utils.calc_warrior_time(663942, 562727, 0.375))
    # webhooks.weekly_grand_warrior(None)

    # webhooks.seasonal_warriors(tokens)

    # files.tables_to_json()
    # github.send_regular()

    # add_missing_totds_260616()
    # webhooks_missing_totds_260616()
    # files.warriors_to_json()
    # github.send_warrior()

    # add_missing_totds_260925()
    # webhooks_missing_totds_260925()
    # files.warriors_to_json()
    # github.send_warrior()

    # github._send_multi((FILE_TOTD,))

    # schedules.seasonal_warriors(tokens)
    # webhooks.seasonal_warriors(tokens)

    # learn_campaign(tokens)

    pass


if __name__ == '__main__':
    main()
