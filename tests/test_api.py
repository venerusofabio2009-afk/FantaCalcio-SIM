import os
import tempfile
import pytest
from app import create_app, db


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    os.environ['JWT_SECRET'] = 'testsecret'
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_create_tournament(client):
    rv = client.post('/api/tournaments', json={'name':'T1'}, headers={'X-API-Key':'devkey'})
    assert rv.status_code == 201
    data = rv.get_json()
    assert data['name'] == 'T1'
