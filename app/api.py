from flask import Blueprint, render_template, request, redirect, url_for, jsonify, current_app
from .models import Tournament, Team, Match
from . import db
from .utils import compute_standings, generate_round_robin
import os
from .models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, verify_jwt_in_request
from datetime import timedelta

bp = Blueprint('main', __name__)


def _check_api_key():
    api_key = os.environ.get('API_KEY', 'devkey')
    header = request.headers.get('X-API-Key')
    return header == api_key


@bp.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'user exists'}), 400
    u = User(username=username)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return jsonify({'id': u.id, 'username': u.username}), 201


@bp.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.json or {}
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'invalid credentials'}), 401
    access = create_access_token(identity=user.id, expires_delta=timedelta(hours=8))
    return jsonify({'access_token': access})


@bp.route('/')
def index():
    tournaments = Tournament.query.order_by(Tournament.id.desc()).all()
    return render_template('index.html', tournaments=tournaments)


@bp.route('/tournament/create', methods=['POST'])
def create_tournament():
    name = request.form.get('name')
    start_date = request.form.get('start_date')
    generate = request.form.get('generate_fixtures')
    if name:
        t = Tournament(name=name, start_date=start_date)
        db.session.add(t)
        db.session.commit()
        # optionally generate fixtures on creation
        if generate in ('1', 'true', 'on'):
            from .utils import generate_round_robin
            teams = Team.query.filter_by(tournament_id=t.id).all()
            ids = [tm.id for tm in teams]
            rounds = generate_round_robin(ids)
            for rnd in rounds:
                for h, a in rnd:
                    m = Match(tournament_id=t.id, home_team_id=h, away_team_id=a)
                    db.session.add(m)
            db.session.commit()
    return redirect(url_for('main.index'))


@bp.route('/tournament/<int:t_id>')
def tournament_detail(t_id):
    t = Tournament.query.get_or_404(t_id)
    teams = Team.query.filter_by(tournament_id=t_id).all()
    matches = Match.query.filter_by(tournament_id=t_id).all()
    return render_template('tournament.html', tournament=t, teams=teams, matches=matches)


@bp.route('/tournament/<int:t_id>/team/create', methods=['POST'])
def create_team(t_id):
    name = request.form.get('name')
    if name:
        team = Team(name=name, tournament_id=t_id)
        db.session.add(team)
        db.session.commit()
    return redirect(url_for('main.tournament_detail', t_id=t_id))


@bp.route('/tournament/<int:t_id>/match/create', methods=['POST'])
def create_match(t_id):
    home = request.form.get('home')
    away = request.form.get('away')
    date = request.form.get('date')
    if home and away:
        m = Match(tournament_id=t_id, home_team_id=int(home), away_team_id=int(away), date=date)
        db.session.add(m)
        db.session.commit()
    return redirect(url_for('main.tournament_detail', t_id=t_id))


@bp.route('/match/<int:m_id>/score', methods=['POST'])
def set_score(m_id):
    m = Match.query.get_or_404(m_id)
    m.home_score = int(request.form.get('home_score') or 0)
    m.away_score = int(request.form.get('away_score') or 0)
    db.session.commit()
    return redirect(url_for('main.tournament_detail', t_id=m.tournament_id))


# JSON API endpoints


@bp.route('/api/tournaments', methods=['GET', 'POST'])
def api_tournaments():
    if request.method == 'GET':
        ts = Tournament.query.all()
        return jsonify([{'id': t.id, 'name': t.name, 'start_date': t.start_date} for t in ts])
    else:
        data = request.json or {}
        name = data.get('name')
        start_date = data.get('start_date')
        generate = data.get('generate_fixtures')
        if not name:
            return jsonify({'error': 'name required'}), 400

        # require auth: either valid API key or JWT
        if not _check_api_key():
            try:
                verify_jwt_in_request()
            except Exception:
                return jsonify({'error': 'unauthorized'}), 401

        t = Tournament(name=name, start_date=start_date)
        db.session.add(t)
        db.session.commit()

        if generate:
            from .utils import generate_round_robin
            teams = Team.query.filter_by(tournament_id=t.id).all()
            ids = [tm.id for tm in teams]
            rounds = generate_round_robin(ids)
            for rnd in rounds:
                for h, a in rnd:
                    m = Match(tournament_id=t.id, home_team_id=h, away_team_id=a)
                    db.session.add(m)
            db.session.commit()

        return jsonify({'id': t.id, 'name': t.name}), 201


