def generate_round_robin(team_ids):
    # Simple round-robin fixture generator (circle method)
    teams = list(team_ids)
    if len(teams) % 2 == 1:
        teams.append(None)
    n = len(teams)
    rounds = []
    for i in range(n - 1):
        pairs = []
        for j in range(n // 2):
            t1 = teams[j]
            t2 = teams[n - 1 - j]
            if t1 is not None and t2 is not None:
                pairs.append((t1, t2))
        # rotate
        teams = [teams[0]] + [teams[-1]] + teams[1:-1]
        rounds.append(pairs)
    return rounds


def compute_standings(tournament, matches):
    # returns list of dicts: team_id, name, played, won, draw, lost, gf, ga, gd, points
    stats = {}
    for team in tournament.teams:
        stats[team.id] = {
            'team_id': team.id,
            'name': team.name,
            'played': 0,
            'won': 0,
            'draw': 0,
            'lost': 0,
            'gf': 0,
            'ga': 0,
            'gd': 0,
            'points': 0,
        }

    for m in matches:
        # skip incomplete matches if no score set
        if m.home_score is None or m.away_score is None:
            continue
        h = stats.get(m.home_team_id)
        a = stats.get(m.away_team_id)
        if h is None or a is None:
            continue
        h['played'] += 1
        a['played'] += 1
        h['gf'] += m.home_score
        h['ga'] += m.away_score
        a['gf'] += m.away_score
        a['ga'] += m.home_score
        if m.home_score > m.away_score:
            h['won'] += 1
            a['lost'] += 1
            h['points'] += 3
        elif m.home_score < m.away_score:
            a['won'] += 1
            h['lost'] += 1
            a['points'] += 3
        else:
            h['draw'] += 1
            a['draw'] += 1
            h['points'] += 1
            a['points'] += 1

    for v in stats.values():
        v['gd'] = v['gf'] - v['ga']

    sorted_stats = sorted(stats.values(), key=lambda x: (-x['points'], -x['gd'], -x['gf'], x['name']))
    return sorted_stats