@bp.route('/api/tournaments/<int:t_id>/teams', methods=['GET', 'POST'])
def api_teams(t_id):
    if request.method == 'GET':
        teams = Team.query.filter_by(tournament_id=t_id).all()
        return jsonify([{'id': tm.id, 'name': tm.name} for tm in teams])
    else:
        data = request.json or {}
        name = data.get('name')
        if not name:
            return jsonify({'error': 'name required'}), 400

        if not _check_api_key():
            try:
                verify_jwt_in_request()
            except Exception:
                return jsonify({'error': 'unauthorized'}), 401

        team = Team(name=name, tournament_id=t_id)
        db.session.add(team)
        db.session.commit()
        return jsonify({'id': team.id, 'name': team.name}), 201


@bp.route('/api/tournaments/<int:t_id>/matches', methods=['GET', 'POST'])
def api_matches(t_id):
    if request.method == 'GET':
        matches = Match.query.filter_by(tournament_id=t_id).all()
        out = []
        for m in matches:
            out.append({'id': m.id, 'home_team': m.home_team.name, 'away_team': m.away_team.name,
                        'home_score': m.home_score, 'away_score': m.away_score, 'date': m.date})
        return jsonify(out)
    else:
        data = request.json or {}
        home = data.get('home_team_id')
        away = data.get('away_team_id')
        date = data.get('date')
        if not home or not away:
            return jsonify({'error': 'home_team_id and away_team_id required'}), 400

        if not _check_api_key():
            try:
                verify_jwt_in_request()
            except Exception:
                return jsonify({'error': 'unauthorized'}), 401

        m = Match(tournament_id=t_id, home_team_id=int(home), away_team_id=int(away), date=date)
        db.session.add(m)
        db.session.commit()
        return jsonify({'id': m.id}), 201


@bp.route('/api/matches/<int:m_id>/score', methods=['POST'])
def api_set_score(m_id):
    if not _check_api_key():
        try:
            verify_jwt_in_request()
        except Exception:
            return jsonify({'error': 'unauthorized'}), 401
    m = Match.query.get_or_404(m_id)
    data = request.json or {}
    m.home_score = int(data.get('home_score') or 0)
    m.away_score = int(data.get('away_score') or 0)
    db.session.commit()
    return jsonify({'id': m.id, 'home_score': m.home_score, 'away_score': m.away_score})


@bp.route('/api/tournaments/<int:t_id>/standings')
def api_standings(t_id):
    t = Tournament.query.get_or_404(t_id)
    matches = Match.query.filter_by(tournament_id=t_id).all()
    s = compute_standings(t, matches)
    return jsonify(s)


@bp.route('/api/tournaments/<int:t_id>/fixtures')
def api_fixtures(t_id):
    t = Tournament.query.get_or_404(t_id)
    teams = Team.query.filter_by(tournament_id=t_id).all()
    ids = [tm.id for tm in teams]
    rounds = generate_round_robin(ids)
    return jsonify(rounds)


@bp.route('/api/tournaments/<int:t_id>/generate_fixtures', methods=['POST'])
def api_generate_and_save_fixtures(t_id):
    t = Tournament.query.get_or_404(t_id)
    teams = Team.query.filter_by(tournament_id=t_id).all()
    ids = [tm.id for tm in teams]
    rounds = generate_round_robin(ids)
    created = 0
    # require auth for fixture creation
    if not _check_api_key():
        try:
            verify_jwt_in_request()
        except Exception:
            return jsonify({'error': 'unauthorized'}), 401

    for rnd in rounds:
        for h, a in rnd:
            m = Match(tournament_id=t_id, home_team_id=h, away_team_id=a)
            db.session.add(m)
            created += 1
    db.session.commit()
    return jsonify({'created_matches': created})


@bp.route('/openapi.json')
def openapi_spec():
    spec = {
        'openapi': '3.0.0',
        'info': {'title': 'FantaCalcio-SIM API', 'version': '0.1'},
        'paths': {
            '/api/tournaments': {
                'get': {'summary': 'List tournaments'},
                'post': {'summary': 'Create tournament'}
            },
            '/api/auth/login': {'post': {'summary': 'Login and get JWT token'}},
            '/api/tournaments/{id}/standings': {'get': {'summary': 'Get standings'}}
        }
    }
    return jsonify(spec)


@bp.route('/docs')
def swagger_ui():
    return render_template('swagger.html')
